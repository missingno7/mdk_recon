"""Small, deterministic MDKD3D TU evidence packets. Diagnostic only."""
import argparse
from bisect import bisect_right
from collections import defaultdict
import csv
import json
import os
from pathlib import Path
import re
import struct
import sys

import capstone
import cc
from common import ROOT, CONFIG, SRC, load_json, oracle_entry, default_oracle, sha256_bytes, sha256_file, scratch
import funcmap
import notes
import symbols
import xref

RESEARCH = ROOT / "research"
INPUTS = """tumap/tus.csv tumap/functions.csv tumap/pools.csv tumap/boundaries.csv
mac/pc_names.csv crosswalk/names.csv crosswalk/globals.csv crosswalk/ps1_signatures.json
crosswalk/field_sites.csv crosswalk/pc_lines.csv ps1/types.json ps1/functions.json demo/correspondence.csv
demo/MDKDEMO.frames.json demo/MDKDEMO.asm.txt""".split()


def attempt_files():
    yield notes.MAIN
    yield from sorted(ROOT.glob("candidates/*/attempts.jsonl"))
    if os.environ.get("MDK_SCRATCH"):
        local = Path(os.environ["MDK_SCRATCH"]).resolve() / "attempts.jsonl"
        if local.is_relative_to(ROOT / "build"):
            yield local


def note_sources(tu):
    """Unrelated lanes are writing their logs concurrently."""
    lo, hi = number(tu["first_va"]), number(tu["end_va"])
    for path in [*attempt_files(), *ROOT.glob("candidates/*/REPORT.md")]:
        if path.is_file() and any(lo <= number(s) < hi for s in re.findall(
                r"(?i)\b00[0-9a-f]{6}\b", path.read_text(encoding="utf-8-sig", errors="replace"))):
            yield path


def stamp(tu):
    """Group large input sets by sorted path and content digest, including additions."""
    groups = {
        "oracle": [ROOT / oracle_entry(default_oracle())["path"]],
        "inventory": [funcmap.SNAPSHOT],
        "DB": [symbols.DATABASE],
        "ledger": [symbols.LEDGER],
        "profiles": [CONFIG / "toolchain.json", CONFIG / "oracles.json"],
        "research": [RESEARCH / p for p in INPUTS],
        "headers": (SRC / "include").rglob("*.h"),
        "notes": note_sources(tu),
        "tools": [ROOT / "tools" / (s + ".py") for s in
                  "capsule cc common pe funcmap notes xref symbols".split()],
    }
    out = [f"capstone {capstone.__version__} / SHA256"]
    for label, files in groups.items():
        pairs = [(p.relative_to(ROOT).as_posix(), sha256_file(p)) for p in sorted(files) if p.is_file()]
        digest = pairs[0][1] if label in ("oracle", "inventory", "DB", "ledger") and pairs else (
            sha256_bytes(json.dumps(pairs, separators=(",", ":")).encode()))
        out.append(f"{label} {digest}")
    return "\n".join(out)


def rows(path):
    with (RESEARCH / path).open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def number(s):
    return int(s, 16)


def indexed(path, key="pc_va"):
    return {number(r[key]): r for r in rows(path) if r[key]}


def select(query):
    choices = list(rows("tumap/tus.csv"))
    key = query.lower()
    found = [r for r in choices if r["tu_name"].lower() == key]
    if not found and re.fullmatch(r"(?:0x)?[0-9a-f]+", key):
        found = [r for r in choices if number(r["first_va"]) == number(key)]
    if len(found) != 1:
        raise ValueError("expected a unique tumap TU name or first VA")
    return found[0]


def segment(img, va):
    sec = img.section_at_rva(va - img.image_base)
    if not sec:
        return "?"
    if sec.name == ".bss":
        return "_BSS"
    # research/tumap/build_map.py pool cuts, a heuristic outside ledger contributions.
    if sec.name == "DGROUP" and va < 0x499a58:
        return "CONST" if va >= 0x492f18 else "_DATA"
    return sec.name


