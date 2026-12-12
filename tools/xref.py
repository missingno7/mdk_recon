"""Instruction and relocation evidence for one MDKD3D function."""
import argparse
from bisect import bisect_left
from collections import defaultdict
import json
import re

import capstone
import funcmap
from funcmap import hx
import pe
from common import load_json, scratch, dump_json

PATH = re.compile(r"\.\.[\\/]mdksrc[\\/][^:\r\n]+\.c", re.I)


def literal(img, va):
    """Printable, NUL-terminated DGROUP string candidate, never virtual zeros."""
    sec = img.section("DGROUP")
    offset = va-img.image_base-sec.rva
    if not 0 <= offset < sec.filesize:
        return None
    pos = sec.rawoff+offset
    end = img.data.find(b"\0",pos,sec.rawoff+sec.filesize)
    if end <= pos or not re.fullmatch(rb"[\t\r\n -~]+",img.data[pos:end]):
        return None
    return img.data[pos:end].decode("ascii")


class Index:
    def __init__(self, proposed=False):
        self.img = pe.load()
        path = funcmap.PROPOSED if proposed else funcmap.SNAPSHOT
        self.inventory = "proposed" if proposed else "installed"
        self.data = load_json(path)
        funcmap.validate(self.img,self.data)
        self.funcs = {int(f["va"],16):f for f in self.data["functions"]}
        self.spans = defaultdict(list)
        for span in self.data["spans"]:
            if "owner" in span and span["kind"] not in ("data-in-code","padding"):
                self.spans[int(span["owner"],16)].append((int(span["va"],16),int(span["end"],16)))
        self.starts = sorted(self.funcs)
        self.sites = sorted(self.img.reloc_sites())
        self.imports = {v:dll+"!"+name for dll,name,v in self.img.imports()}
        self.site_set = set(self.sites)
        self.md = capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
        self.md.skipdata = True

    def owner(self, site):
        i = bisect_left(self.starts,site+1)
        if i and site < int(self.funcs[self.starts[i-1]]["end"],16):
            return hx(self.starts[i-1])
        return None

    def references(self, va):
        for a,b in self.spans[va]:
            for site in self.sites[bisect_left(self.sites,a):bisect_left(self.sites,b-3)]:
                dest = self.img.u32_va(site)
                sec = self.img.section_at_rva(dest-self.img.image_base)
                yield dict(site=hx(site), target=hx(dest), section=sec.name if sec else None)

    def paths(self, va):
        for ref in self.references(va):
            text = literal(self.img,int(ref["target"],16))
            if text and PATH.fullmatch(text):
                yield dict(**ref,text=text)

    def describe(self, va):
        f = self.funcs[va]
        calls, indirect, data, strings, paths, code = [], [], [], [], [], []
        callers = [dict(site=s, function=self.owner(int(s,16))) for s in f["callers"]]
        for a,b in self.spans[va]:
            for pc,n,m,op in self.md.disasm_lite(self.img.read_va(a,b-a),a):
                if m != "call":
                    continue
                if op.startswith("0x"):
                    target = int(op,16)
                    dest = self.funcs.get(target,{})
                    calls.append(dict(site=hx(pc), target=hx(target), names=dest.get("names",[])))
                else:
                    slot = self.img.u32_va(pc+n-4) if n>=6 and pc+n-4 in self.site_set else None
                    if slot in self.imports:
                        calls.append(dict(site=hx(pc),iat=hx(slot),names=[self.imports[slot]]))
                    else:
                        indirect.append(dict(site=hx(pc),operand=op))
        for ref in self.references(va):
            if ref["section"] == "AUTO":
                code.append(ref)
                continue
            data.append(ref)
            text = literal(self.img,int(ref["target"],16))
            if text:
                strings.append(dict(**ref,text=text))
                if PATH.fullmatch(text):
                    paths.append(strings[-1])
        return dict(inventory=self.inventory, va=hx(va), end=f["end"], kind=f["kind"],
                    callers=callers, callees=calls, indirect_calls=indirect, data=data,
                    strings=strings, paths=paths, code_references=code, pointer_sites=f["ptr_refs"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("va",type=lambda s:int(s,16))
    parser.add_argument("--proposed",action="store_true")
    parser.add_argument("--scratch")
    args = parser.parse_args()
    idx = Index(args.proposed)
    if args.va not in idx.funcs:
        parser.error("expected a function entry VA")
    result = idx.describe(args.va)
    dump_json(scratch(args.scratch)/f"xref_{args.va:08x}.json", result)
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()
