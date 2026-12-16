"""Sample natural forms of one function from a template.

  python tools/forms.py TU func_=VA FILE.c TEMPLATE.txt [--minutes 5] [--jobs 8] [--out DIR]

TEMPLATE.txt is the function body. `[[a||b||c]]` is a choice between texts (may be nested or empty; the C operator || needs a space in front, and `~~` separates too). `[[name=a||b]]` names a choice; `[[name?x||y]]` elsewhere follows it. `<<` and `>>` on their own lines
enclose declarations: their order and joining are sampled too. Good versions are kept and changed in a few places. FILE.c is a full copy of the file with the headers and externs the template needs.
The population lives on a torus: a version competes and mates only with its four neighbours, so several lines survive. When all instructions are right and only stack homes are
wrong, the score is the number of names out of order, not the number of shifted homes. Both together solved 28 of 43 benchmark runs, the global pool with the plain score 21
(research/search_bench). For functions where only homes differ try research/stackslots/order.py first: it computes the declaration order.
Prints the best choices and, when there are exact versions, how often each choice occurs among them: a choice that all exact versions share is evidence, one that varies is not.
"""
import argparse, bisect, collections, json, random, re, sys, time
from multiprocessing import Pool
from pathlib import Path
import bsearch as B

def parse(text, i=0, depth=0):
    """A sequence of strings and choices (name, kind, [sequence])."""
    seq, buf, alts = [], '', []
    while i < len(text):
        if text.startswith('[[', i):
            seq.append(buf); buf = ''
            m = re.compile(r'(\w+)([=?])(?!=)').match(text, i+2)
            j = m.end() if m else i+2
            a, i = parse(text, j, depth+1)
            seq.append((m[1] if m else None, m[2] if m else '=', a))
        elif depth and (text.startswith('~~', i) or text.startswith('||', i) and text[i-1] != ' '):
            seq.append(buf); buf = ''; alts.append(seq); seq = []; i += 2
        elif depth and text.startswith(']]', i):
            seq.append(buf); alts.append(seq)
            return alts, i+2
        else:
            buf += text[i]; i += 1
    return seq+[buf], i

def number(seq, c):
    out = []
    for x in seq:
        if isinstance(x, str):
            out.append(x)
        else:
            n, k, alts = x
            if n is None:
                c[0] += 1; n = f'c{c[0]}'
            out.append((n, k, [number(a, c) for a in alts]))
    return out

def render(seq, rng, pick, keep):
    out = ''
    for x in seq:
        if isinstance(x, str):
            out += x; continue
        n, k, alts = x
        if n not in pick:
            pick[n] = keep[n] if n in keep and rng.random() < KEEP else rng.randrange(len(alts))
        out += render(alts[pick[n] % len(alts)], rng, pick, keep)
    return out

def declarations(text, rng, pick, keep):
    """Order and joining of the declarations in each << >> block; a good order is kept or changed in one place."""
    count = [0]
    def one(m):
        items = []
        for l in re.split(r';', m[1]):
            l = l.strip()
            if l:
                q = re.match(r'((?:const |unsigned |signed |struct )*\w+)\s+(.*)$', l, re.S)
                items += [(q[1], p.strip()) for p in re.split(r',\s*(?![^()\[]*[)\]])', q[2])]
        key = f'decl{count[0]}'; count[0] += 1
        rows, old = None, keep.get(key)
        if old and sorted((t, n) for t, ns in old for n in ns) == sorted(items) and rng.random() < .85:
            rows = [(t, list(ns)) for t, ns in old]
            for _ in range(rng.choice((0, 0, 1, 1, 1, 2, 3)) if rows else 0):
                k = rng.random()
                if k < .4 and len(rows) > 1:
                    x = rows.pop(rng.randrange(len(rows))); rows.insert(rng.randint(0, len(rows)), x)
                elif k < .55 and len(rows) > 1:
                    a, b = rng.sample(range(len(rows)), 2); rows[a], rows[b] = rows[b], rows[a]
                elif k < .7:
                    rng.shuffle(rng.choice(rows)[1])
                elif k < .85:
                    many = [r for r in rows if len(r[1]) > 1]
                    if many:
                        r = rng.choice(many); n = r[1].pop(rng.randrange(len(r[1]))); rows.insert(rng.randint(0, len(rows)), (r[0], [n]))
                else:
                    r = rng.choice(rows); same = [q for q in rows if q is not r and q[0] == r[0]]
                    if same:
                        rng.choice(same)[1].extend(r[1]); rows.remove(r)
        if rows is None:
            g = {}
            for t, n in items:
                g.setdefault(t if rng.random() < .6 else (t, n), (t, []))[1].append(n)
            rows = list(g.values()); rng.shuffle(rows)
            for r in rows:
                rng.shuffle(r[1])
        pick[key] = rows
        return ''.join(f'    {t} {", ".join(ns)};\n' for t, ns in rows)
    return re.sub(r'(?ms)^\s*<<\s*\n(.*?)^\s*>>\s*\n', one, text)

