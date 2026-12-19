"""Rename identifiers by token (not inside strings or comments) in src/, port/ and play/, writing into a staging tree.

  python -B research/final1/cleanup/ids.py --tree build/k OLD=NEW [OLD=NEW ...] [--files a.c,b.h] [--scope FUNC]

--files limits the rename to those file names; --scope limits it to the body of one function (for a local).
Member names are renamed only where they follow `.` or `->` when given as `.OLD=NEW`; a plain OLD=NEW skips tokens
after `.`/`->` (so a global and a member of the same spelling stay apart). Prints the count per file.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"tools"))
import tidy  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tree", required=True)
    ap.add_argument("pairs", nargs="+")
    ap.add_argument("--files", default="")
    ap.add_argument("--scope", default="")
    a = ap.parse_args()
    tree = Path(a.tree)
    pairs = [p.split("=", 1) for p in a.pairs]
    only = set(a.files.split(",")) if a.files else None
    for base in ("src", "port", "play"):
        for p in sorted((ROOT/base).rglob("*")):
            if not p.is_file() or p.suffix.lower() not in (".c", ".h") or (only and p.name not in only):
                continue
            rel = p.relative_to(ROOT).as_posix()
            out = tree/("inc/"+rel[len("src/include/"):] if rel.startswith("src/include/") else rel)
            text = (out if out.is_file() else p).read_bytes().decode("latin-1")
            lo, hi = 0, len(text)
            if a.scope:
                m = re.search(r"\b"+re.escape(a.scope)+r"\s*\([^;{]*\)\s*\{", text)
                if not m:
                    continue
                lo = m.end()-1
                depth, k = 0, lo
                while True:
                    depth += text[k] == "{"
                    depth -= text[k] == "}"
                    if not depth:
                        break
                    k += 1
                hi = k
            toks = tidy.lex(text)
            for m in tidy.TOKEN.finditer(text):                  # macro bodies too
                if m.lastgroup == "pp":
                    for t in tidy.lex(m.group()[1:]):
                        t.start += m.start()+1
                        t.end += m.start()+1
                        toks.append(t)
            toks.sort(key=lambda t: t.start)
            edits = []
            for i, t in enumerate(toks):
                if t.kind != "id" or not lo <= t.start < hi:
                    continue
                member = i and toks[i-1].kind == "op" and toks[i-1].text in (".", "->")
                for old, new in pairs:
                    if old.startswith("."):
                        if member and t.text == old[1:]:
                            edits.append((t.start, t.end, new))
                    elif t.text == old and not member:
                        edits.append((t.start, t.end, new))
            if not edits:
                continue
            for s, e, new in sorted(set(edits), reverse=True):
                text = text[:s]+new+text[e:]
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(text.encode("latin-1"))
            print(f"{rel}: {len(set(edits))}")


if __name__ == "__main__":
    main()
