"""Fresh C and assembly builds, authenticity checks and acceptance invariants."""
import argparse
import re
import tempfile
from pathlib import Path

import asm
import cc
import compare
import data_tables
import funcmap
import object_data
import pe
import symbols
from common import scratch, CONFIG, ROOT, SRC, load_json, sha256_file

# Keep quoted text intact while removing comments, then hide literal bodies.
TOKENS = re.compile(r'''"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|/\*.*?\*/|//[^\n]*''', re.S)
BANNED = [
    (r"\b_*asm_*\b", "inline assembly"),
    (r"\b_*emit_*\b", "byte emission"),
    (r"#\s*pragma\s+_*aux\b[^\n]*=", "pragma aux body"),
    (r"\b_+pragma\b", "compiler pragma operator"),
    (r"\]\s*=\s*\{\s*(?:\(?\s*(?:0x[\da-f]+|\d+)[ul]*\s*\)?\s*,\s*){3}", "numeric array blob"),
    (r"^\s*#\s*(?:line\b|\d)", "line directive"),
]


INLINE = CONFIG/"inline_routines.json"
ROUTINE = re.compile(r'#[ \t]*pragma[ \t]+aux[ \t]+(\w+)[ \t]*=[ \t]*((?:"[^"\n]*"[ \t]*)+)(parm[^"\n;]*);')
MNEMONICS = {"D45": {"fld", "fmul", "fadd", "faddp", "fsubp", "fxch", "fstp", "fistp", "mov"},
             "D49": {"mov", "push", "add", "sub", "or", "xor", "inc", "dec", "jb", "jae", "je", "jne", "fnstcw", "fldcw"},
             "D50": {"rdtsc", "pushfd", "popfd", "pushf", "popf", "pop", "push", "mov", "xor", "and", "cmp", "setne", "sete", "sahf",
                     "lahf", "div", "cpuid", "cli", "in", "out"}}


def splice(text):
    return re.sub(r"\\\r?\n", "", text)


def inline_routines(header=None):
    """D45, D49, D50: the reviewed original inline routines, as exact statements. Any change to a header needs a new pin.
    With header: only those of that file."""
    out = {}
    for pin in load_json(INLINE)["headers"]:
        path = ROOT/pin["header"]
        if sha256_file(path) != pin["sha256"]:
            raise ValueError(f"{pin['header']} differs from its {pin['decision']} pin")
        found = {}
        for m in ROUTINE.finditer(splice(path.read_text(encoding="latin-1"))):
            lines = [re.sub(r"^\s*[a-z]\w*:\s*", "", line) for line in re.findall(r'"([^"]*)"', m[2])]   # without labels
            if not MNEMONICS[pin["decision"]].issuperset(line.split()[0] for line in lines if line):
                raise ValueError(f"unreviewed instruction in {m[1]}")
            found[m[1]] = " ".join(m[0].split())
        if list(found) != pin["routines"] or found.keys() & out.keys():
            raise ValueError(f"inline routines differ from the {pin['decision']} list")
        if header in (None, path):
            out.update(found)
    return out


def violations(text, inline=(), *, tu=None, tables=None):
    """inline holds the exact statements that the reviewed header may contribute to preprocessed text."""
    text = splice(text)
    if inline:
        text = ROUTINE.sub(lambda m: " " if " ".join(m[0].split()) in inline else m[0], text)
    clean = TOKENS.sub(lambda m: " " if m[0].startswith("/") else m[0][0]*2, text)
    if tables is not None:
        try:
            clean = data_tables.screen(clean,tu,tables)
        except ValueError as exc:
            return [str(exc)]
    bad = [reason for rx,reason in BANNED if re.search(rx,clean,re.I|re.M)]
    aliases = {"char", "uint8_t", "int8_t", "byte", "uchar", "u_char", "int8", "uint8", "__int8"}
    for decl in re.findall(r"\btypedef\s+([^;{}]+);",clean,re.I):
        words = re.findall(r"\w+",decl.lower())
        if words and "*" not in decl and aliases.intersection(words[:-1]):
            aliases.add(words[-1])
    byte_type = r"\b(?:" + "|".join(sorted(aliases)) + r")\b"
    if re.search(byte_type + r'[^;{}]*\[[^;{}]*\]\s*=\s*[{"]',clean,re.I):
        bad.append("initialized byte array")
    if re.search(r'(?:\\x[0-9a-fA-F]{2}|\\[0-7]{3}){3}', text):
        bad.append("escaped bytes")
    return bad


