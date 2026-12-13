"""MSVC 4.2 i386 /Gy COFF subset, adapted to the gate's flat fixup model.

Section numbers stay one-based. Each literal COMDAT is a separate contribution.
No implicit linker padding, symbol search, common allocation or weak fallback.
"""
import struct

import omf

I386 = b"\x4c\x01"
CLASSES = {".text": ("CODE", 0x60000020), ".data": ("DATA", 0xc0000040),
           ".rdata": ("DATA", 0x40000040), ".bss": ("BSS", 0xc0000080)}


def require(ok, message):
    if not ok:
        raise ValueError("COFF: " + message)


def parse(data):
    require(len(data) >= 20, "short header")
    machine, count, _, sym, num, opt, flags = struct.unpack_from("<HHIIIHH", data)
    start, strings = 20 + 40*count, sym + 18*num
    require(machine == 0x14c and count and not opt and not flags and
            start <= sym and strings + 4 <= len(data), "invalid i386 object")
    require(strings + struct.unpack_from("<I",data,strings)[0] == len(data), "string table")
    mod = omf.Module()
    mod.dialect = "coff"
    mod.groups.append(("FLAT", []))
    sections = {}
    ranges = []
    bss_size = 0
    for si in range(1, count+1):
        raw, phys, va, size, ptr, rel, line, nr, nl, bits = struct.unpack_from(
            "<8sIIIIIIHHI", data, 20 + (si-1)*40)
        name = raw.rstrip(b"\0").decode("ascii")
        require(not (phys or va or line or nl or bits & 0x1000000), "unsupported section layout")
        if name == ".bss":
            bss_size += size
            require(not (ptr or nr) and bss_size <= 1 << 24, "invalid bss")
        elif size:
            ranges.append((ptr, ptr+size))
        if nr:
            ranges.append((rel, rel+10*nr))
        sections[si] = name, size, rel, nr, bits
        if name in (".debug$F", ".drectve"):
            # Discarded FPO records (DIR32NB) and linker directives only.
            require((name == ".debug$F" and bits == 0x42101048 and size == 16 and nr == 1) or
                    (name == ".drectve" and bits == 0x100a00 and not nr and
                     data[ptr:ptr+size].strip() == b"-defaultlib:LIBC -defaultlib:OLDNAMES"),
                    "metadata layout")
            mod.segments.append(None)
            continue
        require(name in CLASSES, "unexpected section " + name)
        cls, kind = CLASSES[name]
        align = (bits >> 20) & 15
        require(bits & ~0x00f01000 == kind and 1 <= align <= 14, "class or alignment")
        # A section number distinguishes repeated .data string COMDATs.
        key = name if name == ".text" or not bits & 0x1000 else f"{name}#{si}"
        seg = omf.Segment(key, cls, 1 << (align-1), 0, size, True)
        seg.coff_name = name
        mod.segments.append(seg)
    end = start
    for a,b in sorted(ranges):
        require(end <= a < b <= sym, "overlapping or unbacked payload")
        end = b
    for si,seg in enumerate(mod.segments):
        if not seg:
            continue
        ptr = struct.unpack_from("<I", data, 20+(si-1)*40+20)[0]
        if seg.cls == "BSS":
            seg.data = bytearray(seg.size)
            seg.covered = bytearray(seg.size)
        else:
            seg.data = bytearray(data[ptr:ptr+seg.size])
            seg.covered = bytearray(b"\1"*seg.size)

    targets, definitions, functions = {}, set(), set()
    j = 0
    while j < num:
        pos = sym+18*j
        raw, value, si, typ, storage, aux = struct.unpack_from("<8sIhHBB", data, pos)
        require(j+aux < num, "truncated auxiliary symbol")
        extra = data[pos+18:pos+18*(1+aux)]
        if raw[:4] == bytes(4):
            off = strings + struct.unpack_from("<I",raw,4)[0]
            stop = data.find(b"\0",off)
            require(strings+4 <= off < stop, "invalid long name")
            raw = data[off:stop]
        name = raw.rstrip(b"\0").decode("ascii")
        if si == -2 and storage == 103 and name == ".file":
            mod.name = extra.rstrip(b"\0").decode("latin-1")
        elif si == 0:
            require(storage == 2 and not (aux or value), "unsupported common or weak external")
            targets[j] = (6,len(mod.externs)), 0
            mod.externs.append(name)
        else:
            require(si in sections, "unknown symbol section")
            section, size, _, nr, bits = sections[si]
            if aux:
                require(storage == 3 and name == section and not value and aux == 1 and
                        si not in definitions and struct.unpack_from("<IH",extra) == (size,nr),
                        "inconsistent section definition")
                selection = extra[14]
                require(bool(bits & 0x1000) == bool(selection) and
                        (section == ".debug$F" or selection in (0,1,2)), "COMDAT selection")
                definitions.add(si)
            else:
                require(storage in (2,3,6) and value < size and mod.segments[si], "invalid symbol")
                if section == ".text" and storage != 6:
                    require(typ == 0x20 and value == 0 and si not in functions and
                            bits & 0x1000, "expected one function per code COMDAT")
                    functions.add(si)
                if storage != 6:
                    mod.publics.append((name,si,value,storage == 3))
            # Section-relative symbol values are part of the displacement,
            # independent of the signed addend still present in the field.
            targets[j] = (0,si), value
        j += 1+aux
    require(mod.name and definitions == sections.keys(), "missing section definition or file")
    for si,(name,size,rel,nr,bits) in sections.items():
        require(name != ".text" or si in functions, "unowned code")
        occupied = set()
        for k in range(nr):
            offset, index, kind = struct.unpack_from("<IIH",data,rel+10*k)
            require(index in targets, "unknown relocation symbol")
            target, disp = targets[index]
            if name == ".debug$F":
                require(kind == 7 and offset == 0 and target[0] == 0 and target[1] in functions,
                        "unexpected debug relocation")
                continue
            field = set(range(offset,offset+4))
            require(kind in (6,0x14) and offset+4 <= size and not occupied & field and
                    (target[0] or mod.segments[target[1]]), "unsupported, split or overlapping relocation")
            occupied.update(field)
            mod.fixups.append(omf.Fixup(si,offset,9,kind == 0x14,(1,1),target,disp,"coff"))
    return mod
