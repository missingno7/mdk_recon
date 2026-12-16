"""Collect the best known body of every open function into build/best/VA.c (full TU copies on the current src).

  python tools/best_bodies.py [--work build/p4/work.json] [--jobs 6] [--only VA,...]

Looks at src, candidates/*/ready, round states (build/lanes) and the searches in build/bsearch/all. Every body is scored inside the current
src file, and every version also as the whole file it came in, because some need their own declarations. Writes build/best/index.json. Diagnostic only. Idea and layout from rayman_recon.
"""
import argparse
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bsearch as B
from permute_edits import bounds

BEST = Path('build/best')


def compiles(tu, name, va, text):
    p = BEST/f'{va}.try.c'
    p.write_bytes(text.encode('latin1'))
    try:
        B.start((tu, p, name, int(va, 16)))
        return bool(B.baseline(B.UNIT.src[B.UNIT.h+len(B.UNIT.head):B.UNIT.b]))
    except Exception:
        return False
    finally:
        p.unlink()


def one(job):
    va, tu, name, extra, more = job
    try:
        B.start((tu, tu, name, int(va, 16)))
        u = B.UNIT
        root = u.src[u.h+len(u.head):u.b]
        found, paths = {root: 'src'}, [Path(extra)] if extra else []
        paths += [*Path('candidates').glob(f'*/ready/{va}*.c'), *Path('build/lanes').glob(f'*/state/{va}/best.c')]
        for d in Path('build/bsearch/all').glob(f'{va}*'):
            paths += [d/'best.c', *sorted(d.glob('hit*.c')), *sorted(d.glob('bind*.c'))[:1]]
        seen = set(paths)
        paths += [p for p in map(Path, more) if p not in seen]
        for p in paths:
            if p.is_file():
                try:
                    t = p.read_bytes().decode('latin1').replace('\r\n', '\n')
                    x, y = bounds(t, u.name)
                    found.setdefault(t[x:y], p.as_posix())
                except Exception:                                        # a half-written file
                    continue
        bodies, rows = list(found), {}
        for i in range(0, len(bodies), B.BATCH):
            for j, r in B.compile_batch(bodies[i:i+B.BATCH]).items():
                rows[i+j] = r
        k = min(rows, key=lambda i: (rows[i][2], i))
        size, best = u.size, (rows[k][2], rows[k][4], found[bodies[k]], u.full(bodies[k]), False)
        own = paths if not more else sorted(paths, key=lambda p: -p.stat().st_mtime if p.is_file() else 0)[:400]
        for p in own:                                                    # a version may need its own declarations
            if p.is_file():
                try:
                    B.start((tu, p, name, int(va, 16)))
                    u = B.UNIT
                    r = B.compile_batch([u.src[u.h+len(u.head):u.b]]).get(0)
                    if r and r[2] < best[0]:
                        best = r[2], r[4], p.as_posix(), u.src, True
                except Exception:
                    continue
        text, broken = best[3], False
        if not compiles(tu, name, va, text):                             # versions are compiled at the end of the file, where every include is visible
            lines = text.split('\n')
            inc = [x for x in lines if x.startswith('#include')]
            text = '\n'.join(dict.fromkeys(inc))+'\n'+'\n'.join(x for x in lines if not x.startswith('#include'))
            broken = not compiles(tu, name, va, text)
        (BEST/f'{va}.c').write_bytes(text.encode('latin1'))
        return dict(va=va, tu=tu, name=name, score=best[0], distance=best[1], size=size, src=rows[0][2] if 0 in rows else None,
                    origin=best[2], bodies=len(bodies), lost=len(bodies)-len(rows), own_file=best[4], broken=broken)
    except Exception as e:
        return dict(va=va, tu=tu, name=name, score=None, error=repr(e)[:200])


def scan(names):
    """Every .c file under build, candidates and research that defines one of these functions, one file per distinct text of the function.
    Lanes keep their best version under any name: until 2026-12-16 such files were missed, STREAM_init_ was searched from 752 although a 22 existed."""
    found, seen = {n: [] for n in names}, set()
    define = re.compile(r'(?m)^[A-Za-z_][^\n;(){}]*?\b('+'|'.join(map(re.escape, names))+r')\s*\([^;{}]*\)\s*\{')
    for top in ('candidates', 'build', 'research'):
        for d, dirs, files in os.walk(top):
            dirs[:] = [x for x in dirs if x not in ('infra', 'tmp', 'cc', 'best')]
            for f in files:
                if not f.endswith('.c'):
                    continue
                try:
                    t = Path(d, f).read_bytes().decode('latin1').replace('\r\n', '\n')
                except OSError:
                    continue
                for m in define.finditer(t):
                    end = t.find('\n}', m.end())
                    key = m[1], hash(t[m.start():end])
                    if key not in seen:
                        seen.add(key)
                        found[m[1]].append(Path(d, f).as_posix())
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--work', default='build/p4/work.json')
    ap.add_argument('--jobs', type=int, default=6)
    ap.add_argument('--only', default='')
    ap.add_argument('--deep', action='store_true', help='look at every .c file under build, candidates and research (minutes)')
    a = ap.parse_args()
    only = set(filter(None, a.only.split(',')))
    accepted = {f['va'] for t in json.loads(Path('recovery.json').read_text())['tus'].values() for f in t['functions'].values()}
    jobs = [[va, w['tu'], w['name'], w.get('src'), ()] for va, w in json.loads(Path(a.work).read_text()).items()
            if va not in accepted and (not only or va in only)]
    if a.deep:
        found = scan([j[2].rstrip('_') for j in jobs])
        for j in jobs:
            j[4] = found[j[2].rstrip('_')]
        print('files with another version:', {j[2]: len(j[4]) for j in jobs}, flush=True)
    BEST.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(a.jobs) as ex:
        rows = list(ex.map(one, jobs))
    index = BEST/'index.json'
    if only and index.exists():
        rows += [r for r in json.loads(index.read_text()) if r['va'] not in {r['va'] for r in rows} | accepted]
    rows.sort(key=lambda r: (r['score'] is None, r['score'] or 0))
    index.write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(*(r.get(k) for k in ('score', 'src', 'size', 'va', 'name', 'bodies', 'lost')), 'DOES NOT COMPILE IN ITS FILE' if r.get('broken') else '', 'own declarations:' if r.get('own_file') else '', r.get('origin') or r.get('error'))


if __name__ == '__main__':
    main()