SEQ, KEEP = None, .93
def home(text):
    m = re.search(r'(0x[0-9a-f]+|\d+)', text)
    return int(m[1], 0) if m else 0

def displaced(want, got):
    """Names out of order when every instruction is right and only stack homes differ, or None.

    One early name shifts every later home, and the plain score counts each of them. This counts the names that have to move: all names less the longest run that is in order."""
    (a, _), (b, _) = B.decode(want), B.decode(got)
    if len(a) != len(b) or any(p[1:3] != q[1:3] for p, q in zip(a, b)):
        return None
    to = collections.defaultdict(collections.Counter)
    for p, q in zip(a, b):
        if p[3] or q[3]:
            to[home(p[3])][home(q[3])] += 1
    seq = [c.most_common(1)[0][0] for _, c in sorted(to.items())]
    tails = []
    for x in seq:
        i = bisect.bisect_left(tails, x); tails[i:i+1] = [x]
    return len(seq)-len(tails)+sum(len(c)-1 for c in to.values())

def start(spec, template, slots=False):
    global SEQ
    if sys.platform == 'win32':
        import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)   # below normal
    B.start(spec)
    if slots:
        u = B.UNIT; plain = u.score
        def score(got, names=()):
            s = plain(got, names); k = None if not s[0] else displaced(u.want, got)
            return (s[0]+1000, *s[1:]) if s[0] and k is None else s if not s[0] else (4*k+1+sum(x != y for x, y in zip(u.want, got))/10000, *s[1:])
        u.score = score
    SEQ = number(parse(Path(template).read_text('latin1').replace('\r\n', '\n').strip()+'\n')[0], [0])

def job(item):
    seed, keeps, count = item
    rng, uniq = random.Random(seed), {}
    for _ in range(count):
        pick, keep = {}, rng.choice(keeps)
        t = declarations(render(SEQ, rng, pick, keep), rng, pick, keep).rstrip('\n')
        uniq.setdefault(t, pick)
    K, out = list(uniq), []
    for i in range(0, len(K), B.BATCH):
        part = K[i:i+B.BATCH]
        out += [(r[2], r[3], uniq[part[j]], part[j]) for j, r in B.compile_batch(part).items()]
    return len(K), sorted(out, key=lambda r: r[:2])[:25] if not any(r[0] == 0 for r in out) else [r for r in out if not r[0]]+sorted(out, key=lambda r: r[:2])[:10]

def breed(item):
    """Children for some cells of the torus: each takes every choice and every declaration block from one of its two parents, then the usual few changes."""
    seed, cells = item
    rng, K, owner = random.Random(seed), [], []
    for cell, a, b, count in cells:
        for _ in range(count):
            keep = {k: (a if k in a and (k not in b or rng.random() < .5) else b)[k] for k in {**a, **b}} if b else a
            pick = {}
            t = declarations(render(SEQ, rng, pick, keep), rng, pick, keep).rstrip('\n')
            K.append(t); owner.append((cell, pick))
    uniq = list(dict.fromkeys(K)); got = {}
    for i in range(0, len(uniq), B.BATCH):
        part = uniq[i:i+B.BATCH]
        got.update({part[j]: r for j, r in B.compile_batch(part).items()})
    return len(uniq), [(c, (got[t][2], got[t][3], p, t)) for t, (c, p) in zip(K, owner) if t in got]

