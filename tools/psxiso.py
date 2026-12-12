"""Extract MDK Japan from its split BIN/CUE. Run from the repository root.

Plain Form 1 files use ISO byte lengths. Preserve full 2352-byte sectors
for XA streams (including subheaders, EDC and any ECC) and CD-DA.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import struct

CUE = Path("assets/ps1_japan/MDK (Japan).cue")
DEST = Path("extracted/ps1")
REPORT = Path("research/ps1")
RAW = 2352
BLOCK = 2048


def digest(b):
    return hashlib.sha256(b).hexdigest()


def tracks():
    # One binary per track. Only INDEX 01 through the end belongs to a DA entry.
    lba = 0
    table = {}
    chunks = re.split(r'^FILE ', CUE.read_text("ascii"), flags=re.M)
    for i, chunk in enumerate(chunks[1:], 1):
        m = re.fullmatch(r'"([^"\\/]+)" BINARY\s+TRACK (\d+) (MODE2/2352|AUDIO)\s+'
                         r'(?:INDEX 00 00:00:00\s+)?INDEX 01 (\d+):(\d+):(\d+)\s*', chunk)
        if not m or int(m[2]) != i or (m[3] == "AUDIO") != (i > 1):
            raise ValueError(f"unsupported cue track {i}")
        path = CUE.with_name(m[1])
        start = (int(m[4])*60 + int(m[5]))*75 + int(m[6])
        sectors, rem = divmod(path.stat().st_size, RAW)
        if rem or sectors <= start:
            raise ValueError(path)
        table[lba + start] = (i, path, start, sectors - start)
        lba += sectors
    return table, lba


def sector(data, lba):
    s = data[lba*RAW:(lba+1)*RAW]
    if (len(s) != RAW or s[:12] != b'\0'+b'\xff'*10+b'\0' or s[15] != 2
            or s[16:20] != s[20:24]):
        raise ValueError(f"bad Mode 2 sector {lba}")
    return s, s[24:24+(2324 if s[18] & 32 else BLOCK)]


def both(b, pos, n=4):
    a = b[pos:pos+n]
    if len(a) != n or a != b[pos+n:pos+2*n][::-1]:
        raise ValueError("ISO dual endian disagreement")
    return int.from_bytes(a, "little")


def directory(data, root, prefix="", seen=None):
    if seen is None:
        seen = set()
    start, size = both(root, 2), both(root, 10)
    if start in seen or root[1] or size % BLOCK:
        raise ValueError("unsupported directory")
    seen.add(start)
    for lba in range(start, start+size//BLOCK):
        _, block = sector(data, lba)
        if len(block) != BLOCK:
            raise ValueError("Form 2 directory")
        j = 0
        while j < BLOCK and block[j]:
            r = block[j:j+block[j]]
            j += block[j]
            if j > BLOCK or r[1] or r[25] & 128 or any(r[26:28]):
                raise ValueError("split or interleaved ISO extent")
            name = r[33:33+r[32]]
            if name in (b'\0', b'\1'):
                continue
            if not re.fullmatch(rb'[A-Za-z0-9_][A-Za-z0-9_.]*(?:;1)?', name):
                raise ValueError(name)
            path = prefix + name.decode().removesuffix(";1")
            if r[25] & 2:
                yield from directory(data, r, path+"/", seen)
                continue
            xa = r[33+len(name)+(len(name)%2 == 0):]
            if xa[6:8] != b'XA':
                raise ValueError(f"missing XA attributes for {path}")
            yield path, both(r, 2), both(r, 10), int.from_bytes(xa[4:6], "big"), xa[8]


def archive():
    """Index the paired HED/WAD and materialize just the two code overlays."""
    header = (DEST/"CD.HED").read_bytes()
    wad = (DEST/"CD.WAD").read_bytes()
    rows = []
    i = end = 0
    while i < len(header):
        nul = header.index(0, i)
        name = header[i:nul].decode("ascii")
        pos = (nul+4) & ~3
        start, size = struct.unpack_from("<II", header, pos)
        if start % BLOCK or start < end or start+size > len(wad):
            raise ValueError(f"invalid WAD entry {name} at {i}")
        end = start+size
        b = wad[start:end]
        row = dict(name=name, header_offset=i, offset=start, size=size, sha256=digest(b))
        if name in ("overlay.bin", "movies.bin"):
            row["overlay_id"], = struct.unpack_from("<I", b)
            (DEST/"wad").mkdir(exist_ok=True)
            (DEST/"wad"/name).write_bytes(b)
        rows.append(row)
        i = pos+8
    (REPORT/"wad.json").write_text(json.dumps(rows, indent=2)+"\n", encoding="utf-8")
    print(len(rows), "WAD entries", [r for r in rows if "overlay_id" in r])


def extract():
    table, total = tracks()
    data = table[0][1].read_bytes()
    _, pvd = sector(data, 16)
    if (pvd[:7] != b'\1CD001\1' or both(pvd, 128, 2) != BLOCK
            or both(pvd, 80) != total):
        raise ValueError("PVD/cue mismatch")
    print("track 01", digest(data), "volume blocks", total)
    entries = []
    end = 0
    names = set()
    for path, lba, size, attr, number in sorted(directory(data, pvd[156:]), key=lambda r: r[1]):
        count = (size + BLOCK-1)//BLOCK
        if lba < end or path.casefold() in names:
            raise ValueError(f"overlap or duplicate {path}")
        names.add(path.casefold())
        end = lba+count
        row = dict(path=path, lba=lba, iso_size=size, sectors=count,
                   xa_attributes=f"0x{attr:04x}", xa_file_number=number)
        if attr & 0x4000:
            track, src, index, available = table[lba]
            if track == 1 or available != count or size != count*BLOCK:
                raise ValueError(f"bad audio extent {path}")
            content = src.read_bytes()[index*RAW:]
            row.update(track=track, index01=index, encoding="CD-DA/2352")
        else:
            stream = bool(attr & 0x1000)
            forms = Counter()
            payload = hashlib.sha256()
            length = 0
            content = bytearray()
            for i in range(lba, end):
                s, user = sector(data, i)
                if s[16] != number or (not stream and len(user) != BLOCK):
                    raise ValueError(f"XA mismatch at {i}")
                forms[len(user)] += 1
                length += len(user)
                payload.update(user)
                content.extend(s if stream else user)
            if stream:
                row.update(payload_size=length, payload_sha256=payload.hexdigest())
            else:
                del content[size:]
            row.update(track=1, encoding="XA/2352" if stream else "Form1/2048",
                       form1=forms[2048], form2=forms[2324])
        if content.startswith(b"PS-X EXE"):
            pc, gp, base, n = struct.unpack_from("<4I", content, 16)
            row.update(exe=dict(pc=pc, gp=gp, base=base, length=n,
                                load_sha256=digest(content[2048:2048+n])))
        row["exe_magic_count"] = content.count(b"PS-X EXE")
        row.update(size=len(content), sha256=digest(content))
        target = DEST / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        entries.append(row)
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT/"files.json").write_text(json.dumps(entries, indent=2)+"\n", encoding="utf-8")
    print(len(entries), "files", Counter(r["encoding"] for r in entries))


if __name__ == "__main__":
    extract()
    archive()
