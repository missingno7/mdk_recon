"""Compare settings of the template search on planted answers. Every run is in one process and repeatable.

  python research/search_bench/evolve.py CASES.json OUT.jsonl --set NAME[:key=value,...] ... [--versions 3000] [--seeds 1] [--jobs 14] [--only K/N]
  python research/search_bench/evolve.py CASES.json OUT.jsonl --show BASE

Keys: those of forms.DEFAULT, fit, lag (batches in flight, as with that many workers) and step (texts per batch). NAME 'before...' runs the engine of commit 48fb2c4 (forms_before.py)."""
import argparse, collections, json, math, random, sys, time
from multiprocessing import Pool
from pathlib import Path
sys.path[:0] = ['tools', 'research/search_bench']

class Before:
    """The old engine behind ask and tell. Its batches were 30 cells with 8 children each."""
    def __init__(self, F, text, seed):
        self.F, self.rng, self.seen = F, random.Random(seed), set(); F.SEQ = F.number(F.parse(text.replace('\r\n', '\n').strip()+'\n')[0], [0]); self.T = F.Torus((12, 8), self.rng)
    def ask(self, n):
        out, F, rng = [], self.F, self.rng
        for cell, a, b, count in self.T.job(0, 240)[1]:
            for _ in range(count):
                keep = {k: (a if k in a and (k not in b or rng.random() < .5) else b)[k] for k in {**a, **b}} if b else a; pick = {}
                out.append((cell, pick, F.declarations(F.render(F.SEQ, rng, pick, keep), rng, pick, keep).rstrip('\n')))
        return out
    def tell(self, rows): self.T.take([(i, (s, 0, g)) for i, g, s in rows])

def load():
    import bsearch, forms, forms_before                               # once, now: editing the tools later must not change a running comparison

def run(job):
    import traceback
    try: return work(job)
    except Exception: return dict(case=job[0][1], set=job[1], seed=job[3], n=job[4], hit=False, best=None, objects=0, secs=0, error=traceback.format_exc()[-400:])

def work(job):
    case, name, p, seed, limit = job; import bsearch as B, forms as N, forms_before as O
    tu, pub, va, src, tpl = case[:5]; p = dict(p); fit = p.pop('fit', 'grade'); lag = int(p.pop('lag', 1)); step = int(p.pop('step', 48)); t0 = time.time(); text = Path(tpl).read_text('latin1')
    if name.startswith('before'): O.start((tu, src, pub, int(va, 16)), tpl, True); S = Before(O, text, seed)
    else: N.start((tu, src, pub, int(va, 16)), fit); S = N.searcher(N.Template(text), seed, p)
    n, low, flight, hit, objs, calls = 0, 1e9, collections.deque(), False, set(), 0
    asked = 0
    while n < limit and asked < limit*3 and not hit:                  # asked: an engine whose texts never compile must end too
        batch = S.ask(step); asked += len(batch or ())
        if batch: flight.append((batch, N.compile_all(list(dict.fromkeys(t for *_, t in batch)))))
        elif not flight: break
        if len(flight) >= lag or not batch:
            batch, got = flight.popleft(); rows = [(i, g, got[t][0]) for i, g, t in batch if t in got]; S.tell(rows); n += len(got); objs |= {r[2] for r in got.values()}
            at = next((k for k, (_, _, s) in enumerate(rows) if not s), None); hit = at is not None
            if hit: n -= len(got)-at
            low = min([low]+[r[2] for r in rows])
    return dict(case=pub, set=name, seed=seed, n=n, hit=hit, best=low if low < 1e9 else None, objects=len(objs), sizes=getattr(S, 'sizes', None), secs=round(time.time()-t0))

def show(rows, base, limit=None):
    D = {(r['case'], r['seed'], r['set']): r for r in rows}; names = list(dict.fromkeys(r['set'] for r in rows)); cap = limit or max(r['n'] for r in rows); cost = lambda r: r['n'] if r['hit'] and r['n'] <= cap else 2*cap
    print(f'{"setting":26} runs solved  mean cost   against {base}: only this / only base, better / worse (p), median versions ratio when both solve')
    for m in names:
        K = [k for k in D if k[2] == m and (*k[:2], base) in D]; P = [(D[(*k[:2], base)], D[k]) for k in K]
        if not P: continue
        a = sum(y['hit'] and not x['hit'] for x, y in P); b = sum(x['hit'] and not y['hit'] for x, y in P); up = sum(cost(y) < cost(x)*.8 for x, y in P); dn = sum(cost(y) > cost(x)*1.25 for x, y in P); n = up+dn
        z = min(1, 2*sum(math.comb(n, k) for k in range(max(up, dn), n+1))/2**n) if n else 1; q = sorted(y['n']/max(1, x['n']) for x, y in P if x['hit'] and y['hit'])
        print(f'{m:26} {len(P):4} {sum(y["hit"] for _, y in P):5} {sum(cost(y) for _, y in P)/len(P):10.0f}   {a:3} / {b:<3} {up:4} / {dn:<4} (p {z:.3f})  {q[len(q)//2] if q else 0:.2f}')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('cases'); ap.add_argument('out'); ap.add_argument('--set', nargs='*', default=[]); ap.add_argument('--versions', type=int, default=3000)
    ap.add_argument('--seeds', type=int, default=1); ap.add_argument('--first-seed', type=int, default=1); ap.add_argument('--jobs', type=int, default=14); ap.add_argument('--only', default='0/1'); ap.add_argument('--show')
    a = ap.parse_args(); C = json.load(open(a.cases)); k, m = map(int, a.only.split('/')); C = C[k::m]; J = []
    for x in a.set:
        name, _, v = x.partition(':'); J += [(c, name, dict(q.split('=') for q in v.split(',') if q), s, a.versions) for c in C for s in range(a.first_seed, a.first_seed+a.seeds)]
    old = [json.loads(l) for l in open(a.out)] if Path(a.out).exists() else []; have = {(r['case'], r['seed'], r['set']) for r in old}; J = [j for j in J if (j[0][1], j[3], j[1]) not in have]; random.Random(1).shuffle(J)
    if J:
        with Pool(a.jobs, load) as p, open(a.out, 'a') as f:
            for r in p.imap_unordered(run, J, chunksize=1): old.append(r); f.write(json.dumps(r)+'\n'); f.flush()
    show(old, a.show or (a.set[0].partition(':')[0] if a.set else old[0]['set']))
