"""Joint search: tie order of the conflict names and a few edits of the temporaries without conflict (and late names).

  python research/f1_damp/joint.py BODY [--seconds 180] [--jobs 4] [--maxedits 4] [--lam 1.0]

Asks which small change of the unallocated temporaries would let the body's name list reach the original layout for some
tie order. Edits: insert a 4- or 8-byte temporary at a place of the no-conflict list or of the late list, or drop one.
A lead for where the source spelling differs; only a compile decides.
"""
import argparse, random, sys, time
from pathlib import Path
from multiprocessing import Pool
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools')); sys.path.insert(0, str(ROOT/'research/stackslots')); sys.path.insert(0, str(ROOT/'research/f1_damp'))
import slots, whatif
from tiesearch import Problem

def build(P, edits):
    """edits: list of ('T'|'L', 'ins', index, size) or ('T'|'L', 'del', index) on the original lists."""
    tail, late = list(P.tail), list(P.late)
    marks = {'T': tail, 'L': late}
    ins = []
    for e in edits:
        lst = marks[e[0]]
        if e[1] == 'del':
            lst[e[2]] = None
    for n, e in enumerate(edits):
        if e[1] == 'ins':
            k = (50000+n, 0, e[3])
            P.m.rec[k] = dict(id=k[0], offset=0, size=e[3], usage=5, flags=0x11, block=0)
            ins.append((e[0], e[2], k))
    for which, idx, k in sorted(ins, key=lambda t: -t[1]):
        marks[which].insert(idx, k)
    return [x for x in late if x is not None], [x for x in tail if x is not None]

def worker(args):
    body, seed, seconds, maxedits, lam = args
    P = Problem(body)
    rng = random.Random(seed)
    free_T = [i for i, k in enumerate(P.tail) if k not in P.m.after and k[2] in (4, 8) and P.m.rec[k]['usage'] & 0xc0 != 0x80]
    free_L = [i for i, k in enumerate(P.late) if k not in P.m.after and k[2] in (4, 8) and P.m.rec[k]['usage'] & 0xc0 != 0x80]
    weights = [j-i for i, j in P.groups]
    def cost(C, edits):
        late, tail = build(P, edits)
        alloc = P.m.homes(late+C+tail)[0]
        d = whatif.distance(alloc, P.role)
        return (2*whatif.order_distance(alloc, P.role)+1 if d else 0)+lam*len(edits)
    C, edits = list(P.C), []
    cur = cost(C, edits)
    best = (cur, list(C), list(edits))
    found = []
    end = time.time()+seconds
    n = stale = 0
    while time.time() < end:
        C2, e2 = list(C), list(edits)
        t = rng.random()
        if t < 0.65:
            i, j = rng.choices(P.groups, weights)[0]
            a, b = rng.sample(range(i, j), 2)
            if rng.random() < 0.5: C2[a], C2[b] = C2[b], C2[a]
            else:
                v = C2.pop(a); C2.insert(b, v)
        elif t < 0.8 and e2:
            e2.pop(rng.randrange(len(e2)))
        elif t < 0.9 and e2:
            i = rng.randrange(len(e2)); e = e2[i]
            if e[1] == 'ins':
                e2[i] = (e[0], 'ins', max(0, e[2]+rng.choice((-3, -2, -1, 1, 2, 3))), e[3])
        elif len(e2) < maxedits:
            which = 'T' if rng.random() < 0.85 else 'L'
            if rng.random() < 0.5:
                e2.append((which, 'ins', rng.randrange(len(P.tail) if which == 'T' else len(P.late)), rng.choice((4, 8))))
            else:
                e2.append((which, 'del', rng.choice(free_T if which == 'T' else free_L)))
        else:
            continue
        d = cost(C2, e2); n += 1
        if d <= cur or rng.random() < 0.01:
            if d < cur: stale = 0
            C, edits, cur = C2, e2, d
        stale += 1
        if cur < best[0]: best = (cur, list(C), list(edits))
        if cur-lam*len(edits) == 0 and (tuple(sorted(edits))) not in [f[0] for f in found]:
            found.append((tuple(sorted(edits)), list(C)))
        if stale > 6000:
            if rng.random() < 0.5: C, edits = list(best[1]), list(best[2])
            else: C, edits = list(P.C), []
            for _ in range(rng.randrange(1, 20)):
                i, j = rng.choices(P.groups, weights)[0]
                a, b = rng.sample(range(i, j), 2)
                C[a], C[b] = C[b], C[a]
            cur = cost(C, edits); stale = 0
    return best, found, n

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('body')
    ap.add_argument('--seconds', type=float, default=180)
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--maxedits', type=int, default=4)
    ap.add_argument('--lam', type=float, default=1.0)
    ap.add_argument('--seed', type=int, default=1)
    a = ap.parse_args()
    P = Problem(a.body)
    def show(e):
        lst = P.tail if e[0] == 'T' else P.late
        near = lst[min(e[2], len(lst)-1)]
        return f"{e[0]} {e[1]} @{e[2]} (id {near[0]}/{near[2]})"+(f" size {e[3]}" if e[1] == 'ins' else '')
    with Pool(a.jobs) as pool:
        res = pool.map(worker, [(a.body, a.seed*100+i, a.seconds, a.maxedits, a.lam) for i in range(a.jobs)])
    for best, found, n in res:
        print('best cost', best[0], 'evals', n, 'edits', [show(e) for e in best[2]])
        for edits, C in found[:12]:
            print('   EXACT with', [show(e) for e in edits])
        if found:
            print('   tie order of first:', ' '.join(f"{P.role.get(k) or str(k[0])+'/'+str(k[2])}:{P.m.sav[2][k]}" for k in found[0][1]))

if __name__ == '__main__':
    main()
