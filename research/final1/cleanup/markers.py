"""Remove `UNRESOLVED` comments from functions that the ledger holds as STRICT, in a staging tree.

  python -B research/final1/cleanup/markers.py --tree build/k

A marker is stale when the function that follows it is accepted. The comment is removed; a comment on a line of its
own leaves that line empty so that the file's line numbers stay (they reach the code through __LINE__).
Markers before functions that are still open are kept and listed.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"tools"))
import symbols  # noqa: E402

MARK = re.compile(r"/\*\s*UNRESOLVED:[^*]*\*/[ \t]*")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tree", required=True)
    a = ap.parse_args()
    tree = Path(a.tree)
    state = symbols.ledger()
    removed = kept = 0
    for tu, entry in state["tus"].items():
        if not tu.endswith(".c"):
            continue
        p = tree/tu
        text = (p if p.is_file() else ROOT/tu).read_bytes().decode("latin-1")
        accepted = {n.rstrip("_").lstrip("_").split("@")[0] for n in entry["functions"]}
        out, pos, changed = [], 0, False
        for m in MARK.finditer(text):
            after = text[m.end():m.end()+600]
            f = re.search(r"\b([A-Za-z_]\w*)\s*\([^;{]*\)\s*\{", after)
            name = f.group(1) if f else None
            if name in accepted:
                out.append(text[pos:m.start()])
                pos = m.end()
                removed += 1
                changed = True
            else:
                kept += 1
                print(f"kept   {tu}:{text.count(chr(10), 0, m.start())+1} {m.group().strip()} before {name}")
        if changed:
            out.append(text[pos:])
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes("".join(out).encode("latin-1"))
    print(f"{removed} stale markers removed, {kept} kept")


if __name__ == "__main__":
    main()