class Names:
    """Address annotations only. Never feed an inferred name or offset to compare."""
    def __init__(self, img, db):
        self.img = img
        self.db = {number(v["va"]): (n, v) for n, v in db.items()}
        self.starts = sorted(self.db)
        self.imports = {va: dll + "!" + n for dll, n, va in img.imports()}

    def lookup(self, va):
        name, row = self.db.get(va, ("", {}))
        if name:
            return name, row["status"]
        if va in self.imports:
            return self.imports[va], "import"
        i = bisect_right(self.starts, va)
        if i:
            base = self.starts[i-1]
            name, row = self.db[base]
            delta = va - base
            if row["kind"] == "data" and segment(self.img, va) == segment(self.img, base):
                if delta < row.get("size", 0):
                    return f"{name}+{delta:x}", row["status"]
                if "size" not in row and delta <= 256:
                    return f"{name}+{delta:x}?", "pending"
        return "", "pending"


def compact(s):
    for k, v in (("xmmword", "x"), ("qword", "q"), ("dword", ""), ("word", "w"), ("byte", "b")):
        s = s.replace(k + " ptr ", v)
    s = re.sub(r"\be([abcd])x\b", lambda m: m[1].upper(), s)
    s = re.sub(r"\be([bs])p\b", lambda m: "F" if m[1]=="b" else "P", s)
    s = re.sub(r"\be([sd])i\b", lambda m: "S" if m[1]=="s" else "I", s)
    return re.sub(r"\s*([,+*-])\s*", r"\1", s).replace("0x", "")


def pack_runs(lines):
    """Keep target labels on their own instruction. Fold only consecutive register saves/restores."""
    op = None
    regs = []
    for line in lines:
        match = re.fullmatch(r"(push|pop) ([ABCDFPSI])", line)
        if regs and (not match or match[1] != op):
            yield op + " " + "".join(regs)
            regs.clear()
        if match:
            op = match[1]
            regs.append(match[2])
        elif line == "movsd es:[I],[S]":
            yield "movsd"
        else:
            yield line
    if regs:
        yield op + " " + "".join(regs)


def literals(img, va):
    s = xref.literal(img, va)
    return json.dumps(s) if s and len(s) >= 2 else ""


def distinct(values):
    return ", ".join(dict.fromkeys(values)) or "-"


def ps_signature(r):
    params = ", ".join(p["type"] + " " + p["name"] for p in r["params"])
    return f"{r['return_type']} {r['name']}({params})"


def declarations():
    """Index complete top-level declarations, retaining nested anonymous structs."""
    for path in sorted((SRC / "include").rglob("*.h")):
        source = path.read_text(encoding="utf-8-sig")
        source = re.sub(r"/\*.*?\*/|//[^\n]*", " ", source, flags=re.S).replace("\\\n", " ")
        for key, body in re.findall(r"^\s*#define[ \t]+(\w+)([^\n]+)", source, re.M):
            if body.strip():
                yield path.name, {key}, f"#define {key}{body.strip() if body.startswith('(') else ' '+body.strip()}"
        source = re.sub(r"^\s*#.*$", "", source, flags=re.M)
        depth = start = 0
        for match in re.finditer(r"[{};]", source):
            token = match.group()
            if token == "{":
                depth += 1
            elif token == "}":
                depth -= 1
            elif depth == 0:
                decl = " ".join(source[start:match.end()].split())
                start = match.end()
                if "{" in decl:
                    left, right = decl.split("{", 1)[0], decl.rsplit("}", 1)[1]
                    keys = set(re.findall(r"(?:struct|union|enum)\s+(\w+)", left))
                    keys.update(re.findall(r"\b\w+\b", right))
                    if left.startswith("enum"):
                        keys.update(re.findall(r"(?:[{,])\s*(\w+)", decl))
                elif "(" in decl:
                    ptr = re.search(r"\(\s*(?:__\w+\s*)?\*\s*(\w+)", decl)
                    keys = {ptr[1]} if ptr else set(re.findall(r"\b(\w+)\s*\(", decl.split("(", 1)[0] + "("))
                else:
                    keys = set(re.findall(r"(\w+)\s*(?:\[[^\]]*\]\s*)*[,;]", decl))
                if keys:
                    yield path.name, keys, decl


