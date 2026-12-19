"""Before-space search: tie order of the conflict names and the declaration place of the address-taken / unsplit locals.

  python research/f1_damp/declsearch.py BODY [--seconds 120] [--jobs 4] [--late 0]

The names without conflict that are declared locals (sinta, costa, wall, dx, dy, the Point3D locals) sit in the
no-conflict list by descending id, so their place says where they are declared: among the function-level declarations
(end of the list, last declared first) or in their block. The search moves them, permutes equal-savings conflict names
and replays the home sort. An exact state names a declaration arrangement and the tie order the rough sorts must give.
"""
import argparse, random, sys, time
from pathlib import Path
from multiprocessing import Pool
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools')); sys.path.insert(0, str(ROOT/'research/stackslots')); sys.path.insert(0, str(ROOT/'research/f1_damp'))
import slots, whatif
from tiesearch import Problem

class Decl(Problem):
    def __init__(self, body, late=0):
        super().__init__(body)
        m = self.m
        syms = {k[0]: n['sym'] for k, n in m.rec.items() if n.get('sym') and n['sym'] < 100000}
        self.ids = sorted(syms)
        first_temp = min(k[0] for k in m.in0 if k[0] not in syms)
        nsplit = len([k for k in self.tail[:8] if k in set(m.splits)])
        self.head = self.tail[:nsplit]
        body_ = self.tail[nsplit:]
        self.groups_nc = {}
        for k in body_:
            if k[0] in syms: self.groups_nc.setdefault(k[0], []).append(k)
        # skeleton without declared names; home of a block = number of skeleton entries before its first member
        self.skel = [k for k in body_ if k[0] not in syms]
        # blocks: runs of consecutive symbol ids above the function level
        self.blockof = {}
        run = []
        for i in self.ids:
            if i < first_temp:
                self.blockof[i] = 'F'; continue
            if run and i == run[-1]+1: run.append(i)
            else: run = [i]
            self.blockof[i] = run[0]
        self.home = {}
        count = 0
        for k in body_:
            if k[0] in syms:
                b = self.blockof[k[0]]
                if b != 'F': self.home.setdefault(b, count)
            else: count += 1
        self.nc = sorted(self.groups_nc)                                   # declared ids without conflict
        self.start_func = [i for i in self.nc if self.blockof[i] == 'F']   # ascending id = declaration order
        self.start_block = {}
        for i in self.nc:
            if self.blockof[i] != 'F': self.start_block.setdefault(self.blockof[i], []).append(i)
        self.native_block = {i: self.blockof[i] for i in self.nc if self.blockof[i] != 'F'}
        self.name = {}
        for k, h in self.role.items():
            self.name.setdefault(k[0], h)
        if late > 0:
            for n in range(late):
                k = (60000+n, 0, 4); m.rec[k] = dict(id=k[0], offset=0, size=4, usage=0, flags=1, block=0)
                self.late.insert(0, k)
        elif late < 0:
            self.late = self.late[-late:]

    def tail_of(self, func, blocks):
        """func: function-level nc ids in declaration order. blocks: {block: [ids in declaration order]}."""
        out = list(self.head)
        inserts = sorted(((self.home[b], b) for b in blocks if blocks[b]), reverse=True)
        skel = list(self.skel)
        for pos, b in inserts:
            grp = [k for i in reversed(blocks[b]) for k in self.groups_nc[i]]
            skel[pos:pos] = grp
        out += skel
        out += [k for i in reversed(func) for k in self.groups_nc[i]]
        return out

    def cost(self, C, func, blocks):
        alloc = self.m.homes(self.late+C+self.tail_of(func, blocks))[0]
        d = whatif.distance(alloc, self.role)
        return (2*whatif.order_distance(alloc, self.role)+1 if d else 0), alloc

