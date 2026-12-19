"""Phase scan in before-space: how many late names and how many unallocated conflict names would the body need
for the original layout to be reachable by some tie order?

  python research/f1_damp/phase.py BODY [--seconds 10] [--range 4] [--tseg]

dL: 4-byte late names added (+) or dropped (-) at the front. dS: unallocated 4-byte conflict names added at the end
of the conflict list (+) or dropped from the savings 2/3 groups (-); this shifts the whole no-conflict list.
Each cell: best cost of a short tie search (0 = original layout reachable).
"""
import argparse, random, sys, time, itertools
from pathlib import Path
from multiprocessing import Pool
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools')); sys.path.insert(0, str(ROOT/'research/stackslots')); sys.path.insert(0, str(ROOT/'research/f1_damp'))
import slots, whatif
from tiesearch import Problem

def setup(body, dL, dS, tins=()):
    P = Problem(body)
    m = P.m
    if dL > 0:
        for n in range(dL):
            k = (60000+n, 0, 4); m.rec[k] = dict(id=k[0], offset=0, size=4, usage=0, flags=1, block=0); P.late.insert(0, k)
    elif dL < 0:
        P.late = P.late[-dL:]
    if dS > 0:
        for n in range(dS):
            k = (61000+n, 0, 4); m.rec[k] = dict(id=k[0], offset=0, size=4, usage=6, flags=0x89, block=65535)
            m.sav[2][k] = 1; P.C.append(k)
    elif dS < 0:
        drop = [k for k in reversed(P.C) if k not in m.after and k[2] == 4 and m.sav[2][k] <= 3][:-dS]
        P.C = [k for k in P.C if k not in drop]
    for n, (idx, size) in enumerate(tins):                      # idx: position in the no-conflict list; size 0 = delete
        if size:
            k = (62000+n, 0, size); m.rec[k] = dict(id=k[0], offset=0, size=size, usage=5, flags=0x11, block=0)
            P.tail.insert(idx, k)
        else:
            j = next(j for j in range(idx, len(P.tail)) if P.tail[j] not in m.after and P.tail[j][2] == 4 and m.rec[P.tail[j]]['usage'] & 0xc0 != 0x80)
            P.tail.pop(j)
    sav = m.sav[2]
    P.groups = []
    i = 0
    while i < len(P.C):
        j = i
        while j < len(P.C) and sav[P.C[j]] == sav[P.C[i]]: j += 1
        if j-i > 1: P.groups.append((i, j))
        i = j
    return P

def run(args):
    body, dL, dS, tins, seconds, seed = args
    P = setup(body, dL, dS, tins)
    rng = random.Random(seed)
    weights = [j-i for i, j in P.groups]
    C = list(P.C); cur = P.score(C)[0]; best = (cur, C)
    end = time.time()+seconds; stale = 0
    while time.time() < end and best[0] > 0:
        i, j = rng.choices(P.groups, weights)[0]
        C2 = list(C); a, b = rng.sample(range(i, j), 2)
        if rng.random() < 0.5: C2[a], C2[b] = C2[b], C2[a]
        else:
            v = C2.pop(a); C2.insert(b, v)
        d = P.score(C2)[0]
        if d <= cur or rng.random() < 0.01:
            if d < cur: stale = 0
            C, cur = C2, d
        stale += 1
        if cur < best[0]: best = (cur, list(C))
        if stale > 2500:
            C = list(best[1])
            for _ in range(rng.randrange(1, 20)):
                i, j = rng.choices(P.groups, weights)[0]; a, b = rng.sample(range(i, j), 2); C[a], C[b] = C[b], C[a]
            cur = P.score(C)[0]; stale = 0
    al = P.score(best[1])[1]
    wrong = sorted(((h, k) for k, h in P.role.items() if al.get(k, 0)-20 != whatif.HOME[h]), key=lambda t: -whatif.HOME[t[0]])
    ties = ' '.join(f"{P.role.get(k) or str(k[0])+'/'+str(k[2])}:{P.m.sav[2][k]}" for k in best[1])
    return dL, dS, tins, best[0], ' '.join(f"{h}@{'-%x' % -(al.get(k, 0)-20)}" for h, k in wrong), ties

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('body')
    ap.add_argument('--seconds', type=float, default=10)
    ap.add_argument('--range', type=int, default=4)
    ap.add_argument('--jobs', type=int, default=4)
    a = ap.parse_args()
    R = range(-a.range, a.range+1)
    jobs = [(a.body, dL, dS, (), a.seconds, 3) for dL in R for dS in R]
    with Pool(a.jobs) as pool:
        res = pool.map(run, jobs, chunksize=1)
    grid = {(dL, dS): c for dL, dS, _, c, _, _ in res}
    print('rows dL (late), columns dS (shift of the no-conflict list)', list(R))
    for dL in R:
        print(f'{dL:3d} ', ' '.join(f'{grid[(dL, dS)]:3d}' for dS in R))
    for dL, dS, _, c, wrong, ties in sorted(res, key=lambda t: t[3])[:6]:
        print(dL, dS, 'cost', c, 'wrong:', wrong[:300])
        if c == 0: print('   ties:', ties)

if __name__ == '__main__':
    main()
