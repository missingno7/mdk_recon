"""Sample natural forms of one function from a template.

  python tools/forms.py TU func_=VA FILE.c TEMPLATE.txt [--minutes 5] [--jobs 8] [--out DIR]

TEMPLATE.txt is the function body. `[[a||b||c]]` is a choice between texts (may be nested or empty; the C operator || needs a space in front, and `~~` separates too). `[[name=a||b]]` names a choice; `[[name?x||y]]` elsewhere follows it. `<<` and `>>` on their
own lines enclose declarations: their order is sampled too. FILE.c is a full copy of the file with the headers and externs the template needs.

A version is a genome: one number per choice and one sort key per declared name. The keys stay when a choice adds or removes a name, so a change of structure does not scramble the order. The population lives on a
torus and a cell mates and competes only with its neighbours. Fitness: differing instructions first, then the names that are out of order in the stack frame (grade()). No text is compiled twice.
Every part is tested alone in tools/test_forms.py and measured in research/search_bench: an evolutionary search still finds things when a part of it is broken, so "it found something" proves nothing.
For functions where only stack homes differ try research/stackslots/order.py first: it computes the declaration order.
Prints the best choices and, when there are exact versions, how often each choice occurs among them: a choice that all exact versions share is evidence, one that varies is not.
"""
import argparse, bisect, collections, difflib, random, re, sys, time
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path
import bsearch as B

# ---------------------------------------------------------------- template
def parse(text, i=0, depth=0):
    """A sequence of strings and choices (name, kind, [sequence])."""
    seq, buf, alts, index = [], '', [], 0                             # index: open [ of C code, so that x[y[i]] does not end a choice
    while i < len(text):
        if text.startswith('[[', i):
            seq.append(buf); buf = ''
            m = re.compile(r'(\w+)([=?])(?!=)').match(text, i+2)
            j = m.end() if m else i+2
            a, i = parse(text, j, depth+1)
            seq.append((m[1] if m else None, m[2] if m else '=', a))
        elif depth and (text.startswith('~~', i) or text.startswith('||', i) and text[i-1] != ' '):
            seq.append(buf); buf = ''; alts.append(seq); seq = []; i += 2
        elif depth and not index and text.startswith(']]', i):
            seq.append(buf); alts.append(seq)
            return alts, i+2
        else:
            index += (text[i] == '[')-(text[i] == ']' and index > 0)
            buf += text[i]; i += 1
    if depth:
        raise ValueError('a choice [[ is not closed')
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

@lru_cache(maxsize=None)
def items(block):
    """[(type, declarator, name)] of the declarations in one block."""
    out, depth, at, part = [], 0, 0, []
    for i, ch in enumerate(block):
        depth += ch in '({['; depth -= ch in ')}]'
        if ch in ',;' and not depth:
            part.append(block[at:i].strip()); at = i+1
            if ch == ';':
                m = re.match(r'((?:const |unsigned |signed )*(?:struct\s*\w*\s*\{.*\}|(?:struct )?\w+))(?:\s+|(?=[*(]))([*(\s]*[A-Za-z_].*)$', part[0], re.S)
                if part[0]:
                    if not m: raise ValueError('not a declaration: '+part[0])
                    out += [(m[1], d, re.search(r'[A-Za-z_]\w*', d)[0]) for d in (m[2], *part[1:])]
                part = []
    if block[at:].strip(): raise ValueError('no ; after '+block[at:].strip())
    return out