def worker(args):
    body, seed, seconds, late = args
    P = Decl(body, late)
    rng = random.Random(seed)
    weights = [j-i for i, j in P.groups]
    C, func, blocks = list(P.C), list(P.start_func), {b: list(v) for b, v in P.start_block.items()}
    cur = P.cost(C, func, blocks)[0]
    best = (cur, C, func, blocks)
    found = []
    end = time.time()+seconds
    n = stale = 0
    while time.time() < end:
        C2, f2, b2 = list(C), list(func), {b: list(v) for b, v in blocks.items()}
        t = rng.random()
        if t < 0.6:
            i, j = rng.choices(P.groups, weights)[0]
            a, b = rng.sample(range(i, j), 2)
            if rng.random() < 0.5: C2[a], C2[b] = C2[b], C2[a]
            else:
                v = C2.pop(a); C2.insert(b, v)
        elif t < 0.75 and len(f2) > 1:
            a, b = rng.sample(range(len(f2)), 2)
            f2[a], f2[b] = f2[b], f2[a]
        elif t < 0.9:
            v = rng.choice(list(P.native_block))
            nb = P.native_block[v]
            if v in f2:
                f2.remove(v); b2.setdefault(nb, []).insert(rng.randrange(len(b2.get(nb, []))+1), v)
            else:
                b2[nb].remove(v); f2.insert(rng.randrange(len(f2)+1), v)
        else:
            cands = [b for b, v in b2.items() if len(v) > 1]
            if not cands: continue
            b = rng.choice(cands); x, y = rng.sample(range(len(b2[b])), 2)
            b2[b][x], b2[b][y] = b2[b][y], b2[b][x]
        d = P.cost(C2, f2, b2)[0]; n += 1
        if d <= cur or rng.random() < 0.01:
            if d < cur: stale = 0
            C, func, blocks, cur = C2, f2, b2, d
        stale += 1
        if cur < best[0]: best = (cur, list(C), list(func), {b: list(v) for b, v in blocks.items()})
        if cur == 0:
            key = (tuple(func), tuple(sorted((b, tuple(v)) for b, v in blocks.items())))
            if key not in [f[0] for f in found]: found.append((key, list(C)))
            # leave the exact state to look for another one
            stale = 10**9
        if stale > 6000:
            C, func, blocks = list(P.C), list(P.start_func), {b: list(v) for b, v in P.start_block.items()}
            if rng.random() < 0.5 and best[0] > 0: C, func, blocks = list(best[1]), list(best[2]), {b: list(v) for b, v in best[3].items()}
            for _ in range(rng.randrange(1, 25)):
                i, j = rng.choices(P.groups, weights)[0]
                a, b = rng.sample(range(i, j), 2)
                C[a], C[b] = C[b], C[a]
            cur = P.cost(C, func, blocks)[0]; stale = 0
    nm = lambda i: P.name.get(i, f'#{i}')
    def fmt(func, blocks):
        return 'function-level: '+','.join(nm(i) for i in func)+' | blocks: '+'; '.join(','.join(nm(i) for i in v) for b, v in sorted(blocks.items()) if v)
    lab = lambda k: P.role.get(k) or f"{k[0]}/{k[2]}"
    al = P.cost(best[1], best[2], best[3])[1]
    wrong = sorted(((h, k) for k, h in P.role.items() if al.get(k, 0)-20 != whatif.HOME[h]), key=lambda t: -whatif.HOME[t[0]])
    wr = ' '.join(f"{h}@{'-%x' % -(al.get(k, 0)-20)}" for h, k in wrong)
    return (best[0], fmt(best[2], best[3])+' || wrong: '+wr, n,
            [(fmt(list(k[0]), dict(k[1])), ' '.join(f"{lab(x)}:{P.m.sav[2][x]}" for x in C)) for k, C in found])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('body')
    ap.add_argument('--seconds', type=float, default=120)
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--late', type=int, default=0, help='late names added (+) or dropped (-) at the front')
    ap.add_argument('--seed', type=int, default=1)
    a = ap.parse_args()
    P = Decl(a.body, a.late)
    nm = lambda i: P.name.get(i, f'#{i}')
    print('declared without conflict:', [(nm(i), P.blockof[i]) for i in P.nc], 'start cost', P.cost(P.C, P.start_func, P.start_block)[0])
    with Pool(a.jobs) as pool:
        res = pool.map(worker, [(a.body, a.seed*100+i, a.seconds, a.late) for i in range(a.jobs)])
    for cost, state, n, found in res:
        print('best', cost, 'evals', n, state)
        for st, C in found[:6]:
            print('   EXACT:', st)
            print('      ties:', C)

if __name__ == '__main__':
    main()
