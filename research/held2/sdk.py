"""Narrow DX5 COFF data proof. Run from repo root. No oracle input to build()."""
import hashlib
from pathlib import Path
import struct
import sys
from collections import Counter
from dataclasses import dataclass

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import pe
import funcmap

LIB = Path("C:/tools/dx5sdk/LIB")
PINS = {
    "dinput.lib": "4164d8a8f4f866d0826f24a2a1a80819836c08e5a5b1fa07614c286f2285d211",
    "dxguid.lib": "1f41db9101614d4ac19a681d399c074e6166b566315ac62c4d913556582aef85",
}
# Proposed placement witnesses, not values read out of a consumer field.
GUIDS = {
    "_GUID_SysMouse": (133, 0x499c38), "_GUID_SysKeyboard": (134, 0x499c48),
    "_GUID_ZAxis": (124, 0x499c88), "_GUID_YAxis": (123, 0x499c98),
    "_GUID_XAxis": (122, 0x499ca8), "_GUID_Key": (130, 0x499cb8),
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
    pos = 8
    while pos < len(blob):
        header = blob[pos:pos+60]
        require(header[58:] == b"\x60\n", "member header")
        size = int(header[48:58])
        key = header[:16].decode("ascii").strip().rstrip("/")
        pos += 60
        if key.endswith(".obj"):
            require(key not in result and pos+size <= len(blob), "member bounds/name")
            result[key] = blob[pos:pos+size]
        pos += size + (size & 1)
    require(pos == len(blob), "archive end")
    return result


def section(obj, size, nr, public, offset):
    """Only these one-section i386 objects. Preserve private symbol identity."""
    arch, count, _, sym, ns, opt, flags = struct.unpack_from("<HHIIIHH", obj)
    require((arch, count, opt, flags) == (0x14c, 1, 0, 0), "COFF header")
    sec = struct.unpack_from("<8sIIIIIIHHI", obj, 20)
    tag, bits = (b".text", 0x60500020) if nr else (b".rdata", 0x40400040)
    require(sec == (tag.ljust(8, b"\0"), 0, 0, size, 60, 60+size if nr else 0,
                    0, nr, 0, bits), "section layout")
    strings = sym + ns*18
    require(sym == 60+size+nr*10 and strings+4 <= len(obj)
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
            and symbol(2) == (tag.decode(), 0, 1, 0, 3, 1)
            and struct.unpack_from("<IH", obj, sym+54) == (size, nr)
            and symbol(4) == (public, offset, 1, 0, 2, 0), "COFF public or section")
    symbols = {i: symbol(i) for i in range(5, ns)}
    rel = [struct.unpack_from("<IIH", obj, 60+size+10*i) for i in range(nr)]
    return obj[60:60+size], symbols, rel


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
    private = name.replace("_c_df", "_c_rgodf") + "$S22754"
    require(symbols.pop(5) == (private, 0, 1, 0, 3, 0), "array symbol")
    require(sorted(symbols.values()) == sorted((g, 0, 0, 0, 2, 0) for g in set(targets)),
            "GUID externals")
    guids = {}
    system = "_GUID_SysKeyboard" if name == KEYS else "_GUID_SysMouse"
    for g in sorted(set(targets) | {system}):
        index, va = GUIDS[g]
        raw, extra, sites = section(libs["dxguid.lib"][f"guid{index}.obj"], 16, 0, g, 0)
        require(not extra and not sites, "GUID member")
        guids[g] = (va, raw)
    expected = {i*16: g for i, g in enumerate(targets)}
    expected[n+20] = private
    result = bytearray(data)
    for off, index, kind in rel:
        label = private if index == 5 else symbols[index][0]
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
    image = pe.load()
    inventory = funcmap.inventory(image)
    failed = False
    for public in FORMATS:
        try:
            print(public, "verified", hex(verify(image, inventory, public)))
        except ValueError as exc:
            print(public, "REFUSED", exc)
            failed = True
    sys.exit(int(failed))
