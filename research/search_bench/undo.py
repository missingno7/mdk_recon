"""Can the edits of tools/bsearch.py take back one of their own wrong steps? On accepted functions, so the answer is known.

  python research/search_bench/undo.py [FUNCTIONS=40] [JOBS=8]      NO_UNDO=1 leaves out bsearch_undo.py"""
import json, os, random, sys
from multiprocessing import Pool
sys.path.insert(0, 'tools')

def one(j):
    tu, n, va = j; import bsearch as B
    if os.environ.get('NO_UNDO'): B.bsearch_undo.edits = lambda body: []
    try:
        B.start((tu, tu, n, va)); u = B.UNIT; b = u.src[u.h+len(u.head):u.b]; base = B.baseline(b)
        if not base or base[2]: return None
        K = list(B.children(b).items()); r = {}
        for i in range(0, len(K), B.BATCH): r.update({i+k: v for k, v in B.compile_batch([x for x, _ in K[i:i+B.BATCH]]).items()})
        worse = [i for i, v in r.items() if v[2]]; rng = random.Random(1); back = []
        for i in rng.sample(worse, min(12, len(worse))):
            L = list(B.children(K[i][0]).items()); ok = False
            if b in dict(L): ok = True
            for k in range(0, len(L), B.BATCH):
                if ok: break
                ok = any(v[2] == 0 for v in B.compile_batch([x for x, _ in L[k:k+B.BATCH]]).values())
            back.append((K[i][1], ok))
        return n, len(K), len(r), back, sum(v[2] == 0 for v in r.values())
    except Exception as e: return n, 0, 0, repr(e)[:100], 0

if __name__ == '__main__':
    R = json.load(open('recovery.json'))['tus']; J = sorted((t, n, int(x['va'], 16)) for t, e in R.items() if t.endswith('.c') and e.get('profile') == 'base' for n, x in e['functions'].items())
    random.Random(4).shuffle(J); out = [r for r in Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 8).imap_unordered(one, J[:int(sys.argv[1]) if len(sys.argv) > 1 else 40]) if r]
    bad = [r for r in out if isinstance(r[3], str)]; out = [r for r in out if not isinstance(r[3], str)]; B_ = [x for r in out for x in r[3]]; k, c = sum(r[1] for r in out), sum(r[2] for r in out)
    print(f'{len(out)} functions, {k} edits, {k-c} do not compile ({(k-c)/k:.1%}), {sum(r[4] for r in out)} keep the object; {sum(o for _, o in B_)} of {len(B_)} wrong steps can be taken back ({sum(o for _, o in B_)/len(B_):.1%})')
    d = {}
    for l, o in B_:
        if not o: d[l] = d.get(l, 0)+1
    print('no way back:', sorted(d.items(), key=lambda x: -x[1])[:14]); print('errors', bad[:4])
