"""List code references whose absolute address lies just below the start of a known data object.

Watcom folds the constant of an index into the displacement: msg[line][++col - 1] stores at msg-1+...,
so the relocated word points before the object it addresses. Such a field resolves to object+addend,
which D17 refuses unless the site is reviewed. This lists candidates for that review; it accepts nothing.

    python tools/negaddend.py [--gap 8] [--back 12]

For each HIGHLOW in game code whose word is 1..gap bytes below a catalog data object (and not inside the
previous object, when its size is known) it prints the site, the instruction, the object and addend, and
whether the index register of the memory operand is incremented within the previous --back instructions.
Only indexed operands are listed, and by default only those with such an increment.
"""
import argparse
import bisect

import capstone
from capstone import x86

import funcmap
import pe
from common import CONFIG, load_json


def data_objects():
    out = {}
    for name, row in load_json(CONFIG/"symbols.json")["symbols"].items():
        if row.get("kind") == "data" and row.get("va"):
            out.setdefault(int(row["va"], 16), name)
    return out


def instructions(md, img, start, end):
    return list(md.disasm(bytes(img.read_va(start, end-start)), start))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--gap", type=int, default=8)
    ap.add_argument("--back", type=int, default=12)
    ap.add_argument("--all", action="store_true", help="also list indexed fields without a preceding increment")
    args = ap.parse_args()
    img = pe.load()
    funcs = funcmap.inventory(img)
    starts = sorted(v for v, f in funcs.items() if f["kind"] in ("function", "asm"))
    objects = data_objects()
    bases = sorted(objects)
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    md.detail = True
    cache = {}
    rows = []
    for site, kind in img.relocs():
        if kind != 3:
            continue
        i = bisect.bisect_right(starts, site) - 1
        if i < 0 or not starts[i] <= site < starts[i] + funcs[starts[i]]["size"]:
            continue
        word = img.u32_va(site)
        j = bisect.bisect_right(bases, word)
        if j >= len(bases) or word in objects:
            continue
        base = bases[j]
        if not 0 < base - word <= args.gap:
            continue
        f = starts[i]
        if f not in cache:
            cache[f] = instructions(md, img, f, f + funcs[f]["size"])
        code = cache[f]
        k = next((n for n, ins in enumerate(code) if ins.address <= site < ins.address + ins.size), None)
        if k is None:
            continue
        ins = code[k]
        mem = [op.mem for op in ins.operands if op.type == x86.X86_OP_MEM]
        regs = {md.reg_name(r) for m in mem for r in (m.index, m.base) if r}
        inc = [p for p in code[max(0, k - args.back):k]
               if p.mnemonic in ("inc", "add") and p.operands and p.operands[0].type == x86.X86_OP_REG
               and md.reg_name(p.operands[0].reg) in regs]
        if regs and (inc or args.all):
            rows.append((site, ins, objects[base], word - base, regs, inc))
    for site, ins, name, addend, regs, inc in rows:
        note = ", ".join(f"{p.address:08x} {p.mnemonic} {p.op_str}" for p in inc) or "no increment of " + (
            "/".join(sorted(regs)) or "an index register")
        print(f"{site:08x}  {ins.address:08x} {ins.mnemonic} {ins.op_str:<34} {name}{addend:+d}  [{note}]")
    print(f"{len(rows)} candidate fields; each needs an independent review before any admission")


if __name__ == "__main__":
    main()