def policy(path, *, tu=None, tables=None):
    if path.suffix.lower() == ".asm":
        try:
            asm.tables(path.read_bytes().decode("latin-1"))
        except ValueError as exc:
            return [str(exc)]
        return []
    if path.suffix.lower() not in (".c", ".h"):
        return ["expected C, header or assembly source"]
    for pin in load_json(INLINE)["headers"]:
        if path.resolve() == (ROOT/pin["header"]).resolve():
            return violations(path.read_text(encoding="latin-1"), inline_routines(ROOT/pin["header"]).values())
    if tu is None and path.suffix==".c" and path.resolve().is_relative_to(SRC.resolve()):
        tu = path.resolve().relative_to(ROOT).as_posix()
        tables = set()
    return violations(path.read_text(encoding="latin-1"),tu=tu,tables=tables)


def tu_path(tu):
    path = (ROOT / tu).resolve()
    if (not path.is_relative_to(SRC.resolve()) or path.relative_to(ROOT).as_posix() != tu
            or path.suffix not in (".c", ".asm") or len(path.relative_to(SRC).parts) < 2):
        raise ValueError(f"expected src/dir/file.c or src/dir/file.asm, got {tu}")
    return path


def context(state, catalog=None):
    for name in load_json(CONFIG/"oracles.json")["oracles"]:
        pe.load(name)
    img = pe.load()
    funcs = funcmap.inventory(img)
    db = symbols.bindings(img, funcs, state, catalog=catalog)
    return img, funcs, db


def compile_checked(src, tu, profile, segments=False, objects=None):
    suffix = src.suffix.lower()
    if suffix not in (".c", ".asm") or (tu and Path(tu).suffix != suffix):
        raise ValueError("source and TU language mismatch")
    profile = profile or cc.default_profile(tu or src.name)
    prof = cc.profile(profile)
    before = sha256_file(src)
    stamp = dict(profile=profile, options=prof, source_sha256=before)
    with tempfile.TemporaryDirectory(dir=scratch()) as d:
        obj = Path(d)/"unit.obj"
        if suffix == ".asm":
            data, tables, stamp["assembler"] = asm.checked(src.read_bytes(), d, prof)
            obj.write_bytes(data)
        else:
            coff = profile == "msvc42" and prof["tool"] == "cl"
            if not coff and prof["tool"] != "wcc386":
                raise ValueError("expected C compiler profile")
            if coff:
                stamp["coff"] = load_json(CONFIG/"toolchain.json")["installs"][prof["install"]]
            raw, preprocessed = set(), set()
            bad = policy(src,tu=tu,tables=raw)
            if bad:
                raise ValueError(f"{src}: {bad}")
            expanded = Path(d)/"unit.i"
            for out, extra in [(expanded, ["/EP" if coff else "-p"]), (obj, [])]:
                rc, log = cc.compile_one(src,out,prof["flags"]+extra,prof["install"],prof["tool"],
                                         as_name=tu.removeprefix("src/") or None)
                if rc:
                    raise ValueError(f"{src} compile failed\n{log}")
                if out == expanded:
                    bad = violations(out.read_text(encoding="latin-1"), inline_routines().values(),
                                     tu=tu,tables=preprocessed)
                    if bad:
                        raise ValueError(f"{src} after preprocessing: {bad}")
                    if raw != preprocessed:
                        raise ValueError(f"{src}: table definitions changed after preprocessing")
            stamp["preprocessed_sha256"] = sha256_file(expanded)
        if sha256_file(src) != before:
            raise ValueError("source changed during build")
        mod = compare.object_module(obj)
        if (mod.dialect == "coff") != ("coff" in stamp):
            raise ValueError("object format does not match profile")
        if suffix == ".asm":
            if [s.name for s in mod.segments if s and compare.code(s)] != ["_TEXT"]:
                raise ValueError("expected one assembly _TEXT segment")
            mod.asm_tables = tables
        else:
            emitted = {n[1:] for n,_,_,_ in mod.publics if n.startswith("_") and n[1:] in data_tables.TABLES}
            if raw != emitted:
                raise ValueError(f"{src}: expected reviewed table definitions")
            for name in raw:
                data_tables.definition(pe.load("mdkd3d"),mod,tu,name)
            mod.reviewed_tables = raw
        if segments:
            stamp["segments"] = [dict(name=s.name,size=s.size,cls=s.cls,hex=bytes(s.data).hex(),
                                      publics=[dict(name=n,offset=o,local=l) for n,i,o,l in mod.publics if i==si])
                                 for si,s in enumerate(mod.segments) if s]
        if objects is not None:
            objects[tu] = (mod, obj.read_bytes())
        return mod, stamp


