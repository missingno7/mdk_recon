"""Read only the APM / plain HFS+ layout present on MDK.toast. Fail on overflow extents."""
import csv
import hashlib
from pathlib import Path
import re
import struct

OUT = Path('research/mac')
CD = Path('extracted/mac/cd')
TOAST = Path('extracted/mac/toast/MDK.toast')


def unpack(fmt, buf, pos):
    return struct.unpack_from('>' + fmt, buf, pos)


def take(buf, start, length):
    if start < 0 or length < 0 or start + length > len(buf):
        raise ValueError((start, length, len(buf)))
    return buf[start:start + length]


def table(name, fields, rows):
    with (OUT/name).open('w', encoding='utf8', newline='') as fp:
        w = csv.writer(fp, lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)


def sha(buf):
    return hashlib.sha256(buf).hexdigest()


def volume(image):
    block, = unpack('H', image, 2)
    assert image[:2] == b'ER' and block == 512
    count, = unpack('I', image, block+4)
    assert 0 < count < 256
    parts = []
    for i in range(1, count+1):
        p = bytes(take(image, block*i, block))
        assert p[:2] == b'PM'
        start, length = unpack('II', p, 8)
        parts.append([start, length, *(p[j:j+32].split(b'\0')[0].decode('ascii') for j in (16,48))])
    table('partitions.csv', 'first_sector sectors name type', parts)
    (start, length, _, _), = [p for p in parts if p[3] == 'Apple_HFS']
    v = take(image, block*start, block*length)
    h = take(v, 1024, 512)
    assert h[:4] == b'H+\0\4'
    files, folders, bs, blocks = unpack('4I', h, 32)
    assert bs*blocks <= len(v) and bs >= 512

    def fork(record, offset):
        size, _, total = unpack('QII', record, offset)
        extents = [unpack('II',record,j) for j in range(offset+16,offset+80,8)]
        if sum(n for _, n in extents) != total or size > total*bs or total > blocks:
            raise ValueError('fork requires overflow extents or has invalid size')
        return b''.join(take(v, s*bs, n*bs) for s,n in extents if n)[:size]

    catalog = fork(h, 272)
    _, root, nrec, node, last, ns, _, nodes = unpack('H4IHHI', catalog, 14)
    assert ns >= 512 and nodes*ns <= len(catalog)
    seen, entries, records = set(), {}, 0
    prev = 0
    while node:
        assert node < nodes and node not in seen
        seen.add(node)
        b = take(catalog, ns*node, ns)
        nxt, back, kind, height, count = unpack('IIbBH', b, 0)
        assert kind == -1 and height == 1 and back == prev and count < ns//2
        offs = unpack(f'{count+1}H', b, ns-2*(count+1))[::-1]
        assert offs[0] == 14 and offs[-1] <= ns-2*(count+1)
        for start,end in zip(offs,offs[1:]):
            r = take(b, start, end-start)
            kl, parent, nl = unpack('HIH', r, 0)
            assert kl == 6 + nl*2
            name = r[8:2+kl].decode('utf-16be')
            d = r[kl+2:]
            typ, = unpack('H', d, 0)
            records += 1
            if typ in (3,4):
                continue
            cnid, = unpack('I', d, 8)
            assert typ in (1,2) and cnid not in entries
            entries[cnid] = parent, name, typ, d
        prev, node = node, nxt
    assert prev == last and records == nrec
    assert sum(e[2]==2 for e in entries.values()) == files
    assert len(entries) == files + folders + 1
    for cnid, (_, name, typ, d) in entries.items():
        path, i, ancestry = [], cnid, set()
        while i != 1:
            assert i not in ancestry
            ancestry.add(i)
            i, part, _, _ = entries[i]
            path.append(part)
        path = '/'.join(path[::-1])
        if typ == 1:
            yield cnid, path, 'folder', '', b'', b''
        else:
            ft, cr = (d[j:j+4].decode('mac_roman').strip('\x00') for j in (48,52))
            yield cnid, path, ft, cr, fork(d, 88), fork(d,168)


def export():
    CD.mkdir(parents=True, exist_ok=True)
    rows = []
    image = TOAST.read_bytes()
    print('toast', sha(image))
    for num,path,typ,creator,data,res in volume(memoryview(image)):
        reason = []
        if typ in {'APPL','shlb','INIT','cdev','appe','FBA ','DRVR','XFCN','XOnl'} or data.startswith(b'Joy!peff'):
            reason.append('executable')
        if re.search(r'(?i)debug|symbol|source|\.(?:x?sym|map|s|asm|h|c|hpp|cpp|cc|p|pas|exp|lib|o|a|mcp|rsrc|pch|dbg|lst|exe|dll)$',path):
            reason.append('filename')
        if (re.search(rb'(?:^|[\r\n])[ \t]*#\s*(?:include|define|pragma)\s', data)
                or typ in {'C   ','Xsym'} or (typ == 'TEXT' and b'\0' not in data[:2048])):
            reason.append('text/possible source')
        if b'Joy!peff' in res or b'CODE' in res:
            reason.append('resource candidate')
        local = ''
        if reason:
            # Numeric prefix and restricted alphabet keep catalog paths out of host paths.
            local = str(num)+'_'+re.sub('[^A-Za-z0-9._-]', '_', path.split('/')[-1])[:64].rstrip('.')
            for payload,suffix in ((data,''),(res,'.rsrc')):
                dest = CD/(local+suffix)
                assert dest.resolve().parent == CD.resolve()
                if payload:
                    dest.write_bytes(payload)
            print(num,ascii(path),typ,len(data),len(res),local)
        rows.append((num,path,typ,creator,len(data),len(res),sha(data),sha(res),local,' | '.join(reason)))
    table('volume.csv','cnid path type creator data_size resource_size data_sha256 resource_sha256 extracted_as reason',sorted(rows))
    return rows


if __name__ == '__main__':
    export()
