"""Which variable would need another register priority so that some declaration order gives all original homes?

  python research/stackslots/rank.py TU FILE PUBLIC VA OUTDIR [--minutes 6] [--jobs 8]

The compiler orders names by the savings of their register conflicts before it gives out homes. For versions where order.py leaves wrong homes: gives one name with a home another place in that order
(every rank, or no conflict at all) and solves the declaration order again. The result says what to look for in the source (used in one block only, used more or less often), not what the source was."""
import argparse, collections, copy, random, sys, time
from multiprocessing import Pool
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent)]
import extra as X

def job(item):
    name, value, seconds = item[:3]; more = item[3] if len(item) > 3 else []; r = copy.deepcopy(X.R0); np = X.np
    try:
        if name is not None:
            for l in [*r['rough'], *r['rough_sorted']]:
                for x in l:
                    if x['id'] == name: x['savings'] = value
                    for n, v in more:
                        if x['id'] == n: x['savings'] = v
        old = X.I.setup; X.I.setup = lambda *a: (r, *X.BASE[1:])
        try: M = X.O.Model((), *X.HEAD)
        finally: X.I.setup = old
    except Exception as e: return 9999, name, value, repr(e)[:90]
    free = np.array(M.span, np.int64); best, t0, k, top = None, time.time(), 0, None
    while time.time()-t0 < seconds:
        b, o, _ = X.O.climb(11+k, 1, M.same, free, M.args, M.out, M.keep); k += 1
        if best is None or b < best: best, top = b, o
        if not best: break
    return int(best), name, value, {**{k: v for k, v in M.wrong(top).items()}, **({'and': more} if more else {})}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for x in ('tu', 'file', 'public', 'va', 'out'): ap.add_argument(x)
    ap.add_argument('--minutes', type=float, default=6); ap.add_argument('--jobs', type=int, default=8); ap.add_argument('--seconds', type=float, default=1.5); ap.add_argument('--pair', type=int, help='also try every change together with every change of this name')
    a = ap.parse_args(); spec = (a.tu, a.file, a.public, int(a.va, 16), a.out); X.start(spec); t0 = time.time()
    homes = {int(k.split('@')[0]) for k in X.BASE[2]}; sav = {}
    for l in X.R0['rough']:
        for x in l: sav[x['id']] = x['savings']
    seen = sorted({v for v in sav.values() if v is not None}); ranks = [None, 0]+[v+.5 for v in seen]
    ranks = [None, 0]+sorted({int(v)+1 for v in seen})
    J = [(None, 0, a.seconds)]+[(n, v, a.seconds) for n in sorted(homes & set(sav)) for v in ranks if v != sav[n]]
    if a.pair: J += [(n, v, a.seconds, [(a.pair, w)]) for n, v, _ in J if n not in (None, a.pair) for w in ranks if w != sav[a.pair]]
    random.Random(1).shuffle(J); got = []
    with Pool(a.jobs, X.start, (spec,)) as p:
        it = p.imap_unordered(job, J)
        for _ in J:
            try: got.append(it.next(max(.1, a.minutes*60-(time.time()-t0))))
            except Exception: break
        sys.path.insert(0, 'tools'); __import__('forms').stop(p)
    got.sort(key=lambda x: (x[0], str(x[1]), str(x[2]))); print(f'{a.public}: {len(got)} of {len(J)} changes tried; unchanged:', [x[0] for x in got if x[1] is None], '; wrong homes:', sorted(collections.Counter(x[0] for x in got).items()))
    loc = X.BASE[2]
    for b, n, v, w in got[:30]: print(b, f'name {n} (homes {[k+":"+str(x) for k, x in loc.items() if int(k.split("@")[0]) == n][:2]}) priority {sav.get(n)} -> {v}', w)
