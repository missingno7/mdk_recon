"""Reproduce the Mac CD comparison from the repository root, with python -I -B."""
import csv
import json
import re
import struct
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MAC = HERE.parent / 'mac'
sys.path[:0] = [str(HERE), str(MAC)]
import hfs
import pef
import disc as toast
from hfs import check, sha, table, unpack


def rows(path):
    with path.open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def test_overflow():
    # One synthetic leaf extends a fragmented resource fork beyond inline block 3.
    tree = bytearray(1024)
    struct.pack_into('>bBH', tree, 8, 1, 0, 3)
    struct.pack_into('>H4IHHI', tree, 14, 1, 1, 1, 1, 1, 512, 7, 2)
    struct.pack_into('>4H', tree, 504, 504, 248, 120, 14)
    struct.pack_into('>bBH', tree, 520, -1, 1, 1)
    struct.pack_into('>BBIH6H', tree, 526, 7, 255, 17, 3, 1, 1, 0, 0, 0, 0)
    struct.pack_into('>HH', tree, 1020, 34, 14)
    extra = hfs.load_overflow(tree)
    area = b''.join(bytes([n])*512 for n in range(6))

    def read(kind):
        return hfs.read_fork(area, 512, extra, 17, kind, (0, 1, 3, 1, 5, 1), 1541, 2048)

    try:
        read(0)
    except ValueError as exc:
        check('missing overflow' in str(exc), 'wrong rejection')
    else:
        raise ValueError('data fork consumed resource extent')
    check(read(255) == area[:512]+area[1536:2048]+area[2560:]+area[512:517]
          and not extra, 'overflow or EOF handling')


def compare_toast(files):
    old = {r['path']: r for r in rows(MAC/'volume.csv') if r['type'] != 'folder'}
    changes = []
    for r in files:
        path = r['path']
        prev = old.pop(path, None)
        delta = [k for k in r if k not in ('path', 'cnid') and prev and prev[k] != r[k]]
        status = ('changed' if delta else 'same') if prev else 'CD only'
        changes.append((r['cnid'], path, prev['cnid'] if prev else '', status, ' '.join(delta)))
    changes.extend(('', p, r['cnid'], 'Toast only', '') for p, r in old.items())
    table('toast.csv', 'cnid path toast_cnid status changed_fields', changes)
    print('Toast', Counter(r[3] for r in changes))


def movie_diff(data):
    # disc.volume normally writes partitions.csv in research/mac. Redirect to scratch.
    toast.OUT = hfs.ROOT/'build/mac3'
    toast.OUT.mkdir(parents=True, exist_ok=True)
    image = toast.TOAST.read_bytes()
    check(sha(image) == 'a7de1fac8928d584e5cad7143d7760252e18676981e9afd0946a508fe155b028',
          'Toast hash')
    old = next(r[4] for r in toast.volume(memoryview(image)) if r[1] == 'MDK/Concept Movie')
    ref = next(r for r in rows(MAC/'volume.csv') if r['path'] == 'MDK/Concept Movie')
    check(sha(old) == ref['data_sha256'] and len(data) == len(old), 'movie mismatch')
    size, tag = unpack('I4s', data, 0)
    check(tag == b'moov' and unpack('I4s', data, size) == (len(data)-size, b'mdat')
          and old[:size+8] == data[:size+8], 'movie atom layout')
    different = []
    for i in range(0, len(data), 4096):
        x, y = data[i:i+4096], old[i:i+4096]
        if x != y:
            different.append((i, sum(a != b for a, b in zip(x, y))))
    print('Concept Movie mdat', len(different), 'blocks', sum(n for _, n in different),
          'bytes differ, first/last block offsets', different[0][0], different[-1][0])


