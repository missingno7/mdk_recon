"""Offsets and sizes of structure members as Watcom lays them out (the compiler computes them, nothing runs).

  python -B research/final1/damp/layout.py HEADER TYPE [TYPE ...]      prints name, offset, size, declaration

Generates `unsigned long t[] = { offsetof(T, m), sizeof(((T *)0)->m), ... }` for every member (anonymous unions and
structures flattened), compiles it with the project's Watcom profile and reads the table from the object's data.
"""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"tools"))
sys.path.insert(0, str(ROOT/"research/final1/fields"))
import abtest  # noqa: E402
import cc      # noqa: E402
import omf     # noqa: E402


def layout(header, typ, inc=None):
    body = abtest.struct_body(typ) if inc is None else None
    if body is None:
        import re
        text = re.sub(r"/\*.*?\*/", lambda m: " "*len(m.group()), Path(inc or ROOT/"src/include", header).read_text("latin-1"), flags=re.S)
        m = list(re.finditer(r"\}\s*"+re.escape(typ)+r"\s*;", text))[0]
        depth, k = 0, m.start()
        while True:
            if text[k] == "}":
                depth += 1
            elif text[k] == "{":
                depth -= 1
                if not depth:
                    body = text[k+1:m.start()]
                    break
            k -= 1
    mem = abtest.members(body)
    src = f'#include <stddef.h>\n#include "{header}"\nunsigned long layout_table[] = {{\n'
    src += "".join(f"    offsetof({typ}, {m}), sizeof((({typ} *)0)->{m}),\n" for m in mem)
    src += f"    sizeof({typ}) }};\n"
    with tempfile.TemporaryDirectory(dir=ROOT/"build"/"dm") as d:
        c = Path(d)/"layout.c"
        c.write_text(src)
        obj = Path(d)/"u.obj"
        prof = cc.profile("base")
        rc, log = cc.compile_one(c, obj, prof["flags"], prof["install"], prof["tool"], extra_include=[inc] if inc else [],
                                 as_name="main\\layout.c")
        if rc:
            raise SystemExit(log)
        mod, _ = omf.parse_module(obj.read_bytes())
        i = next(i for n, i, o, l in mod.publics if n == "_layout_table")
        data = bytes(mod.segments[i].data)
    vals = [int.from_bytes(data[k:k+4], "little") for k in range(0, len(data), 4)]
    rows = [(vals[2*k], vals[2*k+1], m, mem[m]) for k, m in enumerate(mem)]
    return sorted(rows, key=lambda r: (r[0], -r[1])), vals[2*len(mem)]


if __name__ == "__main__":
    header = sys.argv[1]
    for typ in sys.argv[2:]:
        rows, size = layout(header, typ)
        print(f"{typ}: {size} bytes")
        for off, n, name, decl in rows:
            print(f"  {off:04x} {n:4d} {name:24s} {decl.replace('@', name)}")
