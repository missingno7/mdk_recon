"""Read a single classic HFS partition on a 512-byte APM disc. No host extraction."""
import csv
import hashlib
import struct
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
ISO = ROOT / 'assets/MDK (Shiny Entertainment)(CD-MCR-062-AP-E)(Mac CD)(1998).iso'
DIGEST = '92b5bfa0a0963ac1cdd28e7f48318a62aa1143a29327b840447d25607b27c67c'


def check(ok, why):
    if not ok:
        raise ValueError(why)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def unpack(fmt, buf, pos):
    return struct.unpack_from('>' + fmt, buf, pos)


def partition(image):
    check(image[:4] == b'ER\x02\x00', 'need 512-byte APM')
    sectors, = unpack('I', image, 4)
    count, = unpack('I', image, 516)
    check(0 < count < sectors <= len(image)//512, 'APM size')
    volumes = []
    for i in range(1, count+1):
        p = image[512*i:512*i+512]
        n, first, size = unpack('III', p, 4)
        check(p[:2] == b'PM' and n == count and 0 < first < first+size <= sectors,
              'invalid partition entry')
        if bytes(p[48:80]).split(b'\0')[0] == b'Apple_HFS':
            check(first > count and unpack('I', p, 80) == (0,), 'offset partition')
            volumes.append(memoryview(image)[512*first:512*(first+size)])
    check(len(volumes) == 1, 'expected one HFS volume')
    return volumes[0]


def leaves(tree, max_key):
    """Enumerate records by leaf links, including the empty overflow tree."""
    check(unpack('bBH', tree, 8) == (1, 0, 3) and unpack('H', tree, 510) == (14,),
          'bad B-tree header node')
    depth, root, total, node, last, size, key, nodes = unpack('H4IHHI', tree, 14)
    check(size == 512 and key == max_key and 0 < nodes*size <= len(tree), 'B-tree layout')
    if not total:
        check(not (depth or root or node or last), 'inconsistent empty tree')
        return
    check(depth and 0 < root < nodes and node and last, 'invalid tree root')
    prev = seen = 0
    visited = set()
    while node:
        check(node < nodes and node not in visited, 'bad leaf link')
        visited.add(node)
        b = tree[node*size:(node+1)*size]
        nxt, back, kind, height, count = unpack('IIbBH', b, 0)
        end = size - 2*(count+1)
        check((back, kind, height) == (prev, -1, 1) and count and end > 14, 'bad leaf')
        offsets = unpack(f'{count+1}H', b, end)[::-1]
        check(offsets[0] == 14 and offsets[-1] <= end, 'leaf bounds')
        for start, stop in zip(offsets, offsets[1:]):
            check(start < stop and stop % 2 == 0, 'bad record offsets')
            yield b[start:stop]
            seen += 1
        prev, node = node, nxt
    check(prev == last and seen == total, 'incomplete leaf chain')


def read_fork(area, bs, overflow, cnid, kind, extents, logical, physical):
    """The overflow key uses the file-relative allocation block, not a sector."""
    check(0 <= logical <= physical and physical % bs == 0, 'fork lengths')
    chunks = []
    blocks = 0
    while True:
        before = blocks
        for start, count in zip(extents[::2], extents[1::2]):
            if not count:
                check(not start and blocks*bs == physical, 'short extent list')
                continue
            blocks += count
            check(blocks*bs <= physical and (start+count)*bs <= len(area), 'extent bounds')
            chunks.append(area[start*bs:(start+count)*bs])
        if blocks*bs == physical:
            return b''.join(chunks)[:logical]
        key = (cnid, kind, blocks)
        check(blocks > before and key in overflow, f'missing overflow extent {key}')
        extents = overflow.pop(key)


def load_overflow(tree):
    overflow = {}
    for r in leaves(tree, 7):
        kl, kind, cnid, block = unpack('BBIH', r, 0)
        key = cnid, kind, block
        check(len(r) == 20 and kl == 7 and kind in (0, 255) and key not in overflow,
              'invalid overflow key')
        overflow[key] = unpack('6H', r, 8)
    return overflow


def volume(image):
    v = partition(image)
    h = v[1024:1536]
    check(h[:2] == b'BD' and h[124:126] not in (b'H+', b'HX'), 'need unwrapped classic HFS')
    blocks, bs, _, first = unpack('HIIH', h, 18)
    files, folders = unpack('II', h, 84)
    check(first >= 3 and bs and not bs % 512 and first*512 + blocks*bs <= len(v)-1024,
          'allocation area')
    area = v[first*512:first*512+blocks*bs]

    def system_file(pos, cnid, overflow):
        length, = unpack('I', h, pos)
        return read_fork(area, bs, overflow, cnid, 0, unpack('6H', h, pos+4), length, length)

    # The overflow file must bootstrap from the three MDB extents.
    overflow = load_overflow(system_file(130, 3, {}))
    entries = {}
    for r in leaves(system_file(146, 4, overflow), 37):
        kl, _, parent, n = unpack('BBIB', r, 0)
        # Some writers count the alignment byte in the key length.
        check(n <= 31 and kl in (6+n, (6+n) | 1), 'catalog key length')
        name = r[7:7+n].decode('mac_roman')
        d = r[(kl+2) & ~1:]
        typ = d[0]
        if typ in (3, 4):
            check(not n and len(d) == 46, 'bad thread record')
            continue
        check((typ, len(d)) in ((1, 70), (2, 102)) and n and '/' not in name, 'catalog record')
        cnid, = unpack('I', d, 6 if typ == 1 else 20)
        check(cnid > 1 and cnid not in entries, 'duplicate or reserved CNID')
        entries[cnid] = parent, name, typ, d
    check(sum(e[2] == 2 for e in entries.values()) == files and
          len(entries) == files+folders+1 and entries[2][::2] == (1, 1), 'MDB counts/root')
    paths = set()
    for cnid, (parent, name, typ, d) in sorted(entries.items()):
        bits, visited = [name], {cnid}
        while parent != 1:
            check(parent in entries and parent not in visited, 'bad parent chain')
            visited.add(parent)
            parent, part, folder, _ = entries[parent]
            check(folder == 1, 'non-folder parent')
            bits.append(part)
        path = '/'.join(reversed(bits))
        check(2 in visited and path not in paths, 'bad catalog path')
        paths.add(path)
        if typ == 1:
            continue
        ft, creator = ('' if d[j:j+4] == bytes(4) else d[j:j+4].decode('mac_roman')
                       for j in (4, 8))
        data = read_fork(area, bs, overflow, cnid, 0, unpack('6H', d, 74), *unpack('II', d, 26))
        res = read_fork(area, bs, overflow, cnid, 255, unpack('6H', d, 86), *unpack('II', d, 36))
        yield cnid, path, ft, creator, data, res
    check(not overflow, 'unconsumed overflow records (bad blocks or unsupported layout)')


def disc():
    image = ISO.read_bytes()
    check(len(image) == 252291072 and sha(image) == DIGEST, 'unexpected CD image')
    return volume(image)


def table(name, header, rows):
    with (OUT/name).open('w', encoding='utf8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(header.split())
        writer.writerows(rows)


def inventory():
    rows = []
    for i, path, ft, cr, data, res in disc():
        rows.append((i, path, ft, cr, len(data), len(res), sha(data), sha(res)))
    table('volume.csv', 'cnid path type creator data_size resource_size data_sha256 resource_sha256', rows)
    print(len(rows), 'files')


if __name__ == '__main__':
    inventory()
