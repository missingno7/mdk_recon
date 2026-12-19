"""Combine Ghidra ranges, x86 control flow and WLINK evidence. Never update the snapshot."""
import argparse
import csv
import os
from collections import Counter, defaultdict
from pathlib import Path

import capstone
import libscan
import pe
from common import BUILD, CONFIG, INFRA, dump_json, load_json, scratch, sha256_bytes

SNAPSHOT = CONFIG / "functions.json"
HELD_REVIEWS = CONFIG / "held_reviews.json"
UNCALLED_REVIEWS = CONFIG / "uncalled_reviews.json"
EXPORT = BUILD / "ghidra/export.csv"
PROPOSED = INFRA / "functions_proposed.json"

# Manual MDKD3D observations. Labels mark candidates, never permission to
# substitute assembly for C. Selected from disassembly and xrefs alone.
EXTRA_ENTRIES = {
    0x485ba0: "D36 timer/deadline query, two paths to ret",
    0x485ed0: "D36 argument selects divisor 3 or 4, two returns",
    0x485ef0: "D36 copies two counters through caller pointers then returns",
    0x40fc50: "push ebp/esi/edi after terminal jump, 600-stride line loop and shared register restore",
    0x470cdc: "push ecx/esi/edi/ebp after ret, 360-row loop, symmetric restore and ret",
    0x485e40: "paragraph-aligned after zeros, VGA register I/O and ret before zero fill",
}
RASTER = {
    0x401010: "frameless x87 pixel remap, 600 stride, shared MDK95 and 3DFX body",
    0x40f9c0: "frameless floating-point raster, ESP locals, repeated 600 stride",
    0x40fbb0: "frameless line stepping, 600 stride, register swap and carry",
    0x40fc50: "frameless remap variant, 600 stride and ADC at 0040fccc",
    0x4160c0: "frameless clipping against 600 by 360, ESP locals, saved registers",
    0x416260: "six-register save, fixed-point carry and conditional byte store",
    0x45d800: "six-register save, carry into source pointer and indexed word lookup",
    0x45d860: "parallel pixel loop, six-register save and ADC at 0045d883",
    0x45d8c0: "frameless unrolled word stores and repeated 600 pixel bounds",
    0x470b40: "seven-register save, unrolled carry stepping and word stores",
    0x470cdc: "frameless 360-row loop, paired byte loads and stores after 00470b40",
    0x485e40: "direct VGA port instructions after paragraph fill",
}


def asm_evidence(va):
    if 0x487c2c <= va < 0x488609:
        return "packed 55 8b ec copy helpers, unrolled movsd blocks at 00487cab and 00487ed0"
    if 0x488609 <= va < 0x48d141:
        return "shared-state pixel dispatch, relocated label tables at 0049b140 and 0049ba00"
    if 0x48d141 <= va < 0x48de71:
        return "segment setup and EBP-sharing helpers, computed transfers to repeated rep movsd tails"
    if 0x48de71 <= va < 0x48e13c:
        return "packed display helpers, direct port I/O, interrupt and string instructions"
    return RASTER.get(va)


# Watcom alignment forms from cyberstorm_recon.
def pad_len(code, k):
    """Length of a no-op filler instruction at code[k] (Watcom alignment padding), else 0.
    Recognises nop, mov r,r and lea r,[r+0] with disp8/disp32 and the no-index SIB forms."""
    if code.startswith(b"\x2e\x8b\xc0", k):
        return 3
    b0 = code[k]
    if b0 in (0x90, 0x00):
        return 1
    if k + 1 >= len(code):
        return 0
    m = code[k + 1]
    mod, reg, rm = m >> 6, (m >> 3) & 7, m & 7
    if b0 == 0x8B and mod == 3 and reg == rm:
        return 2
    if b0 != 0x8D or mod == 3 or mod == 0:
        return 0
    if rm == 4:  # SIB
        if k + 2 >= len(code):
            return 0
        sib = code[k + 2]
        if (sib >> 3) & 7 != 4 or sib & 7 != reg:
            return 0
        n = 3
    else:
        if rm != reg:
            return 0
        n = 2
    dl = 1 if mod == 1 else 4
    if code[k + n:k + n + dl] != bytes(dl):
        return 0
    return n + dl


