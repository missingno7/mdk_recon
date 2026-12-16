"""Make an exact version plain: apply replacements one by one, compute the declaration order again after each, keep what stays exact.

  python research/stackslots/plain.py TU func_=VA FILE.c EDITS.json OUT.c [--seconds 4] [--jobs 8]

EDITS.json: [[name, [[old, new], ..]], ..]. Tried until none helps any more; prints what the compiler really needs."""
import argparse, json, os, sys, time
from multiprocessing import Pool
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2]/'tools')]
import reorder as R

def apply(body, edit):
    for a, b in edit:
        if body.count(a) != 1: return None
        body = body.replace(a, b)
    return body

def main():
    import bsearch as B
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for x in ('tu', 'target', 'file', 'edits', 'out'): ap.add_argument(x)
    ap.add_argument('--seconds', type=float, default=4); ap.add_argument('--jobs', type=int, default=8); a = ap.parse_args(); name, va = a.target.split('='); spec = (a.tu, a.file, name, int(va, 16)); B.start(spec); u = B.UNIT
    body = u.src[u.h+len(u.head):u.b]; todo = [(n, e) for n, e in json.loads(Path(a.edits).read_text())]; tmp = Path('build/reorder/plain'); tmp.mkdir(parents=True, exist_ok=True)
    with Pool(a.jobs, R.start, (spec, str(tmp), a.seconds)) as pool:
        while todo:
            jobs = [(n, e, t) for n, e in todo if (t := apply(body, e))]
            rows = pool.map(R.solve, [(k, t) for k, (_, _, t) in enumerate(jobs)], chunksize=1); hit = next((k for k, r in enumerate(rows) if r[1] == 0), None)
            print('; '.join(f'{n} {r[0]}/{r[1]}' for (n, _, _), r in zip(jobs, rows)), flush=True)
            if hit is None: break
            print('  kept:', jobs[hit][0], flush=True); body = rows[hit][2]; todo = [x for x in todo if x[0] != jobs[hit][0]]
    Path(a.out).write_bytes(u.full(body).encode('latin1')); print('needed:', ', '.join(n for n, _ in todo) or 'nothing'); print(body[:900])

if __name__ == '__main__': main()
