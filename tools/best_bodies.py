"""Collect the best known body of every open function into build/best/VA.c (full TU copies on the current src).

  python tools/best_bodies.py [--work build/p4/work.json] [--jobs 6] [--only VA,...]

Looks at src, candidates/*/ready, round states (build/lanes) and the searches in build/bsearch/all. Every body is scored inside the current
src file, and every version also as the whole file it came in, because some need their own declarations. Writes build/best/index.json. Diagnostic only. Idea and layout from rayman_recon.
"""
import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bsearch as B
from permute_edits import bounds

BEST = Path('build/best')


def one(job):
    va, tu, name, extra = job
    try:
        B.start((tu, tu, name, int(va, 16)))
        u = B.UNIT
        root = u.src[u.h+len(u.head):u.b]
        found, paths = {root: 'src'}, [Path(extra)] if extra else []
        paths += [*Path('candidates').glob(f'*/ready/{va}*.c'), *Path('build/lanes').glob(f'*/state/{va}/best.c')]
        for d in Path('build/bsearch/all').glob(f'{va}*'):
            paths += [d/'best.c', *sorted(d.glob('hit*.c')), *sorted(d.glob('bind*.c'))[:1]]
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
        for p in paths:                                                  # a version may need its own declarations
            if p.is_file():
                try:
                    B.start((tu, p, name, int(va, 16)))
                    u = B.UNIT
                    r = B.compile_batch([u.src[u.h+len(u.head):u.b]]).get(0)
                    if r and r[2] < best[0]:
                        best = r[2], r[4], p.as_posix(), u.src, True
                except Exception:
                    continue
        (BEST/f'{va}.c').write_bytes(best[3].encode('latin1'))
        return dict(va=va, tu=tu, name=name, score=best[0], distance=best[1], size=size, src=rows[0][2] if 0 in rows else None,
                    origin=best[2], bodies=len(bodies), lost=len(bodies)-len(rows), own_file=best[4])
    except Exception as e:
        return dict(va=va, tu=tu, name=name, score=None, error=repr(e)[:200])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--work', default='build/p4/work.json')
    ap.add_argument('--jobs', type=int, default=6)
    ap.add_argument('--only', default='')
    a = ap.parse_args()
    only = set(filter(None, a.only.split(',')))
    accepted = {f['va'] for t in json.loads(Path('recovery.json').read_text())['tus'].values() for f in t['functions'].values()}
    jobs = [(va, w['tu'], w['name'], w.get('src')) for va, w in json.loads(Path(a.work).read_text()).items()
            if va not in accepted and (not only or va in only)]
    BEST.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(a.jobs) as ex:
        rows = list(ex.map(one, jobs))
    index = BEST/'index.json'
    if only and index.exists():
        rows += [r for r in json.loads(index.read_text()) if r['va'] not in {r['va'] for r in rows} | accepted]
    rows.sort(key=lambda r: (r['score'] is None, r['score'] or 0))
    index.write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(*(r.get(k) for k in ('score', 'src', 'size', 'va', 'name', 'bodies', 'lost')), 'own declarations:' if r.get('own_file') else '', r.get('origin') or r.get('error'))


if __name__ == '__main__':
    main()