PROLOGUE = (b"\x53", b"\x55", b"\x56", b"\x57", b"\x8b\x44\x24", b"\x8b\x54\x24", b"\x8b\x4c\x24",
            b"\x83\xec", b"\x2e\xff\x15", b"\x68", b"\x6a", b"\xa1", b"\xc7\x05")


def hx(v):
    return f"{v:08x}"


def window(img):
    start = img.image_base + img.section("AUTO").rva
    return start, start + len(img.section_bytes("AUTO"))


def ghidra(img):
    lo, hi = window(img)
    ranges, insns = defaultdict(list), {}
    with EXPORT.open(encoding="utf-8") as file:
        rows = csv.reader(file)
        if next(rows) != ["sha256", sha256_bytes(img.data)]:
            raise ValueError("Ghidra export for wrong image")
        for kind, addr, *fields in rows:
            va = int(addr, 16)
            if lo <= va < hi:
                if kind == "F":
                    ranges[va].append([int(s, 16) for s in fields])
                elif kind == "I":
                    insns[va] = int(fields[0])
    if not ranges or not insns:
        raise ValueError("missing analysis")
    return ranges, insns


def apply_overrides(spans, overrides):
    """Replace reviewed unowned gaps only, failing on stale or overlapping reviews."""
    starts = {s["va"]: i for i, s in enumerate(spans)}
    result = []
    cursor = 0
    for review in overrides:
        old, new = review["old"], review["replacement"]
        if not review["decision"] or not review["evidence"] or not old or not new:
            raise ValueError("incomplete inventory override")
        start = starts.get(old[0]["va"], -1)
        if start < cursor or spans[start:start+len(old)] != old:
            raise ValueError(f"{review['decision']}: stale or out-of-order spans")
        if (new[0]["va"] != old[0]["va"] or new[-1]["end"] != old[-1]["end"]
                or any("owner" in s for s in old + new)):
            raise ValueError(f"{review['decision']}: override changes ownership or extent")
        result.extend(spans[cursor:start])
        result.extend(new)
        cursor = start + len(old)
    result.extend(spans[cursor:])
    return result


def apply_held_reviews(funcs, review):
    """D46: boundary evidence from a public counterpart for uncalled library entries.

    Only third-party entries that are still held. Extents, eligibility and kind never change.
    """
    if review["decision"] != "D46" or not review["evidence"] or not review["source"]:
        raise ValueError("incomplete held review")
    for va, row in review["entries"].items():
        f = funcs.get(int(va, 16))
        if (not f or f["va"] != va or f["end"] != row["end"] or f["kind"] != "function" or f["eligible"]
                or f.get("provenance") != "third-party-mve" or f.get("range_conflicts") or f.get("held_evidence")
                or f["callers"] or f["ptr_refs"]
                or f["end_evidence"].split("+")[0] != "ret" or not row["public"] or not row["evidence"]):
            raise ValueError(f"stale held review at {va}")
        f["held_evidence"] = f"D46 public counterpart {row['public']}"
    # D60: one owner-approved entry without a public counterpart, admitted by the evidence of its own unit.
    named = review.get("named", {})
    if set(named) - {"00485ba0"}:
        raise ValueError("D60 names exactly one entry")
    for va, row in named.items():
        f = funcs.get(int(va, 16))
        order = sorted(funcs)
        k = order.index(int(va, 16)) if f else -1
        if (not f or row.get("decision") != "D60" or f["end"] != row["end"] or f["kind"] != "function" or f["eligible"]
                or f.get("provenance") != "third-party-mve" or f.get("range_conflicts") or f.get("held_evidence")
                or f["callers"] or f["ptr_refs"] or f["end_evidence"].split("+")[0] != "ret"
                or row.get("public") != "_movie_timer_elapsed" or row.get("tu") != "src/movie/mve_setup.c"
                or [f"{order[k-1]:08x}", f"{order[k+1]:08x}"] != row.get("neighbours") or not row.get("evidence")):
            raise ValueError(f"stale held review at {va}")
        f.update(held_evidence="D60 named review _movie_timer_elapsed", review_tu=row["tu"], review_public=row["public"])


FILL = ("", "90", "8bc0", "8d4000")


