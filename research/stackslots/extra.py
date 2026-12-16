"""Which extra or missing temporary lets some declaration order give all original homes?

  python research/stackslots/extra.py TU FILE PUBLIC VA OUTDIR [--minutes 6] [--jobs 16]

For versions where order.py leaves wrong homes: adds or drops 1 to 4 names at every place of the traced list and solves the order again. Ids run with the code, so a place in the list is a place
in the source. Prints the places by what they reach; 'near' lists the instructions around the neighbour's first use when it has a live range."""
import argparse, copy, random, sys, time, collections
from multiprocessing import Pool
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2]/'tools')]

def start(spec):
    global R0, BASE, I, P, O, np, HEAD
    import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)
    import numpy as np, invert as I, predict as P, order as O
    import bsearch as B; B.start(spec[:4]); u = B.UNIT; HEAD = (O.parameters(u.head), len(O.declarations(u.src[u.h+len(u.head):u.b])[2]))
    BASE = I.setup(*spec); R0 = BASE[0]

def job(item):
    kind, n, size, at, seconds = item; r = copy.deepcopy(R0); key = P.key; lists = [*r['rough'], *r['rough_sorted'], r['before']]
    try:
        if kind == '+':
            anchor = R0['before'][at]; k0 = key(anchor)
            for l in lists:
                p = [i for i, x in enumerate(l) if key(x) == k0]
                if p: l[p[0]:p[0]] = [dict(anchor, size=size, offset=700+j, usage=0, flags=1, sym=0, savings=None, refs=0) for j in range(n)]
        else:
            gone = {key(x) for x in R0['before'][at:at+n]}
            if gone & set(BASE[2]) or any(x['sym'] for x in R0['before'][at:at+n]): return None
            for l in lists: l[:] = [x for x in l if key(x) not in gone]
        old = I.setup; I.setup = lambda *a: (r, *BASE[1:])
        try: M = O.Model((), *HEAD)
        finally: I.setup = old
    except Exception as e: return 9999, item[:4], repr(e)[:80]
    free = np.array(M.span, np.int64); best, t0, k = None, time.time(), 0
    while time.time()-t0 < seconds:
        b, o, _ = O.climb(11+k, 1, M.same, free, M.args, M.out, M.keep); k += 1; best = b if best is None else min(best, b)
        if not best: break
    return int(best), item[:4], ''

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for x in ('tu', 'file', 'public', 'va', 'out'): ap.add_argument(x)
    ap.add_argument('--minutes', type=float, default=6); ap.add_argument('--jobs', type=int, default=16); ap.add_argument('--seconds', type=float, default=1.5)
    a = ap.parse_args(); spec = (a.tu, a.file, a.public, int(a.va, 16), a.out); start(spec); N = len(R0['before']); t0 = time.time()
    J = [('+', 0, 4, 0, a.seconds)]*3+[('+', n, z, p, a.seconds) for n in (1, 2, 3, 4) for z in (4, 8, 2) for p in range(0, N, 6)]+[('-', n, 0, p, a.seconds) for n in (1, 2, 3, 4) for p in range(0, N, 6)]
    random.Random(1).shuffle(J); got = []
    with Pool(a.jobs, start, (spec,)) as p:
        it = p.imap_unordered(job, J)
        for _ in J:
            try: x = it.next(max(.1, a.minutes*60-(time.time()-t0)))
            except Exception: break
            if x: got.append(x)
        p.terminate()
    got.sort(key=lambda x: (x[0], str(x[1]))); print(f'{a.public}: {N} names, {len(got)} of {len(J)} changes tried; wrong homes under the best order:', sorted(collections.Counter(x[0] for x in got).items())[:16]); print('unchanged list:', [x[0] for x in got if x[1][:2] == ('+', 0)])
    by = collections.defaultdict(list)
    for b, (k, n, z, p), _ in got: by[k, n, z].append(b)
    for k, v in sorted(by.items()): print(' ', *k, 'min', min(v), 'mean %.1f' % (sum(v)/len(v)))
    for b, (k, n, z, p), e in got[:24]: x = R0['before'][p]; print(b, f'{k}{n} of {z} bytes at {p} (next to name {x["id"]} size {x["size"]} block {x["block"]})', e)
