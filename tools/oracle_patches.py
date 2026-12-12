"""Report patch-like sites in pinned images. No executable output or writes."""
import csv
import json
import re
import struct
import capstone
import pe
from common import CONFIG, ROOT, load_json

# Independent PC correspondences, research/tumap/functions.csv row 00479160.
CHECK = {"mdkd3d":0x479160, "mdk95":0x47cf40, "mdk3dfx":0x474500}
CONFIG_PATH = CONFIG/"oracle_patches.json"


def call_sites(img):
    code = img.section_bytes("AUTO")
    base = img.image_base+img.section("AUTO").rva
    for m in re.finditer(b"\xb8",code):
        i = m.start()
        if i+5>len(code):
            continue
        dest = base+i+5+struct.unpack_from("<i",code,i+1)[0]
        if base<=dest<base+len(code):
            yield base+i,dest


def reviewed(img, path=CONFIG_PATH):
    if not path.exists():
        return {}
    doc = load_json(path)
    if (doc["version"]!=1 or doc["oracle"]!=img.name or img.name!="mdkd3d"
            or not doc["reviewed_by"].strip()):
        raise ValueError("unreviewed or wrong oracle")
    # D14 is deliberately limited to the independently evidenced Q1 opcode.
    result = {}
    for entry in doc["patches"]:
        site = int(entry["site"],16)
        if (site!=0x402945 or site in result or entry["patched"]!="b8"
                or entry["original"]!="e8" or entry["evidence"]!="tumap:00479160"
                or img.read_va(site,1).hex()!=entry["patched"]):
            raise ValueError("unsupported or stale patch")
        for key,dest in CHECK.items():
            other = img if key==img.name else pe.load(key)
            hits = [p for p,t in call_sites(other) if t==dest and
                    other.read_va(p+5,4).hex()=="85c00f85"]
            if len(hits)!=1 or (key==img.name and hits!=[site]):
                raise ValueError("missing cross-build evidence")
        result[site] = bytes.fromhex(entry["original"])
    return result


def restored(row, patches):
    if (row["status"]!="DIFF" or row["missing"] or not row.get("fields_valid")
            or len(row["problems"])!=1 or not row["problems"][0].startswith("byte mismatch")):
        return []
    expected = bytearray(row["want"])
    sites = []
    for site,original in patches.items():
        off = site-row["diff_base"]
        if 0<=off<len(expected):
            if (off in row["fields"] or not any(p==site+1 and t==CHECK["mdkd3d"]
                    for p,_,t in row["resolved"])):
                return []
            expected[off:off+1] = original
            sites.append(site)
    return sites if expected==row["got"] else []


def scan(img):
    sites = img.reloc_sites()
    start = img.image_base+img.section("DGROUP").rva
    literals = {start+m.start():m[0].decode("ascii") for m in
                re.finditer(rb"(?i)CD_(?:NONE|M1|M2|OK|QUIT)|cdcheck|check_cd|cddata",
                            img.section_bytes("DGROUP"))}
    refs = {p:literals[img.u32_va(p)] for p in sites if img.u32_va(p) in literals}
    column = "va" if img.name=="mdkd3d" else img.name
    with (ROOT/"research/tumap/functions.csv").open(newline="",encoding="utf-8-sig") as src:
        starts = {int(r[column],16):r["tu_name"] for r in csv.DictReader(src) if r[column]}
    checks = {v for v,tu in starts.items() if tu=="cdcheck"}
    calls = [(p,t) for p,t in call_sites(img) if p+1 not in sites and
             (img.read_va(t,3).hex()=="5589e5" or t in starts)]
    code = img.section_bytes("AUTO")
    base = img.image_base+img.section("AUTO").rva
    code_refs = {p:img.u32_va(p) for p in sites if img.u32_va(p) in checks}
    for m in re.finditer(rb"[\xe8\xe9]",code):
        i = m.start()
        if i+5<=len(code):
            dest = base+i+5+struct.unpack_from("<i",code,i+1)[0]
            if dest in checks:
                code_refs[base+i] = dest
    md = capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    md.skipdata = True
    branches = set()
    # Report short/unconditional jumps after tests, padded near jumps and
    # multi-NOP runs around checks. Include raw runs even if decode desyncs.
    centers = set(refs) | checks | set(code_refs) | {p for p,t in calls if t==CHECK[img.name]}
    for p in centers:
        a,b = max(0,p-base-96),min(len(code),p-base+192)
        if a>=b:
            continue
        for m in re.finditer(rb"\x90{2,}|\x90\xe9|\xe9....\x90",code[a:b],re.S):
            branches.add(base+a+m.start())
        prev = ""
        for addr,size,op,args in md.disasm_lite(code[a:b],base+a):
            if op=="jmp" and (prev in ("cmp","test","call","nop") or size==2):
                branches.add(addr)
            prev = op
    return dict(mov_to_entry=[dict(site=f"{p:08x}",target=f"{t:08x}",check=t==CHECK[img.name])
                               for p,t in calls],
                string_xrefs={f"{p:08x}":s for p,s in sorted(refs.items())},
                cdcheck_xrefs={f"{p:08x}":f"{t:08x}" for p,t in sorted(code_refs.items())},
                branch_review=[f"{v:08x}" for v in sorted(branches)])


if __name__=="__main__":
    print(json.dumps({key:scan(pe.load(key)) for key in CHECK},indent=2))

