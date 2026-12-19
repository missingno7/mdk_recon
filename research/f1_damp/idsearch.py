"""Search declaration positions of the scalars of a traced body in the allocator replay (no compiles).

  python research/f1_damp/idsearch.py BODY [--seconds 120] [--jobs 4] [--keep-ps1] [--seed N]

State: order of the function-level scalars, plus for each block-level scalar whether it sits at its own block or among the
function-level ones. Each state is scored by whatif.Model.layout_ids (validated against real traces): number of the
original's 51 visible roles that get another home. Prints the best states as declaration orders; only a compile proves one.
"""
import argparse, random, sys, time, json
from pathlib import Path
from multiprocessing import Pool
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools')); sys.path.insert(0, str(ROOT/'research/stackslots')); sys.path.insert(0, str(ROOT/'research/f1_damp'))
import slots, whatif

PS1 = 'costa sinta oldx oldy target_vup tvpnz movedflags newvpn speed onfloor ucontrol sfx sfx2 sfx3 hitflags'.split()
PARENT = {'recX': 'oldx', 'recY': 'oldy', 'fine_lastd': 'lastd', 'fine_d': 'd', 'negrate': 'rate', 'speed': 'rate', 'step': 'rate'}

class Problem:
    def __init__(self, body):
        self.r, self.got, _ = slots.run(body)
        m = self.m = whatif.Model(self.r)
        self.role = whatif.roles(m, self.got)
        byrole = {h: k for k, h in self.role.items()}
        self.parents = {}
        split_ids = {k[0] for k in m.splits}
        for k in m.splits:
            h = self.role.get(k)
            p = byrole.get(PARENT.get(h))
            if p is None or p[0] in split_ids:
                raise SystemExit(f'no parent for split {k} role {h}')
            self.parents[k[0]] = p[0]
        # declared scalars: one entry, a symbol, 4 or 8 bytes
        syms = {}
        for k, n in m.rec.items():
            if n.get('sym') and n['sym'] < 100000: syms.setdefault(k[0], []).append(k)
        in0ids = [k[0] for k in m.in0]
        self.scalars = sorted(i for i, ks in syms.items() if in0ids.count(i) == 1 and max(k[2] for k in ks) <= 8)
        ids = sorted(set(in0ids))
        self.first_temp = min(i for i in ids if i not in syms)            # ids below are function-level declarations
        self.func = [i for i in self.scalars if i < self.first_temp]
        self.block = [i for i in self.scalars if i > self.first_temp]
        self.fixed_func = [i for i in sorted(syms) if i < self.first_temp and i not in self.scalars]
        self.name = {}
        for k, h in self.role.items():
            if k[0] in syms: self.name[k[0]] = h
        self.base = whatif.distance(m.layout_ids({}, self.parents)[0], self.role)

    def score(self, order, inside):
        """order: function-level scalars in declaration order (may include block scalars), inside: block scalars left at home."""
        newid = {v: 1+(i+1)/(len(order)+2) for i, v in enumerate(order)}     # all between 1 and 2: below every other id, in order
        alloc = self.m.layout_ids(newid, self.parents)[0]
        return whatif.distance(alloc, self.role), alloc

def worker(args):
    body, seed, seconds, keep = args
    P = Problem(body)
    rng = random.Random(seed)
    best = (10**9, None, None)
    end = time.time()+seconds
    n = 0
    def start():
        order = list(P.func); out = []
        if not keep: rng.shuffle(order)
        return order, set()
    order, moved = start()
    cur = P.score(order, moved)[0]
    stale = 0
    while time.time() < end:
        o2, m2 = list(order), set(moved)
        t = rng.random()
        if t < 0.5 and len(o2) > 1:
            i, j = rng.sample(range(len(o2)), 2)
            if keep and P.name.get(o2[i]) in PS1 and P.name.get(o2[j]) in PS1: continue
            o2[i], o2[j] = o2[j], o2[i]
        elif t < 0.8 and len(o2) > 1:
            i = rng.randrange(len(o2)); v = o2[i]
            if keep and P.name.get(v) in PS1: continue
            o2.pop(i); o2.insert(rng.randrange(len(o2)+1), v)
        else:
            if not P.block: continue
            v = rng.choice(P.block)
            if v in m2: m2.discard(v); o2.remove(v)
            else: m2.add(v); o2.insert(rng.randrange(len(o2)+1), v)
        d = P.score(o2, m2)[0]; n += 1
        if d <= cur or rng.random() < 0.02:
            if d < cur: stale = 0
            order, moved, cur = o2, m2, d
        stale += 1
        if cur < best[0]:
            best = (cur, list(order), set(moved))
        if stale > 3000:
            order, moved = start(); cur = P.score(order, moved)[0]; stale = 0
    return best[0], [P.name.get(v, f'#{v}') for v in best[1]], sorted(P.name.get(v, f'#{v}') for v in best[2]), n, best[1]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('body')
    ap.add_argument('--seconds', type=float, default=120)
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--keep-ps1', action='store_true', help='PS1 variables keep their order; only the others move')
    ap.add_argument('--seed', type=int, default=1)
    a = ap.parse_args()
    P = Problem(a.body)
    print('base distance', P.base, 'function-level', [P.name.get(v, f'#{v}') for v in P.func], 'block', [P.name.get(v, f'#{v}') for v in P.block],
          'parents', P.parents)
    with Pool(a.jobs) as pool:
        res = pool.map(worker, [(a.body, a.seed*100+i, a.seconds, a.keep_ps1) for i in range(a.jobs)])
    for d, names, moved, n, ids in sorted(res, key=lambda t: t[0]):
        print(d, 'evals', n, 'order', ','.join(names), 'moved in', moved)

if __name__ == '__main__':
    main()
