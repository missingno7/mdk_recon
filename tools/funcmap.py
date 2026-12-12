"""Combine Ghidra ranges, x86 control flow and WLINK evidence. Never update the snapshot."""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

import capstone
import libscan
import pe
from common import BUILD, CONFIG, INFRA, dump_json, load_json, sha256_bytes

SNAPSHOT = CONFIG / "functions.json"
EXPORT = BUILD / "ghidra/export.csv"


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


def analyse(img):
    lo, hi = window(img)
    code = img.section_bytes("AUTO")
    ranges, insns = ghidra(img)
    evidence = defaultdict(set)
    refs, calls = defaultdict(list), defaultdict(list)
    for va in ranges:
        evidence[va].add("ghidra")
    evidence[img.image_base + img.entry_rva].add("entry")
    lib = defaultdict(set)
    names = defaultdict(set)
    hits = libscan.scan(img, libscan.pinned_libraries())
    dump_json(INFRA / "libraries.json", hits)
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
            if a in records:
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
        gap(stop, bound)
        # Flag conflicting ranges for review instead of certifying a split.
        conflicts = [hx(x) for x,y in ranges.get(a, []) if x < a or y >= end]
        eligible = (not conflicts and terminal.get(end) in ("ret", "retf", "jmp")
                    and bool(evidence[a] & {"call","ghidra","entry","library-public","jmp-iat","reloc-target"}))
        funcs.append(dict(eligible=eligible, **({"range_conflicts":conflicts} if conflicts else {}),
                          va=hx(a), end=hx(stop), code_end=hx(end), size=stop-a,
                          kind=kind, evidence=sorted(evidence[a]), end_evidence=reason,
                          callers=sorted(calls[a]), ptr_refs=refs[a],
                          **({"names":sorted(names[a])} if a in names else {}),
                          **({"members":sorted(lib[a])} if a in lib else {})))
    return dict(oracle=img.name, sha256=sha256_bytes(img.data), text=[hx(lo), hx(hi)],
                ghidra_entries=len(ranges), functions=funcs, spans=spans)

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
                if owner != hx(a) or s["kind"] not in ("function","runtime-library","import thunk","asm"):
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


def inventory(img):
    data = load_json(SNAPSHOT)
    validate(img, data)
    return {int(f["va"],16): f for f in data["functions"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare regenerated map to canonical inventory")
    args = parser.parse_args()
    img = pe.load()
    data = analyse(img)
    print(dict(validate(img, data)))
    print("Ghidra", data["ghidra_entries"], "inventory", len(data["functions"]))
    dump_json(BUILD / "funcs.json", data)
    if args.check and data != load_json(SNAPSHOT):
        raise SystemExit("inventory differs, review required")


if __name__ == "__main__":
    main()
