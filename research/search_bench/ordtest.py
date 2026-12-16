"""Validate research/stackslots/order.py: scramble the declarations of accepted functions, trace once, compute the order, compile what it predicts.

  python research/search_bench/cases.py ; python research/search_bench/ordtest.py SCRAMBLES OUT.jsonl [CASE..]

'right': the scrambled version had every instruction right (only stack homes wrong). The method needs that, because the trace has to describe the original's code."""
import json, random, re, shutil, sys, time
from pathlib import Path
sys.path[:0] = ['tools', 'research/stackslots']
import bsearch as B, forms as F, order as O

def one(i, case, s):
    tu, pub, va, src, tpl = case[:5]; t = Path(tpl).read_text('latin1'); m = re.search(r'(?ms)^\s*<<\s*\n(.*?)^\s*>>\s*\n', t); va = int(va, 16)
    x = O.declarations('{\n'+m[1]+'}')[2]; B.start((tu, src, pub, va)); u = B.UNIT; rng = random.Random(1000*i+s); got = []; sc = u.score
    def keep(g, n=()): got.append(bytes(g)); return sc(g, n)
    for _ in range(50):
        rng.shuffle(x); b = (t[:m.start()]+''.join(f'    {a} {n};\n' for a, n in x)+t[m.end():]).strip('\n'); u.score = keep; r = B.compile_batch([b]).get(0); u.score = sc
        if r and r[2]: break
    else: return dict(case=i, name=pub, seed=s, trivial=True)
    d = Path('build/search_bench')/f'o{i}'; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True); (d/'a.c').write_bytes(u.full(b).encode('latin1')); t0 = time.time()
    out = dict(case=i, name=pub, seed=s, start=r[2], bytes=r[3], right=F.displaced(u.want, got[-1]) is not None)
    try: ok, n, R = O.solve((tu, str(d/'a.c'), pub, va, str(d/'t')), 8, 8, O.parameters(u.head), len(O.declarations(b)[2]))
    except (Exception, SystemExit) as e: return {**out, 'error': str(e)[-160:]}
    v = B.compile_batch([O.reorder(b, o) for _, o in R[:100]])
    return {**out, 'model': bool(ok[1]), 'wrong': int(ok[0]), 'reach': int(R[0][0]), 'orders': n, 'compiled': len(v), 'exact': sum(not q[2] for q in v.values()), 'best': min(q[2] for q in v.values()), 'secs': round(time.time()-t0)}

if __name__ == '__main__':
    C = json.load(open('build/search_bench/cases.json')); pick = [int(x) for x in sys.argv[3:]] or range(len(C))
    for s in range(int(sys.argv[1])):
        for i in pick:
            r = one(i, C[i], s); print(json.dumps(r), flush=True); open(sys.argv[2], 'a').write(json.dumps(r)+'\n')
