"""Turn the field names that passed membertest.py into member accesses, in a staging tree.

  python -B research/final1/fields/convert.py --tree build/k [--table build/fv/out/table.json]

For every (unit, name) pair of the table that kept every accepted function STRICT, replaces the name (and
FIELD(name)) by the member expression of TREE/port/include/fields.h (or the repository's when the tree has none).
Reports the names that no unit uses as a symbol any more (TREE/fields_unused.json). Their declarations in
src/include/fields.h stay: removing a declaration moves the BSS of other units. Units are taken from the tree when
present, else from src/.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"tools"))
sys.path.insert(0, str(Path(__file__).parent))
import membertest  # noqa: E402
import tidy        # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tree", required=True)
    ap.add_argument("--table", default=str(ROOT/"build/fv/out/table.json"))
    ap.add_argument("--skip", default="", help="comma list of unit:name pairs to leave alone")
    a = ap.parse_args()
    tree = Path(a.tree)

    def get(rel):
        p = tree/("inc/"+rel[len("src/include/"):] if rel.startswith("src/include/") else rel)
        return (p if p.is_file() else ROOT/rel).read_bytes().decode("latin-1")

    def put(rel, text):
        p = tree/("inc/"+rel[len("src/include/"):] if rel.startswith("src/include/") else rel)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text.encode("latin-1"))

    port_h = get("port/include/fields.h")
    fields = {}
    for line in port_h.splitlines():
        m = re.match(r"\s*#define\s+(?:MDK_FIELD_)?(\w+)\s+\((.+)\)\s*$", line)
        if m and not m.group(2).startswith("MDK_"):
            fields.setdefault(m.group(1), m.group(2))
    skip = set(a.skip.split(",")) if a.skip else set()
    done = []
    for row in json.loads(Path(a.table).read_text()):
        tu = row["tu"]
        names = {n for n in row["kept"] if f"{Path(tu).name}:{n}" not in skip}
        if not names:
            continue
        text = get(tu)
        new, n = membertest.rewrite(text, names, fields)
        if n:
            put(tu, new)
            done.append((tu, sorted(names), n))
            print(f"{tu}: {n} uses of {sorted(names)} are members now")
    # which names are still used by a unit as a symbol of their own?
    units = sorted({p.relative_to(ROOT).as_posix() for p in (ROOT/"src").rglob("*.c")})
    src_h = get("src/include/fields.h")
    declared = re.findall(r"^extern\s[^;(]*?\b(\w+)\s*(?:\[[^\]]*\])?;", src_h, re.M)
    used = set()
    for tu in units:
        text = get(tu)
        if '"fields.h"' not in text and "fields.h" not in text:
            continue
        toks = tidy.lex(text)
        for i, t in enumerate(toks):
            if t.kind == "id" and t.text in declared and not (i and toks[i-1].kind == "op" and toks[i-1].text in (".", "->")):
                used.add(t.text)
    unused = [n for n in declared if n not in used]
    # The declarations stay: removing one moves the BSS of other units (Watcom orders uninitialised data by groups of
    # 25 declarations; 31 units changed when the 20 unused ones were dropped). fields.h says which are unused.
    print("no unit uses these as symbols of their own any more:", unused)
    (tree/"fields_unused.json").write_text(json.dumps(dict(unused=unused, converted=done), indent=1))


if __name__ == "__main__":
    main()