class GateComparison(compare.Comparison):
    """Keep the original whole-buffer failure details for gate diagnostics."""
    def __init__(self, *args, **kwargs):
        self.failures = {}
        super().__init__(*args,**kwargs)

    def evaluate(self, si, lo, hi, va, public=None):
        proof = super().evaluate(si,lo,hi,va,public)
        seg = self.m.segments[si]
        if object_data.initialized(seg) and proof["status"]!="STRICT":
            details = proof["problems"]+proof["missing"]
            if not all(seg.covered):
                details.append(f"first uncovered byte at +{seg.covered.index(0):x}")
            self.failures[seg.name] = f"{va:08x} " + ", ".join(details)
        return proof

    def reports(self):
        for row in super().reports():
            entry = self.funcs.get(row["va"])
            if entry and hasattr(self.m, "asm_tables"):
                if entry["kind"] != "asm" or not entry["eligible"]:
                    row["problems"].append("requires an eligible reviewed assembly entry")
                lo, va = row["offset"], row["va"]
                allowed = list(entry.get("embedded_data", []))
                if "owned_data" in row:
                    allowed.append(row["owned_data"])
                for a,b in self.m.asm_tables:
                    if b <= lo + row.get("diff_base",va) - va or a >= lo + row["size"]:
                        continue
                    if not any(x <= va+a-lo and va+b-lo <= y for x,y in allowed):
                        row["problems"].append("assembly data overlaps instructions")
                if row["problems"]:
                    row["status"] = "DIFF"
                    row.pop("closure",None)
            for name,reason in row.get("data_errors",{}).items():
                if reason=="whole segment proof failed" and name in self.failures:
                    row["data_errors"][name] = reason+" at "+self.failures[name]
            yield row


def rebuild(src, tu, profile, context, at, find=False, segments=False, data_map=None, legacy=False,
            objects=None):
    mod,stamp = compile_checked(src,tu,profile,segments,objects)
    return list(GateComparison(mod,*context,at,tu,find,data_map,legacy).reports()),stamp


def accepted(rows):
    return {r["name"]:dict(va=f"{r['va']:08x}", size=r["size"], local=r["local"],
                           **{k:r[k] for k in ("held-boundary","owned_data") if k in r})
            for r in rows if r["status"] == "STRICT"}


def failure_details(rows, names):
    errors = {}
    details = []
    for r in rows:
        errors.update(r.get("data_errors",{}))
        if r["name"] in names:
            details.extend(r.get("problems",[])+r.get("missing",[]))
    details = [f"{n} {reason}" for n,reason in errors.items()]+details[:6]
    return " ("+", ".join(details)+")" if details else ""


def protect(old, new, rows=()):
    for name, row in old.items():
        if new.get(name) != row:
            raise ValueError(f"lost or changed STRICT extent {name}"+failure_details(rows,{name}))


def check_records(tu, expected, records, rows):
    if records==expected:
        return
    changes = []
    for name in sorted(records.keys() | expected.keys()):
        old,new = expected.get(name,{}),records.get(name,{})
        if old==new:
            continue
        fields = sorted(k for k in old.keys() | new.keys() if old.get(k)!=new.get(k))
        sites = sorted(set(old.get("sites",[])) ^ set(new.get("sites",[])))
        changes.append(f"{name} {fields}"+(f" at {sites[:4]}" if sites else ""))
    raise ValueError(f"{tu}: data obligations changed "+", ".join(changes)+failure_details(rows,()))


class Claims(set):
    def __init__(self):
        super().__init__()
        self.pending = set()
        self.held = set()
        self.restored = set()
        self.rows = {}
        self.certificates = {}
        self.runtime = {}
        self.d39 = {}
        self.audit = None


