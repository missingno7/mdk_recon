"""Reviewed initialized C tables. Syntax admission is provisional until ledger replay."""
import re
from typing import NamedTuple

import capstone
import pe
from common import sha256_bytes


class Table(NamedTuple):
    owner: str
    ctype: str
    count: int
    va: int
    reader: str
    entry: int
    site: int

    @property
    def width(self):
        return {"int": 4, "byte": 1, "char": 1, "unsigned char": 1}[self.ctype]


# Independent bounds and reader operands in research/tables/REPORT.md.
# Character buffers have an address-taking witness instead of an indexed load.
BUFFERS = {
    "game_version": Table("src/main/main.c", "char", 8, 0x490020,
                          "src/main/optperf.c", 0x42b0d8, 0x42b146),
    "bsp_message": Table("src/main/traverse.c", "char", 32, 0x490e2c,
                         "src/main/traverse.c", 0x41d4d8, 0x41db20),
    "save_name": Table("src/main/optsave.c", "char", 9, 0x491394,
                       "src/main/optsave.c", 0x42b520, 0x42b5c4),
    "window_class": Table("src/share/window.c", "char", 4, 0x4922bc,
                          "src/share/window.c", 0x46ffec, 0x47001b),
    "window_title": Table("src/share/window.c", "char", 4, 0x4922c0,
                          "src/share/window.c", 0x46ffec, 0x470016),
}
KEYS = {lang+"_keys": Table("src/main/optkey.c", "char", 128, base,
                            "src/main/optkey.c", 0x427a98, site)
        for lang,base,site in [("english",0x4911d0,0x427b2a), ("french",0x491250,0x427b41),
                               ("german",0x4912d0,0x427bb1)]}
TABLES = {
    **BUFFERS, **KEYS,
    "named_parts": Table("src/main/fall_3d.c", "byte", 23, 0x490ca4,
                         "src/main/fall_3d.c", 0x410018, 0x41032d),
    "extended_scan_codes": Table("src/share/winkeys.c", "unsigned char", 128, 0x4921fc,
                                 "src/share/winkeys.c", 0x46e310, 0x46e31e),
    "level_order": Table("src/main/main.c", "int", 8, 0x490030,
                         "src/main/mdkinit.c", 0x424224, 0x424244),
    "haze_blend": Table("src/main/fall_3d.c", "byte", 24, 0x490d1c,
                        "src/main/fall_3d.c", 0x410874, 0x410990),
    "mortar_frames": Table("src/main/tr_alien.c", "int", 15, 0x491e4c,
                           "src/main/tr_alien.c", 0x43e690, 0x43e6d0),
}


def screen(clean, tu, found):
    """Remove only one complete, file-scope, literal definition per review.
    Run on both token-cleaned source and compiler expansion. Leave all other
    arrays to the normal bans, including other arrays in the same TU.
    """
    for name,t in TABLES.items():
        if tu != t.owner:
            continue
        decl = rf"\b{name}\s*\[[^;{{}}]*\]\s*=(?!=)"
        if name in BUFFERS:
            decl = rf"\bchar\s+{name}\s*\[[^;{{}}]*\]\s*=(?!=)"
        if not re.search(decl,clean):
            continue
        # gate.TOKENS already hid quoted contents. Require one literal per
        # element here. definition() checks all bytes including terminators.
        body = r"\{\s*([\d,\s]+)\}"
        if name in KEYS:
            atom = r"(?:''|[0-9]{1,3}|0x[0-9a-f]{2})"
            body = rf"\{{\s*{atom}(?:\s*,\s*{atom}){{127}}\s*\}}"
        if name in BUFFERS:
            body = '""'
        match = re.search(rf"^[ \t]*{t.ctype}\s+{name}\s*\[\s*{t.count}\s*\]\s*=\s*{body}\s*;",
                          clean,re.M|re.ASCII)
        if not match or len(re.findall(decl,clean)) != 1:
            raise ValueError(f"{name}: unreviewed table declaration")
        before = clean[:match.start()]
        if before.count("{") != before.count("}"):
            raise ValueError(f"{name}: expected file-scope definition")
        if name not in KEYS and name not in BUFFERS:
            items = [v.strip() for v in match[1].split(",")]
            if (len(items) != t.count or
                    any(not re.fullmatch(r"0|[1-9][0-9]{0,8}",v) for v in items)):
                raise ValueError(f"{name}: expected {t.count} decimal elements")
            data = pe.load("mdkd3d").read_va(t.va,t.width*t.count)
            if any(int(v) != int.from_bytes(data[i:i+t.width],"little")
                   for v,i in zip(items,range(0,len(data),t.width))):
                raise ValueError(f"{name}: initializer differs from image")
        found.add(name)
        clean = before + ";" + clean[match.end():]
    return clean


