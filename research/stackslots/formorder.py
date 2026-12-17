"""For every structure of a forms.py template whose instructions are right, compute the best declaration order.

  python -B research/stackslots/formorder.py TU func_=VA FILE.c TEMPLATE.txt [--minutes 8] [--jobs 20] [--seconds 3] [--seed 1] [--edits N] [--out DIR]

forms.py samples structure and order together, so a good structure with a bad order looks bad. The position of compiler temporaries in the stack frame depends on the NUMBER of names in the function (unstable sort), so a
structure that changes no instruction can still repair homes that no declaration order reaches. Phase 1 samples structures for a third of the time and keeps those that differ from the original in stack homes only.
Phase 2 traces each once and climbs over its orders with the model (reorder.py does the same for stored versions). --edits N also tries N mechanical edits of each of the best structures: leads only (D43)."""
import argparse, random, re, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2]/'tools')]
import forms as F, reorder as O2

def init(spec, text, out, seconds):
    global T
    import order as R, bsearch as B
    O2.start(spec, out, seconds); T = F.Template(text); u = B.UNIT
    T.first = {re.search(r'\w+', d[1].lstrip('* '))[0]: i for i, d in enumerate(R.declarations(u.src[u.h+len(u.head):u.b])[2])}   # start from the order of FILE.c

def sample(job):
    import bsearch as B
    seed, n = job; rng = random.Random(seed); texts = {}
    for _ in range(n):
        g = {k: rng.randrange(v) for k, v in T.size.items()}; g.update({(b, n): i+rng.random()/2 for n, i in T.first.items() for b in '123456789'}); t = T.express(g, rng)[0]; texts.setdefault(O2.structure(t), t)
    v = list(texts.values()); out = []
    for i in range(0, len(v), B.BATCH):
        try: out += O2.wrong(v[i:i+B.BATCH])
        except subprocess.TimeoutExpired: pass                         # a busy machine, the next sample goes on
    return len(v), out

def edit(body): return O2.edits(body)

def order(job):
    import order as R
    i, body = job
    try: low, ok, score, text, _ = R.reach(O2.S, O2.OUT/f't{i}', body, O2.SEC, i)
    except Exception as e: return i, 99, False, 99999, f'{e!r}'
    return i, low, ok, score, text

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for x in ('tu', 'target', 'file', 'template'): p.add_argument(x)
    p.add_argument('--minutes', type=float, default=8); p.add_argument('--jobs', type=int, default=20); p.add_argument('--seconds', type=float, default=3); p.add_argument('--seed', type=int, default=1)
    p.add_argument('--edits', type=int, default=0); p.add_argument('--out', default='build/formorder'); a = p.parse_args()
    name, va = a.target.split('='); spec = (a.tu, a.file, name, int(va, 16)); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); t0 = time.time(); end = t0+a.minutes*60
    import bsearch as B
    B.start(spec); u = B.UNIT; found, tried, exact = {}, 0, []
    with Pool(a.jobs, init, (spec, Path(a.template).read_text(encoding='utf-8-sig'), str(out), a.seconds)) as pool:
        jobs = ((a.seed*1000003+i, 200) for i in range(10**9)); live = []
        while time.time() < t0+a.minutes*20 or live:
            while len(live) < a.jobs*2 and time.time() < t0+a.minutes*20: live.append(pool.apply_async(sample, (next(jobs),)))
            r = live.pop(0).get(); tried += r[0]
            for k, b in r[1]: s = O2.structure(b); found[s] = min(found.get(s, (99, '')), (k, b))
        rows = sorted(found.values()); print(f'{tried} structures sampled, {len(rows)} with the right instructions, {time.time()-t0:.0f}s', flush=True)
        queue = [b for _, b in rows]; done = []; live = []; n = 0; grown = not a.edits; best = 99
        while (queue or live) and (time.time() < end or live):
            while queue and len(live) < a.jobs and time.time() < end: live.append(pool.apply_async(order, ((n, queue.pop(0)),))); n += 1
            if not live: break
            i, low, ok, score, text = live.pop(0).get(); done.append((score, low, text, ok))
            if (score, low) < (best if isinstance(best, tuple) else (1e9, 99)):
                best = (score, low); (out/'best.c').write_bytes(u.full(text).encode('latin1')); print(f'{time.time()-t0:5.0f}s  #{i}: score {score:g}, {low} homes wrong, model right {ok}', flush=True)
            if score == 0:
                exact.append(text); (out/f'exact{len(exact)}.c').write_bytes(u.full(text).encode('latin1'))
                if len(exact) >= 5: queue = []
            if not grown and not queue and not live:
                grown = True; top = [d[2] for d in sorted(done)[:6]]; seen = set(found)
                for kids in pool.map(edit, top):
                    random.Random(a.seed).shuffle(kids)
                    for _, b in kids[:a.edits]:
                        s = O2.structure(b)
                        if s not in seen: seen.add(s); queue.append(b)
                print(f'{time.time()-t0:5.0f}s  {len(queue)} edited structures', flush=True)
        pool.terminate()
    low = {}
    for s, k, _, _ in done: low[k] = low.get(k, 0)+1
    print(f'{len(done)} structures ordered, {len(exact)} exact; homes wrong under the best order: {dict(sorted(low.items()))}; {time.time()-t0:.0f}s')
    for k, (s, l, t, _) in enumerate(sorted(done)[:6]): (out/f'top{k+1}.c').write_bytes(u.full(t).encode('latin1'))
if __name__ == '__main__': main()