class Torus:
    """Cellular population (after github.com/missingno7/revo): a state competes and mates only with the cells above, below, left and right of it."""
    def __init__(self, size, rng, tries=8):
        (self.w, self.h), self.rng, self.tries = size, rng, tries
        self.cells, self.queue = [None]*(self.w*self.h), []
    def pick(self, i):
        x, y, w, h = i % self.w, i//self.w, self.w, self.h
        hood = [self.cells[j] for j in (i, y*w+(x+1) % w, y*w+(x-1) % w, (y+1) % h*w+x, (y-1) % h*w+x) if self.cells[j]]
        return min(self.rng.choices(hood, k=2), key=lambda r: r[0])[2] if hood else {}
    def job(self, seed, count=240):
        out = []
        for _ in range(count//self.tries):
            if not self.queue:
                self.queue = self.rng.sample(range(len(self.cells)), len(self.cells))
            i = self.queue.pop()
            out.append((i, self.pick(i), self.pick(i) if self.rng.random() < .6 else None, self.tries))
        return seed, out
    def take(self, rows):
        for i, r in rows:
            if not self.cells[i] or r[0] <= self.cells[i][0]:
                self.cells[i] = r

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('tu'); ap.add_argument('target'); ap.add_argument('file'); ap.add_argument('template')
    ap.add_argument('--minutes', type=float, default=5); ap.add_argument('--jobs', type=int, default=8); ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--out'); ap.add_argument('--plain', action='store_true', help='plain score, also when only stack homes are wrong'); ap.add_argument('--grid', metavar='WxH', default='12x8', help='size of the torus; 0: one global pool')
    ap.add_argument('--versions', type=int, help='stop after this many versions (for comparisons)')
    ap.add_argument('--first', action='store_true', help='stop at the first exact version')
    ap.add_argument('--free', action='store_true', help='always sample evenly, do not follow the best choices')
    a = ap.parse_args()
    name, va = a.target.rsplit('=', 1); spec = (a.tu, a.file, name, int(va, 16))
    start(spec, a.template, not a.plain); u = B.UNIT
    names, text = {}, {}
    def walk(seq):
        for x in seq:
            if not isinstance(x, str):
                names.setdefault(x[0], len(x[2])); text.setdefault(x[0], [''.join(y if isinstance(y, str) else '..' for y in s).strip()[:60] for s in x[2]])
                for s in x[2]: walk(s)
    walk(SEQ)
    best, hits, n, seed, t0, pending, last = [], [], 0, a.seed*1000003, time.time(), [], time.time()
    per = {c: collections.defaultdict(lambda: 1 << 30) for c in names}
    torus = Torus([int(x) for x in a.grid.split('x')], random.Random(a.seed)) if a.grid != '0' and not a.free else None
    random.seed(a.seed); curve = []
    with Pool(a.jobs, start, (spec, a.template, not a.plain)) as pool:
        while time.time()-t0 < a.minutes*60 and not (a.versions and n >= a.versions):
            while len(pending) < a.jobs*2:
                keeps = [{}] if a.free or not best or random.random() < .4 else [r[2] for r in best[:60]]
                seed += 1
                pending.append(pool.apply_async(breed, (torus.job(seed),)) if torus else pool.apply_async(job, ((seed, keeps, 240),)))
            done = [p for p in pending if p.ready()]
            if not done:
                time.sleep(.05); continue
            pending = [p for p in pending if not p.ready()]
            for p in done:
                k, rows = p.get(); n += k
                if torus:
                    torus.take(rows); rows = sorted((r for _, r in rows), key=lambda r: r[:2])[:25]
                hits += [r for r in rows if not r[0]]; best += rows
                for r in rows:
                    for c, v in r[2].items():
                        if c in per: per[c][v] = min(per[c][v], r[0])
            seen, keep = set(), []
            for r in sorted(best, key=lambda r: r[:2]):
                k = json.dumps(sorted(r[2].items()))
                if k not in seen:
                    seen.add(k); keep.append(r)
            best = keep[:200]
            if best and (not curve or best[0][0] < curve[-1][1]):
                curve.append((n, best[0][0]))
            if len(hits) > 3000 or a.first and hits:
                break
        pool.terminate()
    print(f'{name}: {n} versions, best {best[0][0]} ({best[0][1]} bytes), {len(hits)} exact, {time.time()-t0:.0f}s, {len(names)} choices')
    print('  versions: score', ' '.join(f'{x}:{y:g}' for x, y in curve[-14:]))
    if hits:
        for c in names:
            q = collections.Counter(r[2].get(c) for r in hits)
            print('  exact', c, ' | '.join(f'{v}x {text[c][k] or "(empty)" if k is not None else "unused"}' for k, v in q.most_common()))
    else:
        for c in names:
            print('  best score per choice', c, ' | '.join(f'{v}: {text[c][k] or "(empty)"}' for k, v in sorted(per[c].items(), key=lambda x: x[1])))
    if a.out:
        out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
        rows = sorted(hits, key=lambda r: (r[3].count('\n'), len(r[3])))[:30] or best[:3]
        for i, r in enumerate(rows):
            (out/f'{"exact" if not r[0] else "best"}{i+1}.c').write_bytes(u.full(r[3]).encode('latin1'))

if __name__ == '__main__':
    main()
