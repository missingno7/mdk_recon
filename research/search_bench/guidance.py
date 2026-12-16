"""How often does a fitness see that one wrong step was undone? No evolution involved.

  python research/search_bench/guidance.py CASES.json [PER_CASE 40]

From the known answer, 1 to 10 random wrong steps are made (other alternatives, moved names). Then one of them is undone. 'sees': better score. 'misled': worse score. A blind search has 50/50 between them."""
import collections, json, random, sys
from multiprocessing import Pool
sys.path[:0] = ['tools']

def one(args):
    c, per = args; import bsearch as B, forms as F, ctypes
    ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)
    tu, pub, va, src, tpl, _, _, answer, names = c; B.start((tu, src, pub, int(va, 16))); u = B.UNIT; T = F.Template(open(tpl, encoding='latin1').read()); rng = random.Random(pub); J = []
    right = {**answer, **{('1', n): float(i) for i, n in enumerate(names)}}
    for _ in range(per):
        g = dict(right); d = rng.randint(1, 10); wrong = rng.sample(sorted(answer), min(len(answer), rng.randint(0, d))); moved = rng.sample(names, min(len(names), d-len(wrong)))
        for k in wrong: g[k] = (g[k]+rng.randrange(1, T.size[k])) % T.size[k]
        for n in moved: g['1', n] = rng.uniform(-1, len(names))
        for kind, pool in (('choice', wrong), ('order', moved)):
            if pool:
                k = rng.choice(pool); k = k if kind == 'choice' else ('1', k); h = {**g, k: right[k]}; J.append((kind, d, T.express(g, rng)[0], T.express(h, rng)[0]))
    texts = list(dict.fromkeys(t for j in J for t in j[2:])); R = {}
    for i in range(0, len(texts), B.BATCH): part = texts[i:i+B.BATCH]; R.update({part[j]: v for j, v in B.compile_batch(part, True).items()})
    out = []
    def fits(t):
        got = B.CODE[R[t][0]]; s = u.score(got); k = F.displaced(u.want, got); c, o = F.grade(u.want, got); c2, o2 = F.grade(u.want, got, False); e = s[1]/10000
        f = dict(bytes=s[1], plain=s[0], slots=s[0]+1000 if k is None else 4*k+1+e, noregs=4*c2+2*o2+.5+e, half=4*c+o+.5+e, grade=4*c+2*o+.5+e, same=4*c+4*o+.5+e, double=4*c+8*o+.5+e, noorder=4*c+.5+e, lexi=1000*c+o+.5)
        return f if s[0] else dict.fromkeys(f, 0)                     # exact is 0 in every kind
    for kind, d, a, b in J:
        if a in R and b in R and R[a][0] != R[b][0]: out.append((kind, d, fits(a), fits(b)))
    return out

if __name__ == '__main__':
    C = json.load(open(sys.argv[1])); last = []; per = int((sys.argv+['40'])[2]) if len(sys.argv) > 2 else 40; N = collections.Counter()
    with Pool(12) as p:
        for out in p.imap_unordered(one, [(c, per) for c in C]):
            last = out or last
            for kind, d, a, b in out:
                for f in a:
                    s = 'sees' if b[f] < a[f] else 'misled' if b[f] > a[f] else 'flat'; N[kind, 'all', f, s] += 1; N[kind, 'near' if d <= 3 else 'mid' if d <= 6 else 'far', f, s] += 1
    for kind in ('choice', 'order'):
        for w in ('all', 'near', 'mid', 'far'):
            t = sum(N[kind, w, 'plain', s] for s in ('sees', 'flat', 'misled')); print(f'{kind} {w} ({t} pairs)')
            for f in last[0][2]:
                q = [N[kind, w, f, s] for s in ('sees', 'flat', 'misled')]; m = sum(q) or 1; print(f'   {f:7} sees {q[0]/m:.3f} flat {q[1]/m:.3f} misled {q[2]/m:.3f}')
