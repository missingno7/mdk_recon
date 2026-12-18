"""Narrow DX3 COFF data proof. Run from repo root. No oracle input to build()."""
import hashlib
import struct
import sys
from collections import Counter
from dataclasses import dataclass

if __name__ == "__main__":
    from pathlib import Path
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here if here.name == "tools" else here.parents[1] / "tools"))
from common import ROOT

LIB = ROOT / "extracted/dx3sdk/sdk30"
PINS = {
    "dinput.lib": "d22f74ae0e7a5f972c0314df0796800762f7096e25f1bba2f10b30fbb1851ce2",
    "dxguid.lib": "d88e2b841e82c55b76f79c16189606cb3fbaaca06aa659d7a4cb590b57c90773",
}
# Proposed placement witnesses, not values read out of a consumer field.
GUIDS = {
    "_GUID_SysMouse": (76, 0x499c38), "_GUID_SysKeyboard": (77, 0x499c48),
    "_GUID_ZAxis": (69, 0x499c88), "_GUID_YAxis": (68, 0x499c98),
    "_GUID_XAxis": (67, 0x499ca8), "_GUID_Key": (74, 0x499cb8),
}
MOUSE, KEYS = "_c_dfDIMouse", "_c_dfDIKeyboard"
FORMATS = {
    MOUSE: ("dilib1.obj", 0x484ad0, 7, 0x46eb28, 0x492280),
    KEYS: ("dilib2.obj", 0x484b60, 256, 0x46eb62, 0x492284),
}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def archive(name, blob):
    require(hashlib.sha256(blob).hexdigest() == PINS[name], "archive pin " + name)
    require(blob[:8] == b"!<arch>\n", "archive magic")
    result = {}
    names = b""
    pos = 8
    while pos < len(blob):
        header = blob[pos:pos+60]
        require(header[58:] == b"\x60\n", "member header")
        size = int(header[48:58])
        key = header[:16].rstrip()
        pos += 60
        require(0 < size <= len(blob)-pos, "member bounds")
        if key == b"//":
            require(not names, "duplicate name table")
            names = blob[pos:pos+size]
        elif key != b"/":
            if key.startswith(b"/"):
                start = int(key[1:])
                stop = names.find(b"\0", start)
                require(0 <= start < stop and (not start or names[start-1] == 0), "long name")
                key = names[start:stop]
            key = key.rstrip(b"/").decode("ascii")
            if key.endswith(".obj"):
                require(key not in result, "duplicate member")
                result[key] = blob[pos:pos+size]
        pos += size + (size & 1)
    require(pos == len(blob), "archive end")
    return result


def section(obj, size, nr, public, offset):
    """DX3 i386 objects. Only section 2 contributes data."""
    arch, count, _, sym, ns, opt, flags = struct.unpack_from("<HHIIIHH", obj)
    require((arch, count, opt, flags) == (0x14c, 2 if nr else 3, 0, 0), "COFF header")
    def sec(i):
        return struct.unpack_from("<8sIIIIIIHHI", obj, 20+40*i)
    if nr:
        require(sec(0) == (b".drectve", 0, 0, 38, 100, 0, 0, 0, 0, 0x100a00)
                and obj[100:138] == b"-defaultlib:LIBC -defaultlib:OLDNAMES ", "directives")
        tag, bits, raw, tail = b".text", 0x60500020, 138, 0
    else:
        debug = 134 + len(public)
        tag, bits, raw, tail = b".rdata", 0x40400040, 140+debug+20, 92
        require(sec(0) == (b".debug$S", 0, 0, debug, 140, 140+debug, 0, 2, 0, 0x42100048)
                and sec(2) == (b".debug$T", 0, 0, tail, raw+size, 0, 0, 0, 0, 0x42100048),
                "debug sections")
    require(sec(1) == (tag.ljust(8, b"\0"), 0, 0, size, raw, raw+size if nr else 0,
                       0, nr, 0, bits), "section layout")
    strings = sym + ns*18
    require(sym == raw+size+nr*10+tail and strings+4 <= len(obj)
            and strings+struct.unpack_from("<I", obj, strings)[0] == len(obj), "tables")
    def symbol(i):
        raw, value, si, typ, storage, aux = struct.unpack_from("<8sIhHBB", obj, sym+18*i)
        if raw[:4] == bytes(4):
            start = strings+struct.unpack_from("<I", raw, 4)[0]
            stop = obj.find(b"\0", start)
            require(strings+4 <= start < stop, "symbol name")
            raw = obj[start:stop]
        return raw.rstrip(b"\0").decode("ascii"), value, si, typ, storage, aux
    require(symbol(0) == (".file", 0, -2, 0, 103, 1)
            and symbol(2) == (sec(0)[0].decode(), 0, 1, 0, 3, 1)
            and struct.unpack_from("<IH", obj, sym+54) == (sec(0)[3], sec(0)[7])
            and symbol(4) == (tag.decode(), 0, 2, 0, 3, 1)
            and struct.unpack_from("<IH", obj, sym+90) == (size, nr)
            and symbol(6) == (public, offset, 2, 0, 2, 0), "COFF public or section")
    if not nr:
        require(ns == 9 and symbol(7) == (".debug$T", 0, 3, 0, 3, 1)
                and struct.unpack_from("<IH", obj, sym+144) == (tail, 0), "debug symbols")
    symbols = {i: symbol(i) for i in range(7, ns)} if nr else {}
    rel = [struct.unpack_from("<IIH", obj, raw+size+10*i) for i in range(nr)]
    return obj[raw:raw+size], symbols, rel