def review_d54(img, funcs, entries):
    """Two standalone units with unowned zero fill on both sides."""
    pins = {
        "00415540": ("00415536", "00415614", "00415620", "src/share/float_raster_wrap.c",
                     "raster_triangle_clipped_", "ret"),
        "00416d00": ("00416cf5", "00416f77", "00416f80", "src/main/gfx_span.c",
                     "gfx_line_fade_", "jmp"),
    }
    if entries.keys() != pins.keys():
        raise ValueError("incomplete D54 review")
    order = sorted(funcs)
    for va, row in entries.items():
        prior, end, successor, tu, public, terminal = pins[va]
        a, b, lo, hi = (int(s, 16) for s in (va, end, prior, successor))
        f = funcs.get(a)
        i = order.index(a) if f else 0
        if (not i or i+1 >= len(order) or order[i+1] != hi or funcs[order[i-1]]["end"] != prior
                or (row.get("previous_end"), row.get("end"), row.get("successor"),
                    row.get("tu"), row.get("public")) != (prior, end, successor, tu, public)
                or not row.get("unit") or not row.get("siblings")
                or f["va"] != va or f["end"] != end or f["code_end"] != end or f["size"] != b-a
                or f["kind"] != "function" or f["eligible"] or f["end_evidence"] != terminal
                or f.get("provenance") or f.get("range_conflicts") or f.get("held_evidence")
                or f["callers"] or f["ptr_refs"] or img.read_va(a, 3).hex() != "5589e5"
                or img.read_va(lo, a-lo) != bytes(a-lo) or img.read_va(b, hi-b) != bytes(hi-b)):
            raise ValueError(f"stale D54 review at {va}")
        if a == 0x415540:
            # Call raster_float, then restore and RET at 415613.
            edges = ((0x415609, "e8b2a3ffff8d65fc5e5dc3"),)
        else:
            # Both axes exit via 416de3 to RET 8. The last jump returns to 416ef7.
            edges = ((0x416dac, "7d35"), (0x416ede, "0f8dfffeffff"),
                     (0x416de3, "8d65f85f5e5dc20800"), (0x416f75, "eb80"))
        for site, encoding in edges:
            if img.read_va(site, len(encoding)//2).hex() != encoding:
                raise ValueError(f"stale D54 edge at {site:x}")
        f.update(held_evidence=f"D54 reviewed uncalled function {public}",
                 review_tu=tu, review_public=public)


def apply_uncalled_reviews(img, funcs, review):
    """D51: a named review admits the boundary of an uncalled game function; it says nothing about reachability.

    Every entry is re-checked against the image on each run, and only a still-held game function with no caller,
    no pointer and no conflict qualifies: paragraph-aligned frame start after zero fill from the previous extent,
    own terminal plus at most owned fill, and the next inventory entry at the end. The reviewed TU is bound too.
    """
    if review["decision"] != "D51" or not review["evidence"]:
        raise ValueError("incomplete uncalled review")
    order = sorted(funcs)
    for va, row in review["entries"].items():
        start = int(va, 16)
        f = funcs.get(start)
        if not f:
            raise ValueError(f"stale uncalled review at {va}")
        end, code_end = int(f["end"], 16), int(f["code_end"], 16)
        i = order.index(start)
        prev = funcs[order[i-1]] if i else None
        gap = start-int(prev["end"], 16) if prev else -1
        if (f["va"] != va or f["end"] != row["end"] or f["kind"] != "function" or f["eligible"]
                or f.get("provenance") or f.get("range_conflicts") or f.get("held_evidence")
                or f["callers"] or f["ptr_refs"] or f["end_evidence"].split("+")[0] != "ret"
                or start % 16 or img.read_va(start, 3).hex() != "5589e5"
                or not 0 <= gap < 16 or (gap and any(img.read_va(start-gap, gap)))
                or not 0 <= end-code_end <= 3 or img.read_va(code_end, end-code_end).hex() not in FILL
                or end not in funcs
                or not all(row.get(k) for k in ("tu", "public", "unit", "siblings"))
                or not row["tu"].startswith("src/") or not row["public"].endswith("_")):
            raise ValueError(f"stale uncalled review at {va}")
        f["held_evidence"] = f"D51 reviewed uncalled function {row['public']}"
        f["review_tu"] = row["tu"]
        f["review_public"] = row["public"]
    review_d54(img, funcs, review["D54"])


def apply_asm_reviews(funcs, spans, reviews):
    """Review existing extents only. Pin any owned alignment and Ghidra conflicts."""
    entries = {f["va"]: f for f in funcs}
    owned = defaultdict(list)
    for s in spans:
        if "owner" in s:
            owned[s["owner"]].append(s)
    for va, review in reviews.items():
        f, parts = entries.get(va), owned[va]
        cursor = va
        code = []
        padding = []
        for i, s in enumerate(parts):
            expected = "padding" if i % 2 else "asm-candidate"
            if s["va"] != cursor or s["end"] <= cursor or s["kind"] != expected:
                raise ValueError(f"stale assembly review at {va}")
            cursor = s["end"]
            if s["kind"] == "padding":
                padding.append([s["va"], s["end"]])
            else:
                code.append(s)
        if (not review["evidence"] or not f or not code or f["eligible"] or f["kind"] != "asm-candidate"
                or code[0]["va"] != va or code[-1]["end"] != f["code_end"]
                or padding != review.get("padding", [])
                or f.get("range_conflicts", []) != review.get("range_conflicts", [])
                or not (cursor == f["end"] == review["end"])):
            raise ValueError(f"stale assembly review at {va}")
        f.update(kind="asm", eligible=True)
        for s in code:
            s["kind"] = "asm"


def analyse(img):
    lo, hi = window(img)
    code = img.section_bytes("AUTO")
    ranges, insns = ghidra(img)
    evidence = defaultdict(set)
    refs, calls = defaultdict(list), defaultdict(list)
    for va, why in EXTRA_ENTRIES.items():
        evidence[va].add(why)
    for va in ranges:
        evidence[va].add("ghidra")
    evidence[img.image_base + img.entry_rva].add("entry")
    lib = defaultdict(set)
    names = defaultdict(set)
    hits = libscan.scan(img, libscan.pinned_libraries())
    dump_json(scratch() / "libraries.json", hits)
    for h in hits:
        if h["class"] != "exact+sites":
            continue
        a, b = h["va"], h["va"] + h["size"]
        label = Path(h["lib"]).stem + "/" + h["module"]
        for v in range(a, b):
            lib[v].add(label)
        for n, v in h["public_vas"].items():
            if a <= v < b:
                evidence[v].add("library-public")
                names[v].add(n)

    iat = {v: dll + "!" + n for dll, n, v in img.imports()}
    thunks = set()
    sites = img.reloc_sites()
    pointers = {}
    for site in sorted(sites):
        v = img.u32_va(site)
        if lo <= v < hi:
            pointers[site] = v
        if v in iat and lo+2 <= site < hi and code[site-lo-2:site-lo] == b"\xff\x25":
            thunks.add(site-2)
            names[site-2].add(iat[v])
            evidence[site-2].add("jmp-iat")

    # Contiguous relocated code pointers outside the listing suggest a table.
    listed = {v+k for v, n in insns.items() for k in range(n)}
    tables = set()
    for site in pointers:
        if lo <= site < hi and site not in listed and (site+4 in pointers or site-4 in pointers):
            tables.update(range(site, site+4))
    for site, v in pointers.items():
        if site not in tables and v not in tables:
            refs[v].append(hx(site))
            if v in insns or v in evidence or not lo <= site < hi:
                evidence[v].add("reloc-target")

    # Supplement the Ghidra listing by descending into missed callees and callbacks.
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    # Orphan entry after the initial trap loop, and common frame prologues
    # after linker alignment in otherwise unanalysed code.
    for off in range(4, len(code), 4):
        if (lo+off not in listed and code[off-4:off] == bytes(4)
                and code.startswith(PROLOGUE, off) and lo+off not in tables):
            evidence[lo+off].add("aligned-after-zero-fill")
    for off in range(0, len(code), 4):
        if code.startswith(b"\x55\x89\xe5", off) and lo+off not in listed and lo+off not in tables:
            evidence[lo+off].add("aligned-frame")
    starts = set(insns)
    covered = set(listed)
    terminal, branches, jumps = {}, set(), {}
    todo = list(sorted(evidence))

    def visit(pc, n, m, op):
        if m in ("ret", "retf", "iret", "int3", "hlt", "jmp"):
            terminal[pc+n] = m
        if (m.startswith("j") or m in ("call", "loop")) and op.startswith("0x"):
            target = int(op, 16)
            if lo <= target < hi and target not in tables:
                if m == "call":
                    evidence[target].add("call")
                    calls[target].append(hx(pc))
                else:
                    branches.add(target)
                    jumps[pc] = target
                if target not in covered:
                    todo.append(target)

    for pc, n in insns.items():
        off = pc-lo
        if code[off] in (0xc2, 0xc3, 0xca, 0xcb, 0xcc, 0xe8, 0xe9, 0xeb, 0xff, 0x0f, 0xe2, 0x2e) or 0x70 <= code[off] <= 0x7f:
            for _, size, m, op in md.disasm_lite(code[off:off+n], pc, 1):
                if size == n:
                    visit(pc, n, m, op)

    def descend():
        while todo:
            pc = todo.pop()
            while lo <= pc < hi and pc not in covered and pc not in tables:
                x = next(md.disasm_lite(code[pc-lo:pc-lo+15], pc, 1), None)
                if not x:
                    break
                _, n, m, op = x
                if any(v in covered or v in tables for v in range(pc, pc+n)):
                    break
                insns[pc] = n
                covered.update(range(pc, pc+n))
                visit(pc, n, m, op)
                pc += n
                if pc in terminal:
                    break
    # These parallel copy helpers push an interior address and return to it.
    # Eight relocated ECX values step through each unrolled string-copy tail.
    for tail in (0x48d9d5, 0x48de28):
        targets = {v for site,v in pointers.items() if tail-0xd3 <= site < tail}
        if set(range(tail,tail+64,8)) <= targets:
            todo.append(tail)
    # enterdb resumes after INT3 with a jump over a WVIDEO signature.
    if "clib3r/enterdb" in lib.get(0x482cc6, ()):
        todo.extend([0x482cc6,0x482cce])
    # Ghidra stops at ExitThread. thredwnt still emits two pops and a return.
    if "clib3r/thredwnt" in lib.get(0x4848c6, ()):
        todo.append(0x4848c6)
    todo.extend(sorted({pointers[v] for v in tables if v in pointers}))
    descend()

    def skip_pad(v):
        while v < hi and v not in tables and v not in evidence:
            n = pad_len(code, v-lo)
            if not n:
                break
            v += n
        return v

    # A return and fresh Watcom-style prologue can delimit an uncalled routine.
    done = set()
    while fresh := terminal.keys() - done:
        for end in sorted(fresh):
            done.add(end)
            v = skip_pad(end)
            if (v < hi and v not in branches and v not in tables
                    and terminal[end].startswith("ret") and code.startswith(PROLOGUE, v-lo)
                    and (v not in covered or v in starts and v % 4 == 0 and v != end)):
                evidence[v].add("after-return")
                todo.append(v)
        descend()

    for v in sorted(evidence):
        if code.startswith(PROLOGUE, v-lo):
            evidence[v].add("prologue")
        if v in terminal:
            evidence[v].add("after-" + terminal[v])
    # D36. Both apparent fills are MOV immediates inside a live frame.
    for interior, owner, why in (
        (0x4877b4, 0x487720, "fallthrough and JNE share ESI/EDI and 54h frame"),
        (0x487980, 0x487970, "inherited EAX and shared EBX restore and 5ch frame"),
    ):
        del evidence[interior]
        evidence[owner].add("D36 " + why)
    entries = sorted(v for v in evidence if v in insns and v not in tables)
    # Partition independently of any candidate. Gaps stay visible. A terminal
    # followed by unclaimed bytes ends an extent, keeping its nonzero filler.
    funcs, spans = [], []

    def span(a, b, kind, why, owner=None):
        if a < b:
            spans.append(dict(va=hx(a), end=hx(b), kind=kind, evidence=why,
                              **({"owner":hx(owner)} if owner is not None else {})))

    # AUTO includes a table of 256 16-byte records with a sequential
    # index at +4 and the same index byte at +9, plus related descriptors.
    records = set()
    for v in pointers.values():
        if (v+4096 <= hi and all(img.u32_va(v+16*k+4) == k and code[v-lo+16*k+9] == k
                                 for k in range(256))):
            records.update(range(v, v+4096))

    def gap(a, b):
        gap_start = a
        while a < b:
            start = a
            if a == 0x479751 and b == 0x4797c0 and a in sites and code.startswith(b"WATCOM C/C++32",a-lo+4):
                span(a,b,"data-in-code","relocated startup pointer and Watcom runtime banner")
                a = b
            elif a in records:
                while a < b and a in records:
                    a += 1
                span(start, a, "data-in-code", "256 indexed 16-byte records")
            elif a in tables:
                while a < b and a in tables:
                    a += 1
                span(start, a, "data-in-code", "relocated code pointer run")
            elif a not in covered and pad_len(code, a-lo) and (a == gap_start or a in terminal):
                while a < b and a not in covered and a not in tables and (n := pad_len(code, a-lo)) and a+n <= b:
                    a += n
                if a > start:
                    span(start, a, "padding", "unowned filler")
                else:
                    a += 1
                    span(start, a, "unknown", "partial filler")
            else:
                a += 1
                while a < b and a not in tables and a not in terminal and a not in records:
                    a += 1
                span(start, a, "unknown", "no supported entry")

    gap(lo, entries[0])
    for a, bound in zip(entries, entries[1:] + [hi]):
        kind = "import thunk" if a in thunks else "runtime-library" if a in lib else "function"
        if asm_evidence(a):
            kind = "asm-candidate"
            evidence[a].add(asm_evidence(a))
        if code.startswith(b"\x55\x89\xe5", a-lo) and not a % 4:
            evidence[a].add("aligned 55 89 e5")
        # A forward edge or later Ghidra body range can bridge an inline
        # switch table. Preserve each owned dword in the function extent.
        reach = max([a] + [x for x,y in ranges.get(a, []) if a <= x < bound])
        end = part = a
        while end in insns and end < bound and end not in tables:
            target = jumps.get(end, a)
            if target < bound:
                reach = max(reach, target)
            end += insns[end]
            if a in thunks:
                break
            if end < bound and end not in insns:
                if end == 0x482cc8 and code[end-lo:end-lo+6] == b"WVIDEO" and end+6 in branches:
                    span(part, end, kind, sorted(evidence[a]), a)
                    span(end, end+6, "data-in-code", "enterdb jumps over WVIDEO", a)
                    end = part = end+6
                    continue
                # Dead duplicate branches can separate two case bodies.
                if (end < reach and code[end-lo] in (0xe9,0xeb) and end not in tables):
                    x = next(md.disasm_lite(code[end-lo:end-lo+5], end, 1), None)
                    if x and int(x[3], 16) in insns and not any(k in covered for k in range(end,end+x[1])):
                        insns[end] = x[1]
                        terminal[end+x[1]] = "jmp"
                        continue
                nxt = skip_pad(end)
                after = nxt
                while after in tables and after < bound:
                    after += 1
                if after in insns and after < bound and (reach >= after or after in branches):
                    span(part, end, kind, sorted(evidence[a]) if part == a else "continued block", a)
                    span(end, nxt, "padding", "internal alignment", a)
                    span(nxt, after, "data-in-code", "embedded relocated code pointer run", a)
                    end = part = after
                else:
                    break
        if end > bound:
            raise ValueError("overlapping instructions")
        reason = terminal.get(end, "listing-end")
        if end == bound:
            reason += "+next-entry"
        span(part, end, kind, sorted(evidence[a]) if part == a else "continued block", a)
        stop = end
        while stop < bound and stop not in tables and code[stop-lo] and (n := pad_len(code, stop-lo)) and stop+n <= bound:
            stop += n
        span(end, stop, "padding", "Watcom filler", a)
        # D36. The bounded indirect jumps own these relocated targets.
        if a in (0x4861b0, 0x487970):
            base, count = (0x486794, 18) if a == 0x4861b0 else (0x487ba4, 7)
            if stop != base or not all(v in sites and a <= pointers[v] < end
                                       and pointers[v] in insns for v in range(base, base+4*count, 4)):
                raise ValueError("D36 dispatch changed")
            stop += count*4
            span(base, stop, "data-in-code", "D36 bounded dispatch to local cases", a)
            if a == 0x487970:
                if max(img.read_va(stop,18)) >= count:
                    raise ValueError("D36 selector outside table")
                span(stop, stop+18, "data-in-code", "D36 byte selectors read at 004879d1", a)
                stop += 18
        gap(stop, bound)
        # Flag conflicting ranges for review instead of certifying a split.
        conflicts = [hx(x) for x,y in ranges.get(a, []) if x < a or y >= end]
        eligible = (kind != "asm-candidate" and not conflicts and terminal.get(end) in ("ret", "retf", "jmp")
                    and bool(evidence[a] & {"call","ghidra","entry","library-public","jmp-iat","reloc-target"}))
        funcs.append(dict(eligible=eligible, **({"range_conflicts":conflicts} if conflicts else {}),
                          va=hx(a), end=hx(stop), code_end=hx(end), size=stop-a,
                          kind=kind, evidence=sorted(evidence[a]), end_evidence=reason,
                          callers=sorted(calls[a]), ptr_refs=refs[a],
                          **({"names":sorted(names[a])} if a in names else {}),
                          **({"members":sorted(lib[a])} if a in lib else {})))
    # D55 corrects only the kind of this D7 interval. Its single fixed opcode
    # is below libscan's threshold. D37 re-proves the archive identity and fields.
    bridge, = (f for f in funcs if f["va"] == "0048420e")
    part, = (s for s in spans if s.get("owner") == bridge["va"])
    if (bridge["kind"] != "function" or not bridge["eligible"] or bridge["size"] != 5
            or bridge["end"] != "00484213" or bridge["code_end"] != bridge["end"]
            or bridge["callers"] or bridge["ptr_refs"] != ["00492e00"]
            or img.read_va(0x48420e, 5).hex() != "e9a5e8f7ff"):
        raise ValueError("stale D55 interval")
    bridge["kind"] = part["kind"] = "runtime-library"
    bridge["names"] = ["__matherr"]
    bridge["members"] = ["math387r/__mtherr"]
    bridge["evidence"] = part["evidence"] = ["D55 reviewed PUBLIC", *bridge["evidence"]]
    apply_asm_reviews(funcs, spans, load_json(CONFIG / "asm_reviewed.json"))
    # D31 counts the C library within game code, excluding the intervening D28 assembly.
    for f in funcs:
        if f["kind"] == "function" and 0x485b80 <= int(f["va"],16) < 0x487c29:
            f["provenance"] = "third-party-mve"
    return dict(oracle=img.name, sha256=sha256_bytes(img.data), text=[hx(lo), hx(hi)],
                ghidra_entries=len(ranges), functions=funcs,
                spans=apply_overrides(spans, load_json(CONFIG / "inventory_overrides.json")))

def validate(img, data):
    lo, hi = window(img)
    if (data["oracle"], data["sha256"], data["text"]) != (img.name, sha256_bytes(img.data), [hx(lo),hx(hi)]):
        raise ValueError("inventory belongs to a different oracle")
    cursor, owners, counts = lo, {}, Counter()
    for s in data["spans"]:
        a, b = int(s["va"],16), int(s["end"],16)
        if a != cursor or b <= a or b > hi or not s["evidence"]:
            raise ValueError(f"gap, overlap or invalid span at {cursor:x}")
        if "owner" in s:
            owner = s["owner"]
            if owner not in owners:
                if owner != hx(a) or s["kind"] not in ("function","runtime-library","import thunk","asm","asm-candidate"):
                    raise ValueError("invalid owner")
                owners[owner] = [s["kind"], hx(b), hx(b)]
            else:
                if s["kind"] not in ("padding", "data-in-code", owners[owner][0]) or owners[owner][2] != hx(a):
                    raise ValueError("invalid owned padding")
                owners[owner][2] = hx(b)
                if s["kind"] == owners[owner][0]:
                    owners[owner][1] = hx(b)
        elif s["kind"] not in ("unknown","padding","data-in-code"):
            raise ValueError("missing owner")
        cursor = b
        counts[s["kind"]] += b-a
    if cursor != hi or list(owners) != [f["va"] for f in data["functions"]]:
        raise ValueError("incomplete partition")
    for f in data["functions"]:
        if (owners[f["va"]] != [f["kind"], f["code_end"], f["end"]]
                or f["size"] != int(f["end"],16) - int(f["va"],16)
                or not f["evidence"] or not f["end_evidence"]):
            raise ValueError("bad function record")
    return counts


def stats_dispatch(img, a, b, sites):
    """Audited ESI * 4 via [ebp-24h], unsigned guard and five exact cells."""
    return (img.name=="mdkd3d" and (a,b)==(0x432dcc,0x432de0)
            and img.read_va(0x432deb,2).hex()=="89c6"
            and img.read_va(0x432e82,15).hex()=="89f0dec1c1e002e8326904008945dc"
            and img.read_va(0x432ed4,14).hex()=="83fe0477448b45dcffa0cc2d4300"
            and 0x432ede in sites
            and [img.u32_va(p) for p in range(a,b,4)]==
                [0x432ee2,0x433009,0x433065,0x433079,0x4330d5])


def inventory(img, path=SNAPSHOT):
    data = load_json(path)
    validate(img, data)
    funcs = {int(f["va"],16): f for f in data["functions"]}
    # An unowned preceding table is a separate proof obligation of its reader.
    # Derive its length and dispatch from the oracle alone, never an object.
    sites = img.reloc_sites()
    for span in data["spans"]:
        if span["kind"] != "data-in-code" or "owner" in span:
            continue
        a, b = int(span["va"],16), int(span["end"],16)
        f = funcs.get(b)
        if f and span.get("object_prefix") is True:
            f["leading_aggregate"] = b-a
            continue
        if not f or (b-a) % 4:
            continue
        end = int(f["code_end"],16)
        if not all(v in sites and b <= img.u32_va(v) < end for v in range(a,b,4)):
            continue
        if stats_dispatch(img,a,b,sites) and funcs[0x432d40]["end"]==hx(a):
            f.update(leading_table=b-a,scaled_dispatch=0x432ede)
            continue
        for site in range(b+3,end-3):
            if site not in sites or img.u32_va(site) != a:
                continue
            op = img.read_va(site-3,3)
            if op[:2] == b"\xff\x24" and op[2] & 0xc7 == 0x85:
                f["leading_table"] = b-a
                break
    # Additional obligations derived from installed spans. Never change an end.
    previous = None
    terminals = ("ret","retf","jmp")
    for va,f in funcs.items():
        if (f["kind"]=="function" and not f["eligible"] and not f.get("range_conflicts")
                and f["end_evidence"].split("+")[0] in terminals):
            if any(int(s,16) in sites and img.u32_va(int(s,16))==va for s in f["ptr_refs"]):
                f["held_evidence"] = "HIGHLOW to entry"
            elif (previous and previous["end_evidence"].split("+")[0] in terminals
                  and "prologue" in f["evidence"] and va%4==0):
                end = int(previous["code_end"],16)
                if (int(previous["end"],16)==va and 0 <= va-end <= 3 and
                        (va==end or img.read_va(end,va-end).hex() in ("90","8bc0","8d4000"))):
                    f["held_evidence"] = previous["va"]+" terminal + alignment"
        previous = f
    apply_held_reviews(funcs, load_json(HELD_REVIEWS))
    apply_uncalled_reviews(img, funcs, load_json(UNCALLED_REVIEWS))
    for s in data["spans"]:
        if s["kind"]=="data-in-code" and "owner" in s:
            a,b = int(s["va"],16),int(s["end"],16)
            owner = int(s["owner"],16)
            funcs[owner].setdefault("embedded_data",[]).append((a,b))
            if (b-a)%4==0 and all(p in sites and owner<=img.u32_va(p)<int(funcs[owner]["code_end"],16)
                                  for p in range(a,b,4)):
                funcs[owner].setdefault("switch_ranges",[]).append((a,b))
    # A relocated array in an unowned gap, bounded by the next code entry.
    # Require the three x87 operands and four 12-byte records independently.
    a,b = 0x404b00,0x404b30
    if (b in funcs and img.read_va(0x405332,3).hex()=="6bd90c"
            and img.read_va(0x4053ba,3).hex()=="83f904"
            and all(v in sites and img.u32_va(v)==a+i*4
            for i,v in enumerate((0x40534d,0x405362,0x40538d)))
            and all("owner" not in s and s["kind"] in ("unknown","padding","data-in-code")
                    for s in data["spans"] if int(s["end"],16)>a and int(s["va"],16)<b)):
        funcs[b]["leading_aggregate"] = b-a
    return funcs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare regenerated map to canonical inventory")
    args = parser.parse_args()
    img = pe.load()
    data = analyse(img)
    print(dict(validate(img, data)))
    print("Ghidra", data["ghidra_entries"], "inventory", len(data["functions"]))
    output = scratch()
    dump_json((output if os.environ.get("MDK_SCRATCH") else BUILD) / "funcs.json", data)
    dump_json(output / PROPOSED.name, data)
    if args.check and data != load_json(SNAPSHOT):
        raise SystemExit("inventory differs, review required")


if __name__ == "__main__":
    main()
