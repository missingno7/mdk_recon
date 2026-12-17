"""Which single edits leave the instructions alone and change the number of register allocation rounds, or whether a name has competition?

  python research/stackslots/rounds.py TU func_=VA FILE.c [--minutes 8] [--jobs 8]

Use it when rank.py says that a name needs "no competition": a name used in several blocks has competition in the first round and can lose it only in a later one."""
import argparse, collections, os, random, sys, time
from multiprocessing import Pool
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2]/'tools')]
import neutral as N

def job(item):
    import order as O
    body, label, score = item
    try: best, ok, real, new, M = O.reach(N.S, N.OUT/f't{os.getpid()}', body, N.SEC, 7)
    except (Exception, SystemExit) as e: return 998, label, score, None, str(e)[-60:], body
    r = M.r; homes = {int(k.split('@')[0]) for k in M.loc}; last = {}
    for l in r['rough']:
        for x in l: last[x['id']] = x['savings']
    return best+(0 if ok else 500), label, real, (len(r['rough']), len(r['before'])), tuple(sorted((v, last.get(int(k.split('@')[0]))) for k, v in M.loc.items())), new

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for x in ('tu', 'target', 'file'): ap.add_argument(x)
    ap.add_argument('--out', default='build/reorder/rounds'); ap.add_argument('--minutes', type=float, default=8); ap.add_argument('--jobs', type=int, default=8); ap.add_argument('--seconds', type=float, default=1)
    a = ap.parse_args(); name, va = a.target.rsplit('=', 1); spec = (a.tu, a.file, name, int(va, 16)); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    import bsearch as B, forms
    N.start(spec, a.out, a.seconds); u = B.UNIT; root = u.src[u.h+len(u.head):u.b]; t0 = time.time()
    kids = [(root, '(as it is)')]+list(B.children(root).items())
    with Pool(a.jobs, N.start, (spec, a.out, a.seconds)) as p:
        ok = [x for r in p.imap_unordered(N.filter_job, [kids[i:i+60] for i in range(0, len(kids), 60)]) for x in r]
        print(f'{len(kids)} edits, {len(ok)} keep the instructions, {time.time()-t0:.0f}s', flush=True); random.Random(1).shuffle(ok); ok.sort(key=lambda x: x[1] != '(as it is)'); R = []
        it = p.imap_unordered(job, ok)
        for _ in ok:
            try: R.append(it.next(max(1, a.minutes*60-(time.time()-t0))))
            except Exception: break
        forms.stop(p)
    print('traced', len(R), 'rounds and names:', collections.Counter(r[3] for r in R).most_common(12)); print('wrong homes:', sorted(collections.Counter(r[0] for r in R).items()))
    odd = collections.defaultdict(list)
    for r in R: odd[r[3] and r[3][0]].append(r)
    for k, v in sorted(odd.items(), key=lambda x: len(x[1])):
        print(f'== {k} rounds: {len(v)} edits')
        for r in sorted(v, key=lambda r: (r[0], r[2]))[:8]: print('  ', r[0], r[2], r[1], r[3])
    for i, r in enumerate(sorted(R, key=lambda r: (r[0], r[2]))[:10]): (out/f'r{i}.c').write_bytes(u.full(r[5]).encode('latin1'))