class Template:
    def __init__(self, text):
        n = [0]
        if re.search(r'(?m)(?:\]\]|~~|\|\||[=?])[ \t]*<<[ \t]*\r?$', text):
            raise ValueError('<< must stand on its own line')
        def mark(m): n[0] += 1; return f'<<{n[0]}\n'
        self.seq = number(parse(re.sub(r'(?m)^[ \t]*<<[ \t]*\n', mark, text.replace('\r\n', '\n').strip()+'\n'))[0], [0])
        self.size, self.text, follow = {}, {}, []
        def walk(seq):
            for x in seq:
                if not isinstance(x, str):
                    if x[1] == '?': follow.append((x[0], len(x[2])))
                    elif self.size.setdefault(x[0], len(x[2])) != len(x[2]): raise ValueError(f'choice {x[0]} is defined twice with different numbers of alternatives')
                    if x[1] == '=': self.text.setdefault(x[0], [''.join(y if isinstance(y, str) else '..' for y in s).strip()[:60] for s in x[2]])
                    for s in x[2]: walk(s)
        walk(self.seq)
        for k, c in follow:
            if self.size.get(k) != c: raise ValueError(f'[[{k}?..]] has {c} alternatives, its choice has {self.size.get(k)}')

    def express(self, g, rng):
        """(text, choices in use, [names per declaration block]). Names without a sort key get one: that of the same name in another block, else a random one, often near names of the same type."""
        used, blocks = set(), []
        def render(seq):
            out = []
            for x in seq:
                if isinstance(x, str): out.append(x)
                else: used.add(x[0]); out.append(render(x[2][g[x[0]]]))
            return ''.join(out)
        def one(m):
            it, b = items(m[2]), m[1]
            near = {}
            for t, d, n in it:
                if (b, n) not in g:
                    other = [g[k] for k in g if isinstance(k, tuple) and k[1] == n]
                    if t not in near: near[t] = rng.random()
                    g[b, n] = other[0] if other else near[t]+rng.random()/50 if rng.random() < .6 else rng.random()
            it = sorted(it, key=lambda x: g[b, x[2]]); blocks.append([(b, n) for _, _, n in it]); rows = []
            for t, d, n in it:
                if rows and rows[-1][0] == t and '=' not in d+rows[-1][1][-1]: rows[-1][1].append(d)
                else: rows.append((t, [d]))
            return ''.join(f'    {t} {", ".join(ds)};\n' for t, ds in rows)
        text = re.sub(r'(?ms)^<<(\d+)\n(.*?)^[ \t]*>>[ \t]*\n', one, render(self.seq)).rstrip('\n')
        return text, used, blocks

# ---------------------------------------------------------------- fitness
def home(text):
    m = re.search(r'(0x[0-9a-f]+|\d+)', text)
    return int(m[1], 0) if m else 0

def out_of_order(pairs):
    """pairs: {(home in the original, home here): uses}. The names that have to move: all names less the longest run that is in order. One early name shifts every later home; counting homes counts it many times."""
    to = collections.defaultdict(collections.Counter)
    for (p, q), n in pairs.items(): to[p][q] += n
    tails = []
    for _, c in sorted(to.items()):
        x = c.most_common(1)[0][0]; i = bisect.bisect_left(tails, x); tails[i:i+1] = [x]
    return len(to)-len(tails)+sum(len(c)-1 for c in to.values())

def displaced(want, got):
    """Names out of order when every instruction is right and only stack homes differ, or None."""
    (a, _), (b, _) = B.decode(want), B.decode(got)
    if len(a) != len(b) or any((p[1], p[4]) != (q[1], q[4]) for p, q in zip(a, b)): return None
    return out_of_order(collections.Counter((home(p[3]), home(q[3])) for p, q in zip(a, b) if p[3] or q[3]))

REG = re.compile(r'\b(e?[abcd]x|[abcd][lh]|e?[sd]i|e?bp)\b')
def family(r):
    return r if r[-1] == 'i' or r[-1] == 'p' else r[-2]
MERGED = 3.                                                            # price of one home of ours that stands for two of the original
def grade(want, got, regs=True):
    """(instruction cost, names out of order). Instructions are aligned without registers and stack homes, so shifted homes neither hide nor imitate progress. A register exchanged over a stretch of code is one cause:
    each change of the pairing costs 2 and each further use .25 (regs=False: every instruction with another register costs 1)."""
    (a, _), (b, _) = B.decode(want), B.decode(got)
    x, y = [p[1:3] for p in a], [q[1:3] for q in b]
    lo, m = 0, min(len(x), len(y))
    while lo < m and x[lo] == y[lo]: lo += 1
    hi = 0
    while hi < m-lo and x[-1-hi] == y[-1-hi]: hi += 1
    same, cost, last = [(i, i) for i in range(lo)], 0., {}
    if lo+hi < max(len(x), len(y)):
        for op, l, r, u, v in difflib.SequenceMatcher(None, x[lo:len(x)-hi], y[lo:len(y)-hi], autojunk=False).get_opcodes():
            if op == 'equal': same += [(lo+l+k, lo+u+k) for k in range(r-l)]; continue
            cost += abs((r-l)-(v-u))*6
            for p, q in zip(a[lo+l:lo+r], b[lo+u:lo+v]): cost += 6 if p[1] != q[1] else 3 if B.WIDTH.findall(p[2]) == B.WIDTH.findall(q[2]) else 8
    same += [(len(x)-hi+i, len(y)-hi+i) for i in range(hi)]; homes = collections.Counter()
    for i, j in same:
        p, q = a[i], b[j]
        if p[3] or q[3]: homes[home(p[3]), home(q[3])] += 1
        if p[4] != q[4]:
            if not regs: cost += 1; continue
            for s, t in {(family(s), family(t)) for s, t in zip(REG.findall(p[4]), REG.findall(q[4]))}:
                if s != t: cost += .25 if last.get(s) == t else 2
                last[s] = t
        elif not p[3] and p[0] != q[0]: cost += 1                       # another encoding
    return cost+MERGED*B.shared(homes), out_of_order(homes)