@dataclass(frozen=True)
class Placed:
    base: int
    header: int
    payload: bytes
    sites: tuple
    guids: dict


def build(name):
    libs = {n: archive(n, (LIB/n).read_bytes()) for n in PINS}
    member, base, rows, _, _ = FORMATS[name]
    n = rows*16
    targets = ["_GUID_Key"]*256 if name == KEYS else ["_GUID_XAxis", "_GUID_YAxis", "_GUID_ZAxis"]
    data, symbols, rel = section(libs["dinput.lib"][member], n+24, len(targets)+1, name, n)
    private = name.replace("_c_df", "_c_rgodf") + "$S18691"
    require(symbols.pop(7) == (private, 0, 2, 0, 3, 0), "array symbol")
    require(sorted(symbols.values()) == sorted((g, 0, 0, 0, 2, 0) for g in set(targets)),
            "GUID externals")
    guids = {}
    system = "_GUID_SysKeyboard" if name == KEYS else "_GUID_SysMouse"
    for g in sorted(set(targets) | {system}):
        index, va = GUIDS[g]
        raw, extra, sites = section(libs["dxguid.lib"][f"dxguid_guid{index}.obj"], 16, 0, g, 0)
        require(not extra and not sites, "GUID member")
        guids[g] = (va, raw)
    expected = {i*16: g for i, g in enumerate(targets)}
    expected[n+20] = private
    result = bytearray(data)
    for off, index, kind in rel:
        require(index == 7 or index in symbols, "DIR32 symbol")
        label = private if index == 7 else symbols[index][0]
        require(kind == 6 and expected.pop(off, None) == label, "DIR32 offset/type/target")
        addend, = struct.unpack_from("<I", data, off)
        require(addend == 0, "unexpected DIR32 addend")
        target = base if label == private else guids[label][0]
        struct.pack_into("<I", result, off, target+addend)
    require(not expected, "missing DIR32")
    return Placed(base, base+n, bytes(result), tuple(base+r[0] for r in rel), guids)


def check_span(img, section_name, va, payload, sites):
    section = img.section(section_name)
    start = img.image_base + section.rva
    end = va + len(payload)
    require(start <= va < end <= start+section.filesize, "placement")
    seen = Counter((p, t) for p, t in img.relocs() if t and va-3 <= p < end)
    require(seen == Counter((p, 3) for p in sites), "HIGHLOW multiset")
    actual = img.read_va(va, len(payload))
    diff = [i for i, (a, b) in enumerate(zip(payload, actual)) if a != b]
    require(not diff and actual == payload, f"{va:08x} byte differences {diff}")
    blob = img.section_bytes(section_name)
    require(blob.find(payload) == blob.rfind(payload) == va-start, "nonunique placement")


def verify(img, funcs, name):
    placed = build(name)
    _, lo, rows, site, device = FORMATS[name]
    hi = lo + rows*16 + 24
    require(img.name == "mdkd3d" and all(hi <= a or int(f["end"], 16) <= lo
            for a, f in funcs.items()), "oracle or competing owner")
    for va, raw in placed.guids.values():
        check_span(img, "DGROUP", va, raw, ())
    # The only incoming references are the array self-pointer and SetDataFormat.
    incoming = Counter((p, img.u32_va(p)) for p, t in img.relocs()
                       if t == 3 and lo <= img.u32_va(p) < hi)
    require(incoming == Counter([(site, placed.header), (placed.header+20, lo)]),
            "incoming references")
    call = struct.pack("<BIBI", 0x68, placed.header, 0xa1, device) + bytes.fromhex("508b10ff522c")
    require(img.read_va(site-1, len(call)) == call and
            Counter((p, t) for p, t in img.relocs() if t and site-4 <= p < site-1+len(call))
            == Counter([(site, 3), (site+5, 3)]), "SetDataFormat")
    system, sys_site = (("_GUID_SysKeyboard", 0x46eaa0) if name == KEYS else
                        ("_GUID_SysMouse", 0x46ea46))
    require(img.u32_va(sys_site) == placed.guids[system][0] and
            [(p, t) for p, t in img.relocs() if t and abs(p-sys_site) < 4] == [(sys_site, 3)],
            "system GUID reference")
    check_span(img, "AUTO", lo, placed.payload, placed.sites)
    return placed.header


if __name__ == "__main__":
    import pe
    from common import CONFIG, load_json
    image = pe.load()
    inventory = {int(f["va"], 16): f for f in load_json(CONFIG/"functions.json")["functions"]}
    failed = False
    for public in FORMATS:
        try:
            print(public, "verified", hex(verify(image, inventory, public)))
        except ValueError as exc:
            print(public, "REFUSED", exc)
            failed = True
    sys.exit(int(failed))