def verify(state, sources=None, catalog=None, *, objects=None, refresh_d39=False):
    """Rebuild all TUs, including peers, against one proposed or accepted state."""
    if ("certificates" in state) != ("runtime-library" in state):
        raise ValueError("missing D32 or D37 publication")
    if ("certificates" in state) != ("D39" in state):
        raise ValueError("missing D39 publication or prerequisites")
    if objects is None:
        objects = {}
    catalog = symbols.load() if catalog is None else catalog
    ctx = context(state,catalog)
    cc.install(cc.profile()["install"])
    seen = Claims()
    witnesses = set()
    peer_witnesses = set()
    library_used = False
    used = []
    normalized = set()
    if state["tus"] and state["inventory_sha256"] != sha256_file(funcmap.SNAPSHOT):
        raise ValueError("inventory changed since acceptance")
    for tu, entry in state["tus"].items():
        src = (sources or {}).get(tu, tu_path(tu))
        legacy = "data_version" not in entry
        if legacy and entry["profile"] == "msvc42":
            raise ValueError("COFF requires versioned data obligations")
        if legacy and ("data" in entry or "data_map" in entry):
            raise ValueError("unversioned data obligations")
        if not legacy and (entry["data_version"]!=1 or "data" not in entry):
            raise ValueError("missing data obligations")
        data_map = {n:int(v,16) for n,v in entry.get("data_map",{}).items()}
        rows, stamp = rebuild(src,tu,entry["profile"],ctx,{},data_map=data_map,legacy=legacy,
                              objects=objects)
        records = object_data.obligations(rows,entry["functions"])
        publics = {r["name"]:r for r in rows}
        if len(set(data_map.values()))!=len(data_map) or any(
                n not in publics or va not in ctx[1] for n,va in data_map.items()):
            raise ValueError("invalid data anchor map")
        for name,addr in entry.get("peers",{}).items():
            peer = publics.get(name)
            if not peer or peer["va"]!=int(addr,16) or peer["va"] not in ctx[1]:
                raise ValueError(f"{tu}: missing or moved peer {name}")
        if not legacy:
            check_records(tu,entry["data"],records,rows)
        object_data.reserve(used,tu,records)
        if any(entry.get(k) != v for k,v in stamp.items()):
            raise ValueError(f"{tu}: build inputs changed")
        if not entry["functions"]:
            raise ValueError("empty accepted TU")
        protect(entry["functions"], accepted(rows),rows)
        for result in rows:
            if result["status"]=="STRICT_RESTORED":
                seen.restored.add(result["va"])
            if result["name"] not in entry["functions"]:
                continue
            seen.rows[result["va"]] = (tu,result)
            if result.get("closure")=="pending-binding":
                seen.pending.add(result["va"])
            if result.get("held-boundary"):
                seen.held.add(result["va"])
            for dep in result["dependencies"]:
                library_used |= dep["source"]=="lib"
                if dep["source"]=="hypothesis":
                    for site,label,target in result["resolved"]:
                        if dep["name"]==label:
                            witnesses.add((tu,result["name"],site,label,target))
                        if (dep["name"] in entry.get("peers",{}) and target==dep["va"]
                                and (label==dep["name"] or label.startswith("seg:"))):
                            peer_witnesses.add((tu,result["name"],site,dep["name"],target))
        for row in entry["functions"].values():
            va = int(row["va"],16)
            kind = "asm" if tu.endswith(".asm") else "function"
            if va in seen or ctx[1][va]["kind"] != kind:
                raise ValueError(f"duplicate or wrong inventory kind for {tu} at {va:x}")
            seen.add(va)
        normalized.update(r["va"] for r in rows if r["status"] == "RELOC_NORMALIZED")
    data_tables.prove(ctx[0],state,objects,seen.rows)
    if library_used:
        symbols.check_libraries(catalog,ctx[0])
    for n,r in catalog.items():
        if r["status"]=="hypothesis":
            w = r.get("witness",{})
            evidence = peer_witnesses if w.get("same_object") else witnesses
            if (r["tu"],w.get("public"),w.get("site"),symbols.external(n,r),w.get("target")) not in evidence:
                raise ValueError(f"hypothesis without accepted reference {n}")
    if "certificates" in state:
        import objcert
        import runtime
        seen.audit = objcert.audit(state,ctx[1],seen,objects,catalog)
        seen.certificates = objcert.protect(state["certificates"],seen.audit)
        fresh = runtime.derive(state,*ctx,seen-seen.pending)
        runtime.protect(state.get("runtime-library"),fresh)
        seen.runtime = fresh
        # D32 and D37 must never depend on closure earned below. Only the
        # newly derived records authorize discharge, including on promotion.
        seen.d39 = object_data.d39(ctx[0],ctx[2],state,objects,seen,objcert.membership(ctx[1],seen))
        object_data.protect_d39(state["D39"],seen.d39["records"],refresh=refresh_d39)
        for key in seen.d39["records"]:
            va = int(key,16)
            row = seen.rows[va][1]
            row["dependencies"] = [dict(d,source="D39") if d["source"]=="object-bss" else d
                                   for d in row["dependencies"]]
            if not any(d["source"]=="hypothesis" for d in row["dependencies"]):
                row["closure"] = "closed"
                seen.pending.remove(va)
    return ctx[1], seen, normalized-seen


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", nargs="+",type=Path)
    failures = 0
    for src in parser.parse_args().sources:
        problems = policy(src)
        print(src, problems or "raw policy OK")
        failures += bool(problems)
    raise SystemExit(int(bool(failures)))