FIT = 'grade'
def start(spec, kind=None):
    """Load the function in a worker and put the fitness in place of the plain score. 0 is exact in every kind."""
    if sys.platform == 'win32':
        import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)   # below normal
    B.start(spec); u = B.UNIT; plain, kind = u.score, kind or FIT
    def score(got, names=()):
        s = plain(got, names)
        if not s[0] or kind == 'plain': return s
        if kind == 'slots':
            k = displaced(u.want, got); return (s[0]+1000 if k is None else 4*k+1+s[1]/10000, *s[1:])
        c, k = grade(u.want, got, kind != 'noregs')
        bad = s[2] if not s[1] else 0                                  # every byte right, a reference wrong
        return (4*c+2*k+bad+.5+s[1]/10000, *s[1:])
    u.score = score

def compile_all(texts):
    out = {}
    for i in range(0, len(texts), B.BATCH):
        part = texts[i:i+B.BATCH]; out.update({part[j]: (r[2], r[3], r[0]) for j, r in B.compile_batch(part).items()})
    return out

# ---------------------------------------------------------------- population
DEFAULT = dict(grid='4x4', hood='cross', tries=1, cross=.6, order='one', choices=1., moves=1.5, fresh=0.)
class Search:
    """ask() for texts, tell() their scores. Nothing in here compiles, so every part can be tested alone."""
    def __init__(self, template, seed=1, **p):
        self.T, self.rng, self.p = template, random.Random(seed), {**DEFAULT, **p}
        self.w, self.h = (int(x) for x in self.p['grid'].split('x'))
        self.cells, self.queue, self.seen, self.repeats = [None]*(self.w*self.h), [], set(), 0
        self.hood = [self.around(i) for i in range(self.w*self.h)]
    def around(self, i):
        x, y, w, h = i % self.w, i//self.w, self.w, self.h
        if self.p['hood'] == 'all': return list(range(w*h))
        if self.p['hood'] == 'none': return [i]                          # every cell climbs alone
        d = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]
        if self.p['hood'] == 'square': d += [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        return list(dict.fromkeys((y+b) % h*w+(x+a) % w for a, b in d))
    def parent(self, i):
        hood = [self.cells[j] for j in self.hood[i] if self.cells[j]]
        return min(self.rng.choices(hood, k=2), key=lambda r: r[0])[1] if hood else None
    def random(self):
        return {k: self.rng.randrange(n) for k, n in self.T.size.items()}
    def cross(self, a, b):
        """Every choice from one of the parents. The order: 'one' takes each block from one parent, 'keys' every name on its own."""
        rng, side, g = self.rng, {}, {}
        for k in {**a, **b}:
            s = side.setdefault(k[0], rng.random() < .5) if isinstance(k, tuple) and self.p['order'] == 'one' else rng.random() < .5
            g[k] = (a if k in a and (s or k not in b) else b)[k]
        return g
    def count(self, mean):
        """A number of changes with this mean: 0 is possible, large ones are rare."""
        n, r = 0, mean/(1+mean)
        while self.rng.random() < r: n += 1
        return n
    def mutate(self, g, used, blocks, least=1):
        """Change choices that are in use and move names. At least `least` changes: a copy of the parent teaches nothing."""
        rng, live = self.rng, [k for k in used if self.T.size[k] > 1]; many = [b for b in blocks if len(b) > 1]
        c, m = self.count(self.p['choices']) if live else 0, self.count(self.p['moves']) if many else 0
        if c+m < least:
            if live and (not many or rng.random() < self.p['choices']/(self.p['choices']+self.p['moves'])): c = least
            else: m = least if many else 0
        for k in rng.sample(sorted(live), min(c, len(live))): g[k] = (g[k]+rng.randrange(1, self.T.size[k])) % self.T.size[k]
        for _ in range(m):
            b = rng.choices(many, weights=[len(b) for b in many])[0]; o = sorted(b, key=lambda k: g[k]); keys = [g[k] for k in o]; n = len(o)
            i, r = rng.randrange(n), rng.random()
            if r < .55: x = o.pop(i); j = rng.randrange(n-1); o.insert(j+(j >= i), x)                  # one name elsewhere
            elif r < .8: j = (i+rng.randrange(1, n)) % n; o[i], o[j] = o[j], o[i]                       # two names exchanged
            else: w = rng.randint(1, max(1, n//2)); run = o[i:i+w]; del o[i:i+w]; j = rng.randint(0, len(o)); o[j:j] = run    # a run elsewhere
            if len(set(keys)) < n: keys = sorted(rng.random() for _ in o)
            g.update(zip(o, keys))
        return g
    def child(self, i):
        a = None if self.rng.random() < self.p['fresh'] else self.parent(i)
        if a is None: g = self.random(); return g, self.T.express(g, self.rng)[0]
        b = self.parent(i) if self.rng.random() < self.p['cross'] else None
        mixed = b is not None and b is not a; g = self.cross(a, b) if mixed else dict(a)
        _, used, blocks = self.T.express(g, self.rng)
        self.mutate(g, used, blocks, 0 if mixed else 1)
        return g, self.T.express(g, self.rng)[0]
    def ask(self, n):
        """[(cell, genome, text)] with texts that were never asked before. Empty: everything in reach has been tried."""
        out, dull = [], 0
        while len(out) < n and dull < 40*n:
            if not self.queue: self.queue = self.rng.sample(range(len(self.cells)), len(self.cells))
            i = self.queue.pop()
            for _ in range(self.p['tries']):
                for _ in range(6):
                    g, t = self.child(i); h = hash(t)
                    if h not in self.seen: self.seen.add(h); out.append((i, g, t)); break
                    self.repeats += 1; dull += 1
        return out
    def tell(self, rows):
        """rows: (cell, genome, score). An equal score replaces too: drifting over equal versions is how a plateau is crossed."""
        for i, g, s in rows:
            if not self.cells[i] or s <= self.cells[i][0]: self.cells[i] = (s, g)

class Growing:
    """Restarts with a growing population: one cell first (plain climbing, the fastest on easy functions), four times as many cells after every stop. So no size has to be chosen.
    A run stops after `patience` versions per cell, at least 600, without a better score. keep=1: one cell of the next run starts with the best version so far."""
    def __init__(self, template, seed=1, start=1, factor=4, most=4096, patience=40, keep=1, **p):
        self.T, self.seed, self.p, self.size, self.factor, self.most, self.patience, self.keep = template, seed, p, int(start), int(factor), int(most), int(patience), int(keep)
        self.seen, self.run, self.best, self.sizes = set(), 0, None, []; self.fresh()
    def fresh(self):
        w = h = 1
        while w*h < self.size: w, h = (w, h*2) if h < w else (w*2, h)
        self.S = Search(self.T, self.seed*1000+self.run, **{**self.p, 'grid': f'{w}x{h}'}); self.S.seen, self.rng = self.seen, self.S.rng
        if self.keep and self.best: self.S.cells[0] = self.best
        self.low, self.idle = None, 0; self.sizes.append(self.size)
    def ask(self, n):
        if self.idle > max(600, self.patience*self.size): self.size = min(self.most, self.size*self.factor); self.run += 1; self.fresh()
        out = self.S.ask(n)
        if out or self.size >= self.most: return [((self.run, i), g, t) for i, g, t in out]
        self.idle = 1 << 30; return self.ask(n)                         # nothing new near this one: the next run
    def tell(self, rows):
        now = [(i[1], g, s) for i, g, s in rows if i[0] == self.run]; self.S.tell(now); self.idle += len(now)       # late results of an ended run only count for the best
        for _, g, s in rows:
            if not self.best or s < self.best[0]: self.best = s, g
        low = min((s for *_, s in now), default=None)
        if low is not None and (self.low is None or low < self.low): self.low, self.idle = low, 0
    @property
    def repeats(self): return self.S.repeats

def searcher(template, seed, p):
    """p: the keys of DEFAULT, and grow=1 for Growing with its own keys."""
    p = dict(p); own = {k: int(p.pop(k)) for k in ('start', 'factor', 'most', 'patience', 'keep') if k in p}; p_ = {k: type(DEFAULT[k])(v) for k, v in p.items() if k != 'grow'}
    return Growing(template, seed, **own, **p_) if int(p.get('grow', 0)) else Search(template, seed, **p_)

def stop(pool):
    """End the workers. Pool.terminate can collide with its own result thread (ValueError: concurrent send_bytes) and used to take all results with it."""
    try: pool.terminate()
    except (ValueError, OSError): pass

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('tu'); ap.add_argument('target'); ap.add_argument('file'); ap.add_argument('template')
    ap.add_argument('--minutes', type=float, default=5); ap.add_argument('--jobs', type=int, default=8); ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--out'); ap.add_argument('--fit', default='grade', choices=('grade', 'noregs', 'slots', 'plain')); ap.add_argument('--versions', type=int, help='stop after this many versions (for comparisons)')
    ap.add_argument('--first', action='store_true', help='stop at the first exact version')
    ap.add_argument('--set', nargs='*', default=[], metavar='NAME=VALUE', help=f'population parameters, defaults {DEFAULT}')
    a = ap.parse_args()
    name, va = a.target.rsplit('=', 1); spec = (a.tu, a.file, name, int(va, 16)); start(spec, a.fit); u = B.UNIT
    T = Template(Path(a.template).read_text('latin1')); over = {k: type(DEFAULT[k])(v) for k, v in (x.split('=') for x in a.set)}; S = Search(T, a.seed, **over)
    best, hits, n, t0, pending, curve, failed = {}, [], 0, time.time(), [], [], collections.Counter()
    per, step = {c: collections.defaultdict(lambda: 1 << 30) for c in T.size}, min(60, B.BATCH)
    with Pool(a.jobs, start, (spec, a.fit)) as pool:
        dry = False
        while time.time()-t0 < a.minutes*60 and not (a.versions and n >= a.versions) and len(hits) < 3000 and not (a.first and hits):
            while len(pending) < a.jobs+2 and not dry:
                batch = S.ask(step); dry = not batch
                if batch: pending.append((batch, pool.apply_async(compile_all, ([t for *_, t in batch],))))
            done = [p for p in pending if p[1].ready()]
            if not done:
                if not pending: print('  every version in reach has been tried'); break
                time.sleep(.02); continue
            pending = [p for p in pending if not p[1].ready()] if len(done) == len(pending) else [p for p in pending if p not in done]
            for batch, r in done:
                got = r.get(); n += len(batch); rows = [(i, g, got[t][0]) for i, g, t in batch if t in got]; S.tell(rows)
                for i, g, t in batch:
                    if t not in got: failed.update((c, g[c]) for c in T.size); continue
                    s = got[t]; row = (s[0], s[1], g, t)
                    if not s[0]: hits.append(row)
                    if s[2] not in best or len(t) < len(best[s[2]][3]): best[s[2]] = row
                    for c in T.express(g, S.rng)[1]: per[c][g[c]] = min(per[c][g[c]], s[0])
                low = min((r[0] for r in best.values()), default=1 << 30)
                if not curve or low < curve[-1][1]: curve.append((n, low))
                if len(best) > 4000: best = dict(sorted(best.items(), key=lambda x: x[1][0])[:1000])
        stop(pool)
    if not best: raise SystemExit('no version compiles')
    top = sorted(best.values(), key=lambda r: r[:2])
    print(f'{name}: {n} versions, best {top[0][0]:.4f} ({top[0][1]} bytes), {len(hits)} exact, {time.time()-t0:.0f}s, {len(T.size)} choices; {sum(v for (c, _), v in failed.items())//max(1, len(T.size))} did not compile, {S.repeats} repeats skipped')
    print('  versions: score', ' '.join(f'{x}:{y:.4g}' for x, y in curve[-14:]))
    if hits:
        for c in T.size:
            q = collections.Counter(r[2][c] if c in T.express(r[2], S.rng)[1] else None for r in hits)
            print('  exact', c, ' | '.join(f'{v}x {T.text[c][k] or "(empty)" if k is not None else "unused"}' for k, v in q.most_common()))
    else:
        for c in T.size: print('  best score per choice', c, ' | '.join(f'{v:.4g}: {T.text[c][k] or "(empty)"}' for k, v in sorted(per[c].items(), key=lambda x: x[1])))
    if a.out:
        out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
        rows = sorted(hits, key=lambda r: (r[3].count('\n'), len(r[3])))[:30] or top[:3]
        for i, r in enumerate(rows): (out/f'{"exact" if not r[0] else "best"}{i+1}.c').write_bytes(u.full(r[3]).encode('latin1'))

if __name__ == '__main__':
    main()
