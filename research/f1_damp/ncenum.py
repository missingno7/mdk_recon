"""Enumerate declaration places of the locals without conflict (before-space) and run a short tie search for each.

  python research/f1_damp/ncenum.py BODY [--seconds 6] [--set dxdy|dxdyoffs|block]

Prints the arrangements for which the original layout is reachable by some tie order (cost 0), else the best ones.
"""
import argparse, itertools, random, sys, time
from pathlib import Path
from multiprocessing import Pool
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools')); sys.path.insert(0, str(ROOT/'research/stackslots')); sys.path.insert(0, str(ROOT/'research/f1_damp'))
import slots, whatif
from declsearch import Decl

def run(args):
    body, func, blocks, seconds, seed = args
    P = Decl(body)
    rng = random.Random(seed)
    weights = [j-i for i, j in P.groups]
    tail = P.tail_of(func, blocks)
    def cost(C):
        alloc = P.m.homes(P.late+C+tail)[0]
        d = whatif.distance(alloc, P.role)
        return (2*whatif.order_distance(alloc, P.role)+1 if d else 0), alloc
    C = list(P.C); cur = cost(C)[0]; best = (cur, C)
    end = time.time()+seconds; stale = 0
    while time.time() < end and best[0] > 0:
        i, j = rng.choices(P.groups, weights)[0]
        C2 = list(C); a, b = rng.sample(range(i, j), 2)
        if rng.random() < 0.5: C2[a], C2[b] = C2[b], C2[a]
        else:
            v = C2.pop(a); C2.insert(b, v)
        d = cost(C2)[0]
        if d <= cur or rng.random() < 0.01:
            if d < cur: stale = 0
            C, cur = C2, d
        stale += 1
        if cur < best[0]: best = (cur, list(C))
        if stale > 2500:
            C = list(best[1])
            for _ in range(rng.randrange(1, 20)):
                i, j = rng.choices(P.groups, weights)[0]; a, b = rng.sample(range(i, j), 2); C[a], C[b] = C[b], C[a]
            cur = cost(C)[0]; stale = 0
    al = cost(best[1])[1]
    wrong = sorted(((h, k) for k, h in P.role.items() if al.get(k, 0)-20 != whatif.HOME[h]), key=lambda t: -whatif.HOME[t[0]])
    ties = ' '.join(f"{P.role.get(k) or str(k[0])+'/'+str(k[2])}:{P.m.sav[2][k]}" for k in best[1])
    return func, blocks, best[0], ' '.join(f"{h}@{'-%x' % -(al.get(k, 0)-20)}" for h, k in wrong), ties

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('body')
    ap.add_argument('--seconds', type=float, default=6)
    ap.add_argument('--set', default='dxdy')
    ap.add_argument('--jobs', type=int, default=4)
    a = ap.parse_args()
    P = Decl(a.body)
    nm = {i: P.name.get(i, f'#{i}') for i in P.nc}
    byname = {v: k for k, v in nm.items()}
    print('names', nm, 'blocks', P.start_block)
    costa, sinta = byname['costa'], byname['sinta']
    probe_block = P.native_block[byname['offs']]
    pos_block = P.native_block[byname['pos']]
    hidden = [i for i in P.start_block[pos_block] if nm[i].startswith('#')]          # dx, dy: no visible role
    probes = P.start_block[probe_block]
    jobs = []
    def blocks_with(probe_order, pos_members):
        b = {k: list(v) for k, v in P.start_block.items()}
        b[probe_block] = list(probe_order); b[pos_block] = list(pos_members)
        return b
    posm_all = P.start_block[pos_block]
    if a.set == 'block':
        for po in itertools.permutations(probes):
            for pm in itertools.permutations(posm_all):
                jobs.append((a.body, [costa, sinta], blocks_with(po, pm), a.seconds, 1))
    else:
        extra = hidden+([byname['offs']] if a.set == 'dxdyoffs' else [])
        rest_probes = [p for p in probes if p not in extra]
        posm = [p for p in posm_all if p not in extra]
        for f in itertools.permutations([costa, sinta]+extra):
            if f.index(costa) > f.index(sinta): continue
            for po in itertools.permutations(rest_probes):
                jobs.append((a.body, list(f), blocks_with(po, posm), a.seconds, 1))
    print(len(jobs), 'arrangements')
    with Pool(a.jobs) as pool:
        res = pool.map(run, jobs, chunksize=1)
    res.sort(key=lambda t: t[2])
    from collections import Counter
    print('cost histogram', sorted(Counter(r[2] for r in res).items()))
    for func, blocks, c, wrong, ties in res[:10]:
        print(c, 'function-level:', ','.join(nm[i] for i in func), '| blocks:', '; '.join(','.join(nm[i] for i in v) for k, v in sorted(blocks.items()) if v))
        print('    wrong:', wrong[:260])
        if c == 0: print('    ties:', ties)

if __name__ == '__main__':
    main()