def compare_pc(files, pins):
    root = hfs.ROOT/'assets/gog'
    groups = {'FALL3D', 'MISC', 'STREAM', 'TRAVERSE'}
    pc = {}
    hashes = {}
    for file in sorted(root.rglob('*')):
        if file.is_file():
            path = file.relative_to(root).as_posix()
            digest = sha(file.read_bytes())
            check(digest == pins['assets/gog/'+path], 'PC hash '+path)
            hashes.setdefault(digest, []).append(path)
            if path.split('/')[0].upper() in groups:
                pc[path.upper()] = (path, file.stat().st_size, digest)
    result = []
    for r in files:
        key = r['path'].split('/', 1)[1].upper()
        if key.split('/')[0] not in groups:
            continue
        digest = r['data_sha256']
        match = pc.pop(key, None)
        if match:
            status = 'same' if digest == match[2] else 'different'
        elif digest in hashes:
            path = hashes[digest][0]
            match = (path, (root/path).stat().st_size, digest)
            status = 'same elsewhere'
        else:
            status, match = 'CD only', ('', '', '')
        result.append([r['path'], r['data_size'], digest, status, *match, ''])
    result.extend(['', '', '', 'PC only path', *v, ''] for v in pc.values())
    by_path = {r[0]: r for r in result if r[3] == 'different'}
    for _, path, _, _, data, _ in hfs.disc():
        if path in by_path:
            r = by_path[path]
            other = (root/r[4]).read_bytes()
            r[-1] = next((i for i, (a, b) in enumerate(zip(data, other)) if a != b),
                         min(len(data), len(other)))
            if path.endswith('/LEVEL7.CMI'):
                print(path, 'offset PC CD', [(i, a, b) for i, (a, b) in
                      enumerate(zip(other, data, strict=True)) if a != b])
    table('pc.csv', 'cd_path cd_size cd_sha256 status pc_path pc_size pc_sha256 first_diff', result)
    print('PC', Counter(r[3] for r in result))


def traceback_names(code):
    """Include plain C and C++ tables in the installer, independent of language byte."""
    end = 0
    for p in range(0, len(code)-18, 4):
        if code[p:p+5] != bytes(5) or not (code[p+6] & 32 and code[p+7] & 64):
            continue
        size, n = unpack('IH', code, p+12)
        raw = code[p+18:p+18+n]
        if 0 < size <= p and size % 4 == 0 and len(raw) == n and re.fullmatch(rb'\.[!-~]+', raw):
            check(p-size >= end, 'overlapping traceback bodies')
            end = (p+18+n+3) & ~3
            yield raw.decode('ascii')


def check_game(code):
    funcs, _, types = pef.trace(code)
    for prefix in ('cd_', ''):
        known = rows(MAC/(prefix+'functions.csv'))
        for (start, size, raw, name, args), r in zip(funcs, known, strict=True):
            check((raw, name, args) == (r['mangled'], r['name'], r['params']), 'signature/order')
            if prefix:
                check((start, size) == (int(r['addr'], 16), int(r['size'])), 'extent')
    check(set(types) == {r['type'] for r in rows(MAC/'types.csv')}, 'type set')
    # The crosswalk refers to update offsets, so use the update rows from the last pass.
    signatures = {r['addr']: r['name']+'('+(r['params'] or '?')+')' for r in known}
    pairs = rows(MAC/'pc_names.csv')
    for pair in pairs:
        address = pair['evidence'].split(' | ')[0].removeprefix('Mac +')
        check(signatures[address] == pair['signature'], 'PC crosswalk')
    print('MacMDK', len(funcs), 'bodies', len(types), 'types',
          sum('__F' in r[2] for r in funcs), 'encoded signatures', len(pairs), 'PC proposals')


def containers(path, fork, b):
    for hit in re.finditer(b'Joy!peff', b):
        p = hit.start()
        arch, version = unpack('4sI', b, p+8)
        count, = unpack('H', b, p+32)
        if p+40+28*count > len(b):
            yield path, fork, p, arch.decode(), count, '', '', 'section headers exceed fork'
            continue
        check(count == 3 and version == 1 and arch in (b'm68k', b'pwpc'), 'unknown PEF')
        sections = {}
        for i in range(count):
            n, pos, kind = unpack('IIB', b, p+40+28*i+16)
            check(p+pos+n <= len(b), 'section outside fork')
            sections[kind] = b[p+pos:p+pos+n]
        exports, = unpack('I', sections[4], 52)
        code = sections[0]
        names = list(traceback_names(code)) if arch == b'pwpc' else []
        if path == 'MDK/MacMDK':
            check_game(code)
            check(names == [r['mangled'] for r in rows(MAC/'cd_functions.csv')], 'tracebacks')
        yield path, fork, p, arch.decode(), count, exports, len(names), 'PEF v1'