def definition(img, mod, tu, name):
    """Bind the spelling to one emitted, entirely literal, non-code PUBLIC."""
    t = TABLES[name]
    pubs = [(i,o,l) for n,i,o,l in mod.publics if n == "_"+name]
    if tu != t.owner or mod.dialect != "intel" or len(pubs) != 1:
        raise ValueError(f"{name}: wrong table owner or missing PUBLIC")
    si,off,local = pubs[0]
    seg = mod.segments[si]
    size = t.count*t.width
    end = off+size
    sec = img.section_at_rva(t.va-img.image_base)
    if (img.name != "mdkd3d" or sec.name != "DGROUP" or sec.chars & 0x20000000
            or local or (seg.name,seg.cls,seg.combine) != ("_DATA","DATA",2)
            or not seg.use32 or [g for g,parts in mod.groups[1:] if seg.name in parts] != ["DGROUP"]
            or off < 0 or end > seg.size or off % t.width
            or any(i==si and off<=o<end and n!="_"+name for n,i,o,_ in mod.publics)
            or not all(seg.covered[off:end])
            or any(f.seg==si and f.off<end and off<f.off+f.size() for f in mod.fixups)
            or any(k and t.va-3<=v<t.va+size for v,k in img.relocs())
            or seg.data[off:end] != img.read_va(t.va,size)):
        raise ValueError(f"{name}: expected fully initialized literal DGROUP data")
    return off,seg.size


def read_operand(img, t, entry, site, target):
    """Decode from the function entry. Never accept address-taking or a jump."""
    cs = capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    cs.detail = True
    for ins in cs.disasm(img.read_va(entry,site+4-entry),entry):
        if ins.address+ins.disp_offset == site and ins.disp_size == 4:
            return (ins.mnemonic in ("mov","cmp") and len(ins.operands)==2
                    and ins.operands[1].type==capstone.CS_OP_MEM
                    and ins.operands[1].access==capstone.CS_AC_READ
                    and ins.operands[1].size==t.width and ins.disp==target
                    and (not ins.operands[1].mem.index or ins.operands[1].mem.scale==t.width))
    return False


def check_uses(img, name, objects, rows):
    """Every named reference must be accounted for, even from an unclaimed body."""
    t = TABLES[name]
    symbol = "_"+name
    fields = []
    for tu,(mod,_) in objects.items():
        for f in mod.fixups:
            if mod.target_name(f)==symbol:
                if f.self_rel or mod.segments[f.seg].cls!="CODE":
                    raise ValueError(f"{name}: non-reader reference")
                fields.append((tu,f.seg,f.off))
    reads = []
    for va,(tu,row) in rows.items():
        for site,label,target in row["resolved"]:
            if label!=symbol:
                continue
            if (row["status"]!="STRICT" or not 0<=target-t.va<t.count*t.width
                    or (target-t.va)%t.width or img.relocs().count((site,3))!=1
                    or not read_operand(img,t,va,site,target)):
                raise ValueError(f"{name}: expected STRICT reader of declared width")
            si, = [i for n,i,_,_ in objects[tu][0].publics if n==row["name"]]
            reads.append((tu,si,row["offset"]+site-va))
    if not reads or sorted(fields)!=sorted(reads):
        raise ValueError(f"{name}: reference without STRICT reader")


def prove(img, state, objects, rows):
    """After D15 replay and protection. Only accepted STRICT rows may witness."""
    for tu,entry in state["tus"].items():
        mod = objects[tu][0]
        for name in getattr(mod,"reviewed_tables",()):
            t = TABLES[name]
            off,size = definition(img,mod,tu,name)
            data = entry.get("data",{}).get("_DATA",{})
            base = t.va-off
            if (data.get("va") != f"{base:08x}" or data.get("section") != "DGROUP"
                    or data.get("size") != size
                    or data.get("sha256") != sha256_bytes(img.read_va(base,size))):
                raise ValueError(f"{name}: missing whole _DATA proof")
            reader,row = rows.get(t.entry,(None,{}))
            if (reader != t.reader or row.get("status") != "STRICT"
                    or (t.site,"_"+name,t.va) not in row["resolved"]
                    or (tu==reader and f"{t.site:08x}" not in data["sites"])
                    or (tu!=reader and not any(d["name"]=="_"+name and d["source"]=="confirmed"
                                               for d in row["dependencies"]))):
                raise ValueError(f"{name}: missing STRICT reader of declared width")
            if name in BUFFERS:
                # The exact instruction pushes this array address as an
                # argument. No other instruction or table gets this rule.
                if (img.read_va(t.site-1,1) != b"\x68" or img.u32_va(t.site)!=t.va
                        or img.relocs().count((t.site,3))!=1):
                    raise ValueError(f"{name}: expected HIGHLOW push of buffer")
            else:
                check_uses(img,name,objects,rows)
