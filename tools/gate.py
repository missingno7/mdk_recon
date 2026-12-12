"""Fresh Watcom compilation, authenticity checks and acceptance invariants."""
import argparse
import re
import tempfile
from pathlib import Path

import cc
import compare
import funcmap
import pe
import symbols
from common import CONFIG, INFRA, ROOT, SRC, load_json, sha256_file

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


def violations(text):
    text = re.sub(r"\\\r?\n", "", text)
    clean = TOKENS.sub(lambda m: " " if m[0].startswith("/") else m[0][0]*2, text)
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


def policy(path):
    if path.suffix.lower() not in (".c", ".h"):
        return ["only C translation units and headers supported"]
    return violations(path.read_text(encoding="latin-1"))


def tu_path(tu):
    path = (ROOT / tu).resolve()
    if (not path.is_relative_to(SRC.resolve()) or path.relative_to(ROOT).as_posix() != tu
            or path.suffix != ".c" or len(path.relative_to(SRC).parts) < 2):
        raise ValueError(f"expected src/dir/file.c, got {tu}")
    return path


def context(state):
    for name in load_json(CONFIG/"oracles.json")["oracles"]:
        pe.load(name)
    img = pe.load()
    funcs = funcmap.inventory(img)
    db = symbols.bindings(img, funcs, state)
    return img, funcs, db


def rebuild(src, tu, profile, context, at, find=False):
    prof = cc.profile(profile)
    bad = policy(src)
    if bad:
        raise ValueError(f"{src}: {bad}")
    before = sha256_file(src)
    INFRA.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=INFRA) as d:
        obj = Path(d)/"unit.obj"
        expanded = Path(d)/"unit.i"
        for out, extra in [(expanded, ["-p"]), (obj, [])]:
            rc, log = cc.compile_one(src,out,prof["flags"]+extra,prof["install"],prof["tool"],
                                     as_name=tu.removeprefix("src/") or None)
            if rc:
                raise ValueError(f"{src} compile failed\n{log}")
            if out == expanded:
                bad = violations(out.read_text(encoding="latin-1"))
                if bad:
                    raise ValueError(f"{src} after preprocessing: {bad}")
        if sha256_file(src) != before:
            raise ValueError("source changed during build")
        rows = list(compare.Comparison(compare.object_module(obj),*context,at,tu,find).reports())
        stamp = dict(profile=profile, options=prof, source_sha256=before,
                     preprocessed_sha256=sha256_file(expanded))
        return rows, stamp


def accepted(rows):
    return {r["name"]:dict(va=f"{r['va']:08x}", size=r["size"], local=r["local"])
            for r in rows if r["status"] == "STRICT"}


def protect(old, new):
    for name, row in old.items():
        if new.get(name) != row:
            raise ValueError(f"lost or changed STRICT extent {name}")


def verify(state, sources=None):
    """Rebuild all TUs, including peers, against one proposed or accepted state."""
    ctx = context(state)
    cc.install(cc.profile()["install"])
    seen = set()
    normalized = set()
    if state["tus"] and state["inventory_sha256"] != sha256_file(funcmap.SNAPSHOT):
        raise ValueError("inventory changed since acceptance")
    for tu, entry in state["tus"].items():
        src = (sources or {}).get(tu, tu_path(tu))
        rows, stamp = rebuild(src,tu,entry["profile"],ctx,{})
        if any(entry[k] != v for k,v in stamp.items()):
            raise ValueError(f"{tu}: build inputs changed")
        if not entry["functions"]:
            raise ValueError("empty accepted TU")
        protect(entry["functions"], accepted(rows))
        for row in entry["functions"].values():
            va = int(row["va"],16)
            if va in seen or ctx[1][va]["kind"] != "function":
                raise ValueError(f"duplicate or non-C claim {va:x}")
            seen.add(va)
        normalized.update(r["va"] for r in rows if r["status"] == "RELOC_NORMALIZED")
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