def resources(b):
    d, m, ds, ms = unpack('4I', b, 0)
    check(d+ds <= len(b) and m+ms <= len(b), 'resource map bounds')
    t = m+unpack('H', b, m+24)[0]
    last, = unpack('h', b, t)  # -1 is an empty resource map
    for i in range(last+1):
        ty, num, off = unpack('4sHH', b, t+2+8*i)
        for j in range(num+1):
            rid, _, attr = unpack('hHI', b, t+off+12*j)
            p = d+(attr & 0xffffff)
            n, = unpack('I', b, p)
            check(p+4+n <= d+ds, 'resource data bounds')
            yield ty.decode('mac_roman'), rid, b[p+4:p+4+n]


def scan():
    pefs, macsbug, versions = [], [], []
    for i, path, ft, cr, data, res in hfs.disc():
        if path == 'MDK/DrawSprocketLib':
            for b, suffix in ((data, ''), (res, '.rsrc')):
                check(b == (toast.CD/('22_DrawSprocketLib'+suffix)).read_bytes(), 'known fork')
        if path == 'MDK/Concept Movie':
            movie_diff(data)
        if re.search(r'(?i)debug|symbol|source|makefile|\.(x?sym|map|pdb|dbg|lst|s|asm|h|c|hpp|cpp|cc|'
                     r'p|pas|exp|lib|o|a|mcp|rsrc|pch|prj|mak|obj)$', path) or ft.lower() in (
                         'xsym', 'sym ', 'mcp ', 'c   '):
            print('review filename/type', repr(path), ft, cr)
        for fork, b in (('data', data), ('resource', res)):
            pefs.extend(containers(path, fork, b))
            if (re.search(rb'(?:^|[\r\n])[ \t]*#[ \t]*(?:include|define|pragma)\b', b)
                    or any(tag in b for tag in (b'MacsBug', b'xSYM', b'SYMBOLICS', b'CodeWarrior'))):
                print('review contents', repr(path), fork)
            for hit in re.finditer(rb'\x4e[\x75\xd0]([\x81-\x9f])', b):
                start = hit.end()
                name = b[start:start+(hit[1][0] & 31)]
                if (start % 2 and re.fullmatch(rb'[A-Za-z_.$][\w.$]*', name)
                        and b[start+len(name):][:2] == bytes(2)):
                    macsbug.append((path, fork, start-1, name.decode()))
        if res:
            for ty, rid, payload in resources(res):
                if ty == 'vers':
                    k = 7+payload[6]
                    versions.append((path, rid, payload[:6].hex(), payload[7:k].decode('mac_roman'),
                                     payload[k+1:k+1+payload[k]].decode('mac_roman')))
                if ty == 'CDEF':
                    print('CDEF', path, rid, res.index(payload), len(payload))
    table('pef.csv', 'path fork offset arch sections exports named_ppc verdict', pefs)
    table('macsbug.csv', 'path fork length_byte_offset name', macsbug)
    table('vers.csv', 'path id version_region_hex short long', versions)
    print('MacsBug candidates', Counter(r[0] for r in macsbug))


if __name__ == '__main__':
    check(__debug__, 'research/mac readers require assertions')
    test_overflow()
    pins = {r['path']: r['sha256'] for r in json.loads((hfs.ROOT/'config/asset_hashes.json').read_bytes())}
    check(pins['assets/'+hfs.ISO.name] == hfs.DIGEST, 'CD pin')
    hfs.inventory()
    files = rows(HERE/'volume.csv')
    compare_toast(files)
    compare_pc(files, pins)
    scan()
