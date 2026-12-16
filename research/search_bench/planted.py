"""Benchmark with known answers for structure and order together.

  python research/search_bench/planted.py [CHOICES 12] [SEED 1]     writes build/search_bench/planted_CHOICES_SEED.json

An accepted function becomes a template: at up to CHOICES places the accepted text stands between other spellings that compile and give other code (edits of tools/bsearch.py), and the declarations lose their
order. The accepted text is one answer, so the template can be solved, and tests can start a known number of steps away from it."""
import difflib, json, random, re, sys
from multiprocessing import Pool
from pathlib import Path
sys.path[:0] = ['tools', 'research/stackslots']

def make(args):
    try: return build(args)
    except Exception as e: return (args[0][1], 'error '+repr(e)[:120])

def build(args):
    case, want, seed = args; tu, pub, va = case[:3]
    import bsearch as B, forms as F, order as O, ctypes
    ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)
    rng = random.Random(f'{pub}{seed}')
    try:
        B.start((tu, tu, pub, int(va, 16))); u = B.UNIT; body = u.src[u.h+len(u.head):u.b]
        if (B.baseline(body) or (0, 0, 1))[2]: return None                               # the batch does not reproduce this one
        lines = body.split('\n'); a, b, d = O.declarations(body); lo, hi = body.count('\n', 0, a), body.count('\n', 0, b)
        if len(d) < 5 or body[a-1] != '\n' or body[b-1] != '\n': return None
        kids = [(t, l) for t, l in B.children(body).items() if 'declar' not in l]; rng.shuffle(kids); kids = kids[:900]; got = {}
        for i in range(0, len(kids), B.BATCH): part = kids[i:i+B.BATCH]; got.update({part[j][0]: v for j, v in B.compile_batch([t for t, _ in part]).items()})
        sites = {}
        for t, l in kids:
            if t not in got or not got[t][2]: continue
            new = t.split('\n'); ops = [o for o in difflib.SequenceMatcher(None, lines, new, autojunk=False).get_opcodes() if o[0] != 'equal']
            if len(ops) > 2 or any(o[1] < hi for o in ops): continue
            key = tuple((o[1], o[2]) for o in ops); alt = tuple('\n'.join(new[o[3]:o[4]])+('\n' if o[4] > o[3] else '') for o in ops)
            if any('||' in x and re.search(r'[^ ]\|\||\|\|[^ ]', x) or '[[' in x for x in alt): continue
            objs = sites.setdefault(key, {}); objs.setdefault(got[t][0], (alt, l))
    except Exception as e: return (pub, repr(e)[:100])
    keys = sorted(sites); rng.shuffle(keys); use = []
    for k in keys:
        if len(use) < want and all(r < x or y < l or (l == r and x == y and l != x) for l, r in k for q in use for x, y in q): use.append(k)
    if len(use) < min(want, 6): return None
    out, put, answer = [], {}, {}
    for n, k in enumerate(use):
        own = tuple('\n'.join(lines[l:r])+('\n' if r > l else '') for l, r in k); alts = [own]+[x for x, _ in rng.sample(list(sites[k].values()), min(len(sites[k]), rng.choice((1, 2, 2, 3))))]
        order = list(range(len(alts))); rng.shuffle(order); answer[f'p{n}'] = order.index(0)
        for j, (l, r) in enumerate(k): put[l, r] = f'[[p{n}{"?" if j else "="}'+'~~'.join(alts[o][j] for o in order)+']]'
    i = hi
    while i < len(lines):
        ins = next((v for (l, r), v in put.items() if l == r == i), None)
        if ins: out.append(ins)
        rep = next(((r, v) for (l, r), v in put.items() if l == i < r), None)
        if rep: out.append(rep[1]); i = rep[0]
        else: out.append(lines[i]+('\n' if i+1 < len(lines) else '')); i += 1
    mixed = d[:]; rng.shuffle(mixed)
    text = '\n'.join(lines[:lo])+'\n<<\n'+''.join(f'    {t} {n};\n' for t, n in mixed)+'>>\n'+''.join(out)
    f = Path('build/search_bench')/f'pl_{va}_{want}_{seed}.txt'; f.write_bytes(text.encode('latin1'))
    names = [re.search(r'[A-Za-z_]\w*', n)[0] for _, n in d]
    try: T = F.Template(text); t, _, _ = T.express({**answer, **{(1 if False else str(1), n): i for i, n in enumerate(names)}}, rng); r = B.compile_batch([t]).get(0)
    except Exception as e: return (pub, 'template '+repr(e)[:100])
    if not r or r[2]: return (pub, f'the answer scores {r and r[2]}')
    return [tu, pub, va, tu, str(f).replace('\\', '/'), len(names), u.size, answer, names]

if __name__ == '__main__':
    want, seed = int((sys.argv+['12'])[1]) if len(sys.argv) > 1 else 12, int(sys.argv[2]) if len(sys.argv) > 2 else 1; J = []
    size = {f['va']: f['size'] for f in json.load(open('config/functions.json'))['functions']}
    for tu, r in json.load(open('recovery.json'))['tus'].items():
        if tu.endswith('.c'):
            for pub, va in re.findall(r'"([\w]+_)": \{[^{}]*?"va": "(\w+)"', json.dumps(r)):
                if 250 <= size.get(va, 0) <= (1300 if want <= 12 else 1600): J.append(((tu, pub, va), want, seed))
    random.Random(seed).shuffle(J); out = []
    with Pool(12) as p:
        for r in p.imap_unordered(make, J[:260]):
            if isinstance(r, list): out.append(r)
            elif r: print('left out', *r)
    out.sort(key=lambda c: c[2]); json.dump(out, open(f'build/search_bench/planted_{want}_{seed}.json', 'w')); print(len(out), 'cases')
    for c in out: print(*c[1:3], c[5], 'names', c[6], 'bytes', len(c[7]), 'choices')
