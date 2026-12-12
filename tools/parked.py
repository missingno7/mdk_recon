"""Classify non-STRICT rows of try --json receipts. Diagnostics never enter proof."""
import argparse
import json
from pathlib import Path
import re
import capstone
from common import load_json

REG = re.compile(r"\b(?:e?[abcd]x|[abcd][hl]|e?[sd]i|e?bp)\b")
SLOT = re.compile(r"\b(e[bs]p) [+-] (?:0x[\da-f]+|\d+)")


def masked(row):
    want,got = row["want"],bytearray(row["got"])
    for i in row.get("unknown",row.get("fields",[]) if row.get("raw") else []):
        if i<len(want) and i<len(got):
            got[i] = want[i]
    return bytes(got)


def diagnose(row):
    if row.get("va") is None or "want" not in row:
        return "UNPLACED",[]
    if row.get("held") and not row.get("held-boundary"):
        return "HELD",[]
    want,got = row["want"],masked(row)
    if len(want)!=len(got):
        return "SHAPE",[]
    fields = set(row.get("fields",[]))
    if all(i in fields or x==y for i,(x,y) in enumerate(zip(want,got))):
        return "RELOC",[]
    md = capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    md.detail = True
    md.skipdata = True
    def decode(buf):
        return list(md.disasm(buf,0))
    left,right = decode(want),decode(got)
    if len(left)!=len(right) or sum(i.size for i in left)!=len(want):
        return "SAME-SIZE",[]
    changes = []
    homes = slots = True
    for a,b in zip(left,right):
        if a.bytes==b.bytes:
            continue
        if not a.id or not b.id or a.mnemonic!=b.mnemonic:
            return "SAME-SIZE",[]
        def shape(i):
            return REG.sub("R",SLOT.sub("S",i.op_str))
        homes &= shape(a)==shape(b)
        start,end = a.disp_offset,a.disp_offset+a.disp_size
        if (a.size==b.size and a.disp_size and a.disp_size==b.disp_size and start==b.disp_offset
                and a.bytes[:start]==b.bytes[:start] and a.bytes[end:]==b.bytes[end:]
                and re.search(r"\[e[bs]p\b",a.op_str)):
            changes.append(dict(offset=a.address,expected=a.disp,actual=b.disp))
        else:
            slots = False
    if slots and changes:
        return "STACK-SLOTS",changes
    return ("HOMES" if homes else "SAME-SIZE"),[]


def classify(row):
    if row["status"]=="STRICT":
        return None
    if row.get("held"):
        return "HELD"
    if row["status"]=="RELOC_NORMALIZED":
        return "RELOC"
    if row.get("residue"):
        return row["residue"]
    if not row.get("va") or "want" not in row:
        return "UNPLACED"
    return "SHAPE" if any(p.startswith("extent ") for p in row["problems"]) else "SAME-SIZE"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipts",type=Path,nargs="+")
    parser.add_argument("--json",action="store_true")
    args = parser.parse_args()
    out = []
    for path in args.receipts:
        receipt = load_json(path)
        for r in receipt["rows"]:
            if classify(r):
                out.append(dict(file=str(path),tu=receipt.get("tu"),name=r["name"],va=r["va"],
                                residue=classify(r),issues=r["problems"],test_only=receipt.get("test_only",False)))
    if args.json:
        print(json.dumps(out,indent=2))
    else:
        for r in out:
            print(r["file"],"%08x"%(r["va"] or 0),r["name"],r["residue"],*r["issues"])


if __name__=="__main__":
    main()
