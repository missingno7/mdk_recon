"""Does a function's code depend on the compiler's working directory or header root length?

  python research/final1/envsweep.py TU CAND.c name_=VA [--inc DIR] [--cwd 25-110] [--incpad 0-14] [--jobs 8]

Watcom 11.0 keeps absolute paths on its heap, and two stale-memory reads in its back end make some code depend on
their lengths (docs/questions.md Q11). The gate pins a 42-byte cwd and the 29-byte header root. This sweep compiles
one full TU copy at every cwd length in the range (and optionally with the header root copied to longer paths) and
prints, for each distinct code of the function, the lengths that gave it and its score against the original.
Diagnostic only: a hit at another length is evidence about the original build path, never a proof input.
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
import bsearch as B   # noqa: E402
import cc             # noqa: E402
import omf            # noqa: E402


def extract(u, objbytes):
    """The function's code with fixup fields cleared, and the addresses its fields refer to (as bsearch.inplace)."""
    mod, _ = omf.parse_module(objbytes)
    spot = next(((i, o) for n, i, o, l in mod.publics if n == u.target), None)
    if not spot:
        return None
    i, o = spot
    pubs = {(j, p): '' if l and n not in u.own else n for n, j, p, l in mod.publics}
    fixed = {(f.seg, f.off) for f in mod.fixups}
    data, refs = bytearray(mod.segments[i].data), {}
    end = min([p for j, p in pubs if j == i and p > o], default=mod.segments[i].size)
    for f in mod.fixups:
        if f.seg == i and o <= f.off < end:
            kind, d = f.target[0] & 3, f.target[1]
            add = (f.disp or 0)+int.from_bytes(data[f.off:f.off+4], 'little') & 0xffffffff
            if kind == 0 and f.self_rel and (d, add) == (i, o):
                data[f.off:f.off+4] = (o-f.off-4 & 0xffffffff).to_bytes(4, 'little')
                continue
            va = u.names.get(mod.externs[d]) if kind == 2 else u.names.get(pubs.get((d, add))) if kind == 0 else None
            if va is not None:
                refs[f.off-o] = va+(add if kind == 2 else 0) & 0xffffffff
            elif kind == 0 and (d, add) not in pubs and (c := B.constant(mod, d, add, fixed)) is not None:
                refs[f.off-o] = c
            data[f.off:f.off+4] = b'\0\0\0\0'
    got = B.unpad(bytes(data[o:end]), u.size)
    while len(got) > u.size and got[-1] == 0:
        got = got[:-1]
    got = B.unpad(got, u.size)
    names = tuple(sorted((k, v) for k, v in refs.items() if k < len(got)))
    return got, names


def compile_at(u, text, work, inc_roots, flags, exe, env0):
    rel = Path(u.tu.removeprefix('src/'))
    (work/rel).parent.mkdir(parents=True, exist_ok=True)
    (work/rel).write_bytes(text)
    env = dict(env0, TMP=str(work), TEMP=str(work), INCLUDE=';'.join(map(str, inc_roots)))
    r = subprocess.run([exe, *flags, str(rel), '-fo=unit.obj'], cwd=work, env=env, capture_output=True, timeout=300)
    obj = work/'unit.obj'
    if r.returncode or not obj.is_file():
        return None, (r.stdout+r.stderr).decode('latin1')[-600:]
    return obj.read_bytes(), ''


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('tu')
    ap.add_argument('cand')
    ap.add_argument('target')
    ap.add_argument('--inc', default=str(ROOT/'src/include'), help='project header root (29 bytes in the gate)')
    ap.add_argument('--cwd', default='25-110')
    ap.add_argument('--incpad', default='0-0', help='extra bytes on the header root path (copies the headers)')
    ap.add_argument('--jobs', type=int, default=8)
    ap.add_argument('--base', default=str(ROOT/'build'))
    a = ap.parse_args()
    name, va = a.target.rsplit('=', 1)
    B.start((a.tu, a.cand, name, int(va, 16)))
    u = B.UNIT
    prof = cc.profile(cc.default_profile(u.tu))
    ent, root = cc.install(prof['install'])
    exe = str(root/ent['tools'][prof['tool']])
    env0 = dict(SYSTEMROOT=os.environ.get('SYSTEMROOT', r'C:\Windows'), WATCOM=str(root), PATH=str(root/'BINNT'))
    wat = [root/p for p in ent.get('include', [])]
    text = Path(a.cand).read_bytes().replace(b'\r\n', b'\n')
    lo, hi = map(int, a.cwd.split('-'))
    plo, phi = map(int, a.incpad.split('-'))
    base = Path(a.base)
    jobs = []
    incs = {}
    for pad in range(plo, phi+1):
        if pad == 0:
            incs[pad] = Path(a.inc)
        else:
            d = base/('i'+'x'*max(0, len(a.inc)+pad-len(str(base))-2))
            if len(str(d)) != len(a.inc)+pad:
                continue
            shutil.rmtree(d, ignore_errors=True)
            shutil.copytree(a.inc, d)
            incs[pad] = d
    for pad, inc in incs.items():
        for n in range(lo, hi+1):
            fill = n-len(str(base))-1
            if fill < 1:
                continue
            jobs.append((pad, n, base/('w%d_'%pad+'y'*fill)[:fill], inc))

    def run(job):
        pad, n, work, inc = job
        work = Path(str(work)[:-1]+chr(ord('a')+pad % 26)) if False else work
        shutil.rmtree(work, ignore_errors=True)
        work.mkdir(parents=True)
        assert len(str(work)) == n, (work, n)
        try:
            obj, err = compile_at(u, text, work, [Path(a.cand).resolve().parent, *wat, inc], prof['flags'], exe, env0)
            if obj is None:
                return pad, n, None, err
            got = extract(u, obj)
            return pad, n, got, ''
        finally:
            shutil.rmtree(work, ignore_errors=True)
    # distinct pads must not share a work dir name of the same length: run pads one after another
    results = {}
    for pad in incs:
        with ThreadPoolExecutor(1 if a.jobs == 1 else a.jobs) as ex:
            # same-length dirs are unique within a pad because n is unique
            for pad_, n, got, err in ex.map(run, [j for j in jobs if j[0] == pad]):
                if got is None:
                    print('pad', pad_, 'cwd', n, 'failed', err.strip().splitlines()[-1:] if err else '')
                    continue
                code, names = got
                key = hashlib.sha1(code+repr(names).encode()).hexdigest()[:10]
                score = u.score(code, names)
                results.setdefault(key, dict(score=score[:3], where=[]))['where'].append((pad_, n))
    for pad in incs:
        if pad:
            shutil.rmtree(incs[pad], ignore_errors=True)
    for key, r in sorted(results.items(), key=lambda kv: kv[1]['score']):
        by = {}
        for pad, n in r['where']:
            by.setdefault(pad, []).append(n)
        print(key, 'score', r['score'][0], 'bytes', r['score'][1], 'dist', r['score'][2],
              ' '.join(f'pad{p}:{ranges(v)}' for p, v in sorted(by.items())))


def ranges(v):
    v = sorted(v)
    out, s = [], v[0]
    for x, y in zip(v, v[1:]+[None]):
        if y != x+1:
            out.append(f'{s}-{x}' if s != x else str(s))
            s = y
    return ','.join(out)


if __name__ == '__main__':
    main()
