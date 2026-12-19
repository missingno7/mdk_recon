"""Mark every use of a field through its own symbol as FIELD(name), in a staging tree, and reduce the port's header.

  python -B research/final1/fields/uniform.py --tree build/k

Before: a shared unit named such a field bare (`damp_arena->ntris`) or as FIELD(name) when the bare name collided with
a member or a local, and port/include/fields.h had to `#define` the bare names back to members, under a list of
per-unit conditions because the same word is a local or a member name elsewhere.
After: every such use is `FIELD(name)`. In the matching build FIELD(name) is `name` (src/include/mdk.h), so the
objects cannot change. In the port FIELD(name) is the member, from one unconditional table. A reader sees at the
site that this access goes through the field's own symbol because the original compiler needs it there
(research/final1/fields/REPORT.md).
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"tools"))
import tidy  # noqa: E402


def parse_port(text):
    """{name: (expression, None | ("in", units) | ("not", units))} from the present port header."""
    out, stack = {}, []
    lines = text.replace("\\\n", " ").splitlines()
    for line in lines:
        s = line.strip()
        if s.startswith("#if"):
            units = set(re.findall(r"defined\(MDK_UNIT_(\w+)\)", s))
            stack.append(("not" if "!defined(MDK_UNIT" in s else "in", units) if units else None)
        elif s.startswith("#endif"):
            if stack:
                stack.pop()
        cond = next((c for c in reversed(stack) if c), None)
        m = re.match(r"#define\s+MDK_FIELD_(\w+)\s+(\(.+\))\s*$", s)
        if m:
            out.setdefault(m.group(1), [m.group(2), "never"])            # so far only through FIELD(): a bare use is another thing
            continue
        m = re.match(r"#define\s+(\w+)\s+MDK_FIELD_(\w+)\s*$", s)
        if m:
            out.setdefault(m.group(2), [None, None])[1] = cond          # bare name active under cond
            continue
        m = re.match(r"#define\s+(\w+)\s+(\(.+\))\s*$", s)
        if m and m.group(1) not in ("FIELD",) and "mouse_position" not in m.group(2) and m.group(1) != "palette_changed":
            out[m.group(1)] = [m.group(2), cond]
    return out


def active(cond, unit):
    if cond == "never":
        return False
    if cond is None:
        return True
    kind, units = cond
    return (unit in units) if kind == "in" else (unit not in units)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tree", required=True)
    a = ap.parse_args()
    tree = Path(a.tree)

    def path(rel):
        return tree/("inc/"+rel[len("src/include/"):] if rel.startswith("src/include/") else rel)

    def get(rel):
        p = path(rel)
        return (p if p.is_file() else ROOT/rel).read_bytes().decode("latin-1")

    def put(rel, text):
        p = path(rel)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text.encode("latin-1"))

    port = get("port/include/fields.h")
    table = parse_port(port)
    declared = set(re.findall(r"^extern\s[^;(]*?\b(\w+)\s*(?:\[[^\]]*\])?;", get("src/include/fields.h"), re.M))
    names = {n: v for n, v in table.items() if n in declared and v[0]}
    total = 0
    used = set()
    for p in sorted((ROOT/"src").rglob("*.c")):
        rel = p.relative_to(ROOT).as_posix()
        text = get(rel)
        unit = p.stem
        if unit == "drawobj":
            # it switched the bare name off and on again for one member access in between; FIELD() needs neither
            text = text.replace("#undef tri_is_floor\n", "\n", 1)
            k = text.find('#include "fields.h"\n', text.find("DRAW_objects_nosort"))
            if k > 0:
                text = text[:k]+text[k+len('#include "fields.h"'):]
            put(rel, text)
        toks = tidy.lex(text)
        for m in tidy.TOKEN.finditer(text):                               # macro bodies of the unit too
            if m.lastgroup == "pp" and re.match(r"\s*#\s*define", m.group()):
                body = re.match(r"\s*#\s*define\s+\w+(?:\([^)\n]*\))?", m.group())
                for t in tidy.lex(m.group()[body.end():]):
                    t.start += m.start()+body.end()
                    t.end += m.start()+body.end()
                    toks.append(t)
        toks.sort(key=lambda t: t.start)
        edits = []
        for i, t in enumerate(toks):
            if t.kind != "id" or t.text not in names:
                continue
            prev = toks[i-1] if i else None
            pp = toks[i-2] if i > 1 else None
            if prev is not None and prev.kind == "op" and prev.text in (".", "->"):
                continue
            if prev is not None and prev.text == "(" and pp is not None and pp.text == "FIELD":
                used.add(t.text)
                continue
            if not active(names[t.text][1], unit):
                continue                                                # here the word is a local or a member name
            edits.append((t.start, t.end, f"FIELD({t.text})"))
            used.add(t.text)
        for s, e, new in sorted(edits, reverse=True):
            text = text[:s]+new+text[e:]
        if edits:
            put(rel, text)
            total += len(edits)
    # the port header: one table
    head = port[:port.index("/* FIELD is used only when both spellings occur in one source. */")]
    lines = ["/* A shared unit writes FIELD(name) where the original compiler needs the field's own symbol",
             " * (src/include/fields.h). Here every such name is the member of its record. */",
             "#undef FIELD", "#define FIELD(name) MDK_FIELD_##name"]
    lines += [f"#define MDK_FIELD_{n} {names[n][0]}" for n in sorted(used)]
    mouse = ("\n#if defined(MDK_UNIT_optperf)\n"
             "/* The matching build declares the mouse record under the name of its first member, pointer_x (mouse.h).\n"
             " * Take the record address before pointer_x takes on its field meaning. */\n"
             "static MouseStruct *const mouse_position = &mouse;\n"
             "#define pointer_x (mouse_position->pointer_x)\n"
             "#define pointer_y (mouse_position->pointer_y)\n"
             "#endif\n")
    tail = mouse+"\n#endif /* MDK_SHARED_UNIT */\n#endif\n"
    put("port/include/fields.h", head+"\n".join(lines)+"\n"+tail)
    print(f"{total} bare uses marked FIELD(); the port table has {len(used)} names")
    print("declared in src/include/fields.h but used by no unit as a symbol:", sorted(declared-used))


if __name__ == "__main__":
    main()