def words(s):
    return set(re.findall(r"\b[A-Za-z_]\w*\b", s))


def layouts(seeds, offsets):
    # Follow by-value layout dependencies. A pointer alone need not expand an entire type graph.
    pool = list(declarations())
    needed = set(seeds)
    selected = defaultdict(list)
    while True:
        hits = [(f, keys, decl) for f, keys, decl in pool if keys & needed]
        if not hits:
            break
        for f, keys, decl in hits:
            pool.remove((f, keys, decl))
            selected[f].append(decl)
            if "{" in decl:
                needed.update(re.findall(r"(?:^|[{;])\s*(?:struct\s+|union\s+)?(\w+)\s+\w+", decl))
            else:
                needed.update(words(decl))
    for f, decls in sorted(selected.items()):
        yield "// " + f
        yield from decls
    types = load_json(RESEARCH / "ps1/types.json")
    aliases = {t["type_id"]: t["name"] for t in types if t["kind"] == "typedef"
               and t["name"] in needed and "type_id" in t}
    for t in types:
        name = aliases.get(t["name"], t["name"])
        if name not in needed or t["kind"] not in ("struct", "union"):
            continue
        members = t["members"]
        large = len(members) > 24
        fields = " ".join(f"{m['offset']}:{m['name']}:{m['type'].removeprefix('struct ')}" for m in members
                          if not large or m["offset"] in offsets)
        if large:
            fields += " (PC displacement hits only, decimal)"
        yield f"PS1 {name}[{t['size']}] {fields}"


def demo_slice(vas):
    pairs = [r for r in rows("demo/correspondence.csv") if r["retail_MDKD3D_address"]
             and number(r["retail_MDKD3D_address"]) in vas]
    if not pairs:
        yield "No paired demo frame."
        return
    frames = load_json(RESEARCH / "demo/MDKDEMO.frames.json")["frames"]
    asm = {}
    with (RESEARCH / "demo/MDKDEMO.asm.txt").open(encoding="utf-8") as f:
        for line in f:
            if re.match(r"^[0-9a-fA-F]{8}\s", line):
                asm[number(line[:8])] = " ".join(line[8:].split())
    for pair in pairs:
        addr = pair["demo_address"]
        yield f"{pair['retail_MDKD3D_address']} ~ {addr} {pair['confidence']} {pair['evidence']}"
        frame = frames.get(addr)
        if not frame:
            yield "No bounded frame."
            continue
        a = number(addr)
        yield f"frame {frame['frame']} spill {frame['spill']} span {frame['span']}"
        targets = {number(x) for pc, op in asm.items() if a <= pc < a + frame["span"]
                   for x in re.findall(r"^j\w+\s+(0x[\da-f]+)", op)}
        for pc, op in asm.items():
            if a <= pc < a + frame["span"]:
                yield (f"{pc:x}: " if pc in targets else "") + compact(op)


