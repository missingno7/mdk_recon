"""Is there any order of the equal-savings names for which this body's name list gives the original's homes?

  python research/f1_damp/tiesearch.py BODY [--seconds 120] [--jobs 4] [--edits]

The pre-sort list of the home sort is late names + conflict names (by savings; ties in an order set by the three rough
sorts) + names without conflict (by descending id). Declaration order only changes the tie order (and the place of the
address-taken locals). This search permutes the conflict names inside their tie groups directly and scores the replayed
layout (whatif.Model.homes) against the original's 51 visible roles. Zero reachable: the list is feasible and the printed
order is the target for the rough sorts. Not reachable: the temporaries themselves differ from the original's.
"""
import argparse, random, sys, time
from pathlib import Path
from multiprocessing import Pool
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools')); sys.path.insert(0, str(ROOT/'research/stackslots')); sys.path.insert(0, str(ROOT/'research/f1_damp'))
import slots, whatif

class Problem:
    def __init__(self, body):
        self.r, self.got, _ = slots.run(body)
        m = self.m = whatif.Model(self.r)
        self.role = whatif.roles(m, self.got)
        s2 = [whatif.K(n) for n in self.r['rough_sorted'][2]]
        sav = m.sav[2]
        self.C = [k for k in s2 if sav.get(k) is not None and not m.rflags[2].get(k, 0) & 256]
        self.tail = [k for k in s2 if k not in set(self.C)]
        self.groups = []
        i = 0
        while i < len(self.C):
            j = i
            while j < len(self.C) and sav[self.C[j]] == sav[self.C[i]]: j += 1
            if j-i > 1: self.groups.append((i, j))
            i = j
        self.late = list(m.late)

    def score(self, C, tail=None, late=None):
        alloc = self.m.homes((late or self.late)+C+(tail or self.tail))[0]
        d = whatif.distance(alloc, self.role)
        return (2*whatif.order_distance(alloc, self.role)+(d > 0) if d else 0), alloc

def worker(args):
    body, seed, seconds = args
    P = Problem(body)
    rng = random.Random(seed)
    C = list(P.C)
    cur = P.score(C)[0]
    best = (cur, list(C))
    end = time.time()+seconds
    n = stale = 0
    weights = [j-i for i, j in P.groups]
    while time.time() < end and best[0] > 0:
        i, j = rng.choices(P.groups, weights)[0]
        C2 = list(C)
        a, b = rng.sample(range(i, j), 2)
        if rng.random() < 0.5:
            C2[a], C2[b] = C2[b], C2[a]
        else:
            v = C2.pop(a); C2.insert(b, v)
        if rng.random() < 0.3:
            i, j = rng.choices(P.groups, weights)[0]
            a, b = rng.sample(range(i, j), 2)
            C2[a], C2[b] = C2[b], C2[a]
        d = P.score(C2)[0]; n += 1
        if d <= cur or rng.random() < 0.01:
            if d < cur: stale = 0
            C, cur = C2, d
        stale += 1
        if cur < best[0]: best = (cur, list(C))
        if stale > 4000:
            C = list(best[1]) if rng.random() < 0.5 else list(P.C)
            for _ in range(rng.randrange(1, 30)):
                i, j = rng.choices(P.groups, weights)[0]
                a, b = rng.sample(range(i, j), 2)
                C[a], C[b] = C[b], C[a]
            cur = P.score(C)[0]; stale = 0
    return best[0], best[1], n

def describe(P, C):
    lab = lambda k: P.role.get(k) or f"{k[0]}/{k[2]}"
    return ' '.join(f"{lab(k)}:{P.m.sav[2][k]}" for k in C)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('body')
    ap.add_argument('--seconds', type=float, default=120)
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--seed', type=int, default=1)
    a = ap.parse_args()
    P = Problem(a.body)
    print('names', len(P.late), len(P.C), len(P.tail), 'groups', [(j-i) for i, j in P.groups], 'start distance', P.score(P.C)[0])
    with Pool(a.jobs) as pool:
        res = pool.map(worker, [(a.body, a.seed*100+i, a.seconds) for i in range(a.jobs)])
    for d, C, n in sorted(res, key=lambda t: t[0]):
        print(d, 'evals', n)
        print('   ', describe(P, C))
        al = P.score(C)[1]
        wrong = sorted(((h, k) for k, h in P.role.items() if al.get(k, 0)-20 != whatif.HOME[h]), key=lambda t: -whatif.HOME[t[0]])
        print('    wrong:', ' '.join(f"{h}@{'-%x' % -(al.get(k, 0)-20)}" for h, k in wrong))

if __name__ == '__main__':
    main()