class Capsule:
    def __init__(self, tu):
        self.tu = tu
        self.name = tu["tu_name"]
        self.lo, self.hi = number(tu["first_va"]), number(tu["end_va"])
        self.x = xref.Index()
        self.img = self.x.img
        self.funcs = funcmap.inventory(self.img)
        self.vas = [v for v in self.x.starts if self.lo <= v < self.hi]
        self.state = symbols.ledger()["tus"]
        self.names = Names(self.img, symbols.load())
        self.mac = indexed("mac/pc_names.csv")
        self.ps = indexed("crosswalk/names.csv")
        self.globals = indexed("crosswalk/globals.csv")
        self.sigs = load_json(RESEARCH / "crosswalk/ps1_signatures.json")
        self.map = indexed("tumap/functions.csv", "va")
        self.users = defaultdict(set)
        for r in self.map.values():
            for a in r["dg_bss"].split():
                self.users[number(a)].add(r["tu_name"])
        self.refs = sorted({number(r["target"]) for v in self.vas for r in self.x.references(v)
                            if r["section"] in ("DGROUP", ".bss")})
        self.ids = {v: f"D{i}" for i, v in enumerate(self.refs)}
        self.types = set()
        self.calls = set()
        self.offsets = {0}
        self.claims, self.peers, self.blocks = {}, {}, []
        for path, entry in self.state.items():
            for name, row in entry["functions"].items():
                self.claims[number(row["va"])] = (path, name, row)
            for name, va in entry.get("peers", {}).items():
                self.peers[number(va)] = (path, name)
            for seg, block in entry.get("data", {}).items():
                base = number(block["va"])
                self.blocks.append((base, base + block["size"], seg, path))
        path = next((self.claims[v][0] for v in self.vas if v in self.claims), "")
        self.path = path or tu["path"].replace("../mdksrc/", "src/") or f"src/main/{self.name}.c"
        self.tables = {}
        for v in self.vas:
            f = self.funcs[v]
            for a, b in f.get("switch_ranges", []):
                self.tables[a] = (b, v)
            if "leading_table" in f:
                self.tables[v-f["leading_table"]] = (v, v)

    def label(self, va, status=False):
        name, state = self.names.lookup(va)
        if va in self.claims:
            state = "matched"
            name = name or self.claims[va][1]
        name = (name or self.mac.get(va, {}).get("mac_name") or self.ps.get(va, {}).get("c_name")
                or self.map.get(va, {}).get("working_label") or f"sub_{va:x}")
        return f"{name}@{va:x}/{state}" if status else name

    def inventory(self):
        yield "start..end (exclusive) bytes class DB/status | Mac signature/confidence | PS1 name/confidence | ledger"
        for v in self.vas:
            f = self.funcs[v]
            name, db = self.names.db.get(v, ("-", {}))
            m, p = self.mac.get(v), self.ps.get(v)
            mac = m["signature"] + "/" + m["confidence"] if m else "-"
            ps = p["c_name"] + "/" + p["confidence"] if p else "-"
            claim = "-"
            if v in self.claims:
                path, public, row = self.claims[v]
                claim = f"{path} {public}" + (" local" if row["local"] else "")
                if row.get("held-boundary"):
                    claim += " held-boundary"
            elif v in self.peers:
                claim = "peer only " + " ".join(self.peers[v])
            hold = "" if f["eligible"] else " HELD " + f.get("held_evidence", str(f["evidence"]))
            yield (f"{v:08x}..{f['end']} {f['size']} {f['kind']}{hold} {name}/{db.get('status','-')} "
                   f"| {mac} | {ps} | {claim}")
            if db.get("aliases"):
                yield "  aliases " + distinct(db["aliases"])
            if self.map.get(v, {}).get("end") != f["end"]:
                yield "  WARNING tumap stale or absent at this canonical entry"
        for r in rows("tumap/boundaries.csv"):
            if number(r["va"]) >= self.lo and r["cut"] == "1":
                yield f"cut {r['va']} {r['tu']} {r['relation']} gap={r['gap_bytes']} refs={r['refs_into_gap'] or '-'}"
                if number(r["va"]) >= self.hi:
                    break
        for s in self.x.data["spans"]:
            a, b = number(s["va"]), number(s["end"])
            if a >= self.hi or b <= self.lo or ("owner" in s and s["kind"] != "data-in-code"):
                continue
            if a not in self.tables:
                yield f"{a:08x}..{b:08x} {s['kind']} {s['evidence']}"
        for a, (b, v) in self.tables.items():
            entries = " ".join(f"L{self.img.u32_va(i)-v:x}" for i in range(a, b, 4))
            yield f"switch {a:08x}..{b:08x} {(b-a)//4} HIGHLOW -> {v:08x} {entries}"
        for v in self.vas:
            if "leading_aggregate" in self.funcs[v]:
                yield f"leading aggregate {v-self.funcs[v]['leading_aggregate']:08x}..{v:08x}"
        for r in rows("crosswalk/pc_lines.csv"):
            if number(r["pc_va"]) in self.vas:
                yield f"{r['site']} {r['path']} possible line {r['possible_line']}"

    def assembly(self, v):
        f = self.funcs[v]
        desc = self.x.describe(v)
        targets = {number(c.get("target") or c["iat"]) for c in desc["callees"]}
        self.calls.update(targets)
        callers = distinct(self.label(number(r["function"])) + "@" + r["function"] if r["function"]
                           else "site@" + r["site"] for r in desc["callers"])
        callee = [self.label(t, True) for t in sorted(targets)]
        callee.extend("?" + compact(i["operand"]) for i in desc["indirect_calls"])
        yield f"\n### {v:08x} {self.label(v)}"
        yield "\n~~~"
        yield f"callers {callers}"
        yield "callees " + distinct(callee)
        if f["ptr_refs"]:
            yield "pointer sites " + distinct(f["ptr_refs"])
        instructions = [i for a, b in self.x.spans[v] for i in self.x.md.disasm_lite(self.img.read_va(a,b-a), a)]
        labels = {number(op) for _, _, m, op in instructions if m.startswith(("j", "loop"))
                  and op.startswith("0x")}
        for a, (b, owner) in self.tables.items():
            if owner == v:
                labels.update(self.img.u32_va(i) for i in range(a, b, 4))
        for pc, n, m, op in instructions:
            for disp in re.findall(r"\+ (0x[\da-f]+|\d+)\]", op):
                self.offsets.add(int(disp, 0))
            label = f"L{pc-v:x}: " if pc in labels else ""
            if op.startswith("0x") and m.startswith(("j", "loop", "call")) and "," not in op:
                dest = number(op)
                if m != "call" and v <= dest < number(f["end"]):
                    op = f"L{dest-v:x}"
                else:
                    op = self.label(dest)
            extra = ""
            for site in range(pc, pc+n):
                if site not in self.x.site_set:
                    continue
                dest = self.img.u32_va(site)
                key = self.ids.get(dest) or self.label(dest)
                if dest in self.tables:
                    key = f"switch_{dest:x}"
                marker = f"@{site-v:x}:{key[1:]}" if dest in self.ids else f"@{site-v:x}={key}"
                if hex(dest) in op:
                    op = op.replace(hex(dest), marker, 1)
                else:
                    extra += " " + marker
                s = literals(self.img, dest) if dest not in self.x.site_set else ""
                if s:
                    extra += " " + s
            yield label + (m + " " + compact(op)).rstrip() + extra
        if f["code_end"] != f["end"]:
            yield f"code end {f['code_end']} ({f['end_evidence']})"
        yield "~~~"


    def data(self):
        # Collapse only consecutive, unnamed BSS references with a uniform stride.
        lines = list(self.data_lines())
        i = 0
        while i < len(lines):
            line = lines[i]
            i += 1
            match = re.fullmatch(r"D(\d+) ([\da-f]+) _BSS (\S+) (.*?)(?:\+([\da-f]+)\?)?/pending", line)
            if not match:
                yield line
                continue
            index, addr, owner, name, delta = match.groups()
            n = 1
            while i < len(lines):
                offset = f"+{number(delta)+4*n:x}?" if delta else ""
                expected = f"D{int(index)+n} {number(addr)+4*n:08x} _BSS {owner} {name}{offset}/pending"
                if lines[i] != expected:
                    break
                i += 1
                n += 1
            yield line + (f" through D{int(index)+n-1} {number(addr)+4*(n-1):08x} stride 4" if n > 1 else "")

    def data_lines(self):
        yield "Pool cuts per tumap. Private references suggest ownership only. ? = possible offset, no proven size."
        yield "Bytes from reference (up to 16, private _DATA to 160), clipped at next target or known end. * = relocated dword."
        for r in rows("tumap/pools.csv"):
            if r["tu_name"] == self.name:
                yield "private targets " + distinct(k+" "+r[k+"_range"] for k in ("data","const","bss") if r[k+"_range"])
        used = set()
        for i, va in enumerate(self.refs):
            name, status = self.names.lookup(va)
            delta = re.search(r"\+([\da-f]+)", name)
            if delta:
                self.offsets.add(number(delta[1]))
            self.types.update(words(name.split("+")[0]))
            seg = segment(self.img, va)
            users = self.users[va]
            owner = ("shared" if len(users)>1 else next(iter(users), "-")+"?")
            limit = self.refs[i+1] if i+1 < len(self.refs) else va+16
            for a, b, kind, path in self.blocks:
                if a <= va < b:
                    seg, owner = kind, Path(path).stem
                    if a not in used:
                        yield f"ledger {path} {kind} {a:08x}..{b:08x}"
                        used.add(a)
                    limit = min(limit, b)
            r = self.names.db.get(va, ("", {}))[1]
            cap = 160 if seg == "_DATA" and users == {self.name} and limit-va <= 160 else 16
            if va in self.x.site_set and limit-va > 160:
                cap = 4
            limit = min(limit, va + r.get("size", cap), va+cap)
            raw = ""
            if seg != "_BSS":
                section = self.img.section("DGROUP")
                limit = min(limit, self.img.image_base+section.rva+section.filesize)
                raw = self.img.read_va(va, limit-va).hex()
                if seg == "CONST" and not literals(self.img, va):
                    for kind, width in [("f", 4), ("d", 8)]:
                        if limit >= va+width:
                            value, = struct.unpack("<"+kind, self.img.read_va(va,width))
                            if 1e-6 <= abs(value) <= 1e6:
                                raw += f" {kind}?{value:.8g}"
                for site in range(va, limit):
                    if site in self.x.site_set:
                        dest = self.img.u32_va(site)
                        raw += f" *{site:x}->{dest:x}/{segment(self.img,dest)}" + literals(self.img, dest)
            p = self.globals.get(va)
            if p:
                self.types.update(words(p["ps1_type"]))
                raw += f" PS1 {p['ps1_type']} {p['c_name']}/{p['confidence']}"
            yield f"D{i} {va:08x} {seg} {owner} {name or '-'}/{status} {raw}".rstrip()

    def types_and_prototypes(self):
        port = load_json(RESEARCH / "ps1/functions.json")
        for v in sorted(set(self.vas) | self.calls):
            sig = self.sigs.get(f"{v:08x}")
            self.types.add(self.label(v))
            m = self.mac.get(v)
            if m:
                if v in self.vas:
                    self.types.update(words(m["signature"]))
                if v not in self.vas:
                    yield f"{v:08x} Mac {m['signature']}/{m['confidence']}"
            if sig:
                s = ps_signature(sig)
                yield f"{v:08x} PS1 {s.replace('struct ', '')} {sig['ps1_source'].split(chr(92))[-1]}"
                if v in self.vas:
                    self.types.update(words(s))
                    source = port[sig["ps1_index"]]
                    if source["address"] == number(sig["sym"]) and source.get("locals"):
                        locals_text = distinct(p["name"] + ":" + p["type"].removeprefix("struct ")
                                               for p in source["locals"])
                        self.types.update(words(locals_text))
                        yield "  locals " + locals_text
        for r in rows("crosswalk/field_sites.csv"):
            if number(r["pc_va"]) in self.vas:
                self.types.add(r["struct"])
                yield f"{r['pc_site']} {r['struct']}.{r['field']} PC {r['pc_offset']} PS1 {r['ps1_offset']}"
        yield from layouts(self.types, self.offsets)

    def attempts(self):
        seen = set()
        sources = list(note_sources(self.tu))
        for p in (p for p in sources if p.suffix == ".jsonl"):
            for r in notes.read(p):
                if not self.lo <= number(r["va"]) < self.hi:
                    continue
                key = json.dumps(r, sort_keys=True)
                if key not in seen:
                    seen.add(key)
                    yield f"{r['va']} {r['lane']} {r['verdict']} {r['hyp']} -> {r['result']}"
        if not seen:
            yield "No recorded family in docs or candidates."
        keys = [f"{v:08x}" for v in self.vas]
        for p in sorted(p for p in sources if p.suffix == ".md"):
            lines = p.read_text(encoding="utf-8-sig", errors="replace").splitlines()
            hits = [s for s in lines if any(k in s.lower() for k in keys)]
            if hits:
                yield f"{p.relative_to(ROOT).as_posix()} ({len(hits)} hits) {hits[0][:180]}"
                if p.parent.name == self.tu["lane"].replace("-", ""):
                    for line in lines:
                        if re.match(r"^\|\s*(?:CONST|_DATA|_BSS)\s*\|", line):
                            yield "prior proposal only " + line[:200]

    def body(self):
        t = self.tu
        yield f"# {self.name} [{self.lo:08x},{self.hi:08x})"
        yield (f"\n{len(self.vas)} entries / {t['bytes']} tumap function bytes. Object start hint "
               f"{t['object_start_hint']}. TU {t['confidence']}. {t['evidence']}")
        yield f"\nSecondary deltas (tumap) MDK95 {t['mdk95_deltas'] or '-'}, MDK3DFX {t['mdk3dfx_deltas'] or '-'}."
        yield "\nInstalled inventory governs. Names from ports and tumap are leads. Ledger claims are a snapshot."
        yield "\n## Inventory\n\n~~~"
        yield from self.inventory()
        yield "~~~\n\n## Oracle"
        yield ("\nHex operands and offsets. L = function offset, @offset:index = HIGHLOW at function+offset "
               "to decimal D index below. A B C D F P S I = eax ebx ecx edx ebp esp esi edi. "
               "Adjacent push/pop registers run left to right. "
               "Memory defaults to dword, b/w/q/x = 1/2/8/16 bytes. Strings are printable DGROUP candidates.")
        for v in self.vas:
            yield from pack_runs(self.assembly(v))
        for heading, lines in [
            ("Referenced data", self.data()),
            ("Declaration leads (verify PC packing and port offsets)", self.types_and_prototypes()),
            ("1996 demo only (frame spans, hex)", pack_runs(demo_slice(self.vas))),
            ("Prior attempts and report pointers", self.attempts()),
        ]:
            yield f"\n## {heading}\n\n~~~"
            yield from lines
            yield "~~~"
        lane = t["lane"].replace("-", "")
        c = f"candidates/{lane}/{self.name}"
        profile = cc.default_profile(self.path)
        yield "\n## Reproduce from root"
        yield (f"\nPath {'from ledger' if self.path in self.state else 'from tumap' if t['path'] else 'provisional'}. "
               "Adjust lane to assignment. Supply candidate and evidenced map first.")
        yield "\n~~~powershell"
        yield "$env:PYTHONUTF8='1'"
        yield f"$env:MDK_SCRATCH='build/{lane}'"
        yield f"python -B tools/capsule.py {self.name} --out candidates/{lane}/capsule.md"
        args = f"{c}.c --tu {self.path} --profile {profile} --placements {c}.placements.json"
        yield "python -B tools/loop.py " + args
        yield "python -B tools/try.py " + args + " --json --segments"
        yield f"python -B tools/parked.py build/{lane}/try.json --json"
        yield "~~~"


def generate(query):
    tu = select(query)
    header = stamp(tu)
    body = "\n".join(Capsule(tu).body())
    if stamp(tu) != header:
        raise ValueError("inputs changed during generation, retry")
    return f"<!--\n{header}\n-->\n{body}\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tu")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path, help="exit 1 for a stale or edited capsule")
    args = parser.parse_args()
    try:
        if args.out:
            path = args.out.resolve()
            if path.suffix != ".md" or not any(path.is_relative_to((ROOT / d).resolve()) for d in ("build","candidates")):
                parser.error("--out must be a Markdown file under build/ or candidates/")
        data = generate(args.tu).encode("utf-8")
        if args.check:
            stale = data != args.check.read_bytes()
            print("stale" if stale else "current")
            return int(stale)
        if args.out:
            scratch(path.parent)
            path.write_bytes(data)
        else:
            sys.stdout.buffer.write(data)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
