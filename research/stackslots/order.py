"""Compute the declaration order that gives the original stack homes, from one traced compile.

  python research/stackslots/order.py TU FILE PUBLIC VA OUTDIR [--seconds 20] [--jobs 8] [--write OUT.c]

Function-level locals get consecutive name ids in declaration order. The compiler's list of names starts in descending id; an unstable sort by conflict savings and then one by size turn it
into the order of the stack homes (REPORT.md). So the declaration order decides between names of equal weight, and everything else (savings, sizes, live ranges, temporaries) can be taken from
one trace. Tries tens of thousands of orders a second without compiling. For versions whose instructions are right and whose stack homes are not. Prints the homes that stay wrong under the best
order: 0 means the variables and scopes are right; anything else means that a temporary or a scope is still different. --write puts the best order into a copy of FILE. Compile that to be sure."""
import argparse, random, re, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from numba import njit
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2]/'tools')]
import invert as I, predict as P

@njit(cache=True)
def rough(a, sav, f, ids):
    n = len(a); gap = n; up = 0
    if n < 2: return
    while True:
        gap = gap//2+up; up ^= 1
        if gap == 0: gap = 1
        while True:
            changed = False
            for i in range(n-gap):
                x, y = a[i+gap], a[i]
                if f[x] != f[y]: e = not f[x]
                elif sav[x] < 0: e = sav[y] < 0 and ids[x] > ids[y]
                else: e = sav[y] < 0 or sav[x] > sav[y]
                if e: a[i], a[i+gap] = x, y; changed = True
            if not changed: break
        if gap == 1: break

@njit(cache=True)
def final(a, size, f, ids, off, flip):
    n = len(a); gap = n; up = 0
    if n < 2: return
    while True:
        gap = gap//2+up; up ^= 1
        if gap == 0: gap = 1
        while True:
            changed = False
            for i in range(n-gap):
                x, y = a[i+gap], a[i]
                if f[x] != f[y]: e = f[x] != flip
                elif size[x] != size[y]: e = size[x] < size[y]
                else: e = ids[x] == ids[y] and off[x] > off[y]
                if e: a[i], a[i+gap] = x, y; changed = True
            if not changed: break
        if gap == 1: break

@njit(cache=True)
def place(a, kind, size, lo, hi, frame, want, loc):
    """kind 0: no home, 1: its own, 2: shared by live range. Returns the number of homes that are not where they should be (want 1: not known)."""
    cap = np.zeros(200, np.int64); at = np.zeros(200, np.int64); cnt = np.zeros(200, np.int64); R = np.zeros((200, 400, 2), np.int64); m = 0; bad = 0
    for x in a:
        if kind[x] == 0: continue
        done = False
        if kind[x] == 2:
            for s in range(m-1, -1, -1):
                if size[x] <= cap[s]:
                    ok = True
                    for q in range(cnt[s]):
                        if not (lo[x] > R[s, q, 1] or hi[x] < R[s, q, 0]): ok = False; break
                    if ok:
                        R[s, cnt[s], 0] = lo[x]; R[s, cnt[s], 1] = hi[x]; cnt[s] += 1; loc[x] = at[s]; done = True; break
        if not done:
            frame += (size[x]+3)//4*4; loc[x] = -frame
            if kind[x] == 2 and m < 200:
                cap[m] = size[x]; at[m] = -frame; R[m, 0, 0] = lo[x]; R[m, 0, 1] = hi[x]; cnt[m] = 1; m += 1
        if want[x] < 1 and want[x] != loc[x]: bad += 1
    return bad

@njit(cache=True)
def run(new, base, own, master, start, count, recs, sav, fl, fresh, nfresh, size, f2, off, flip, kind, lo, hi, frame, want, loc, keep):
    """new[k]: which declared name takes the k-th id. Follows the list through all passes and returns the number of wrong homes."""
    n = len(new); ids = base.copy(); a = np.empty(len(size), np.int64); m = 0
    for k in range(n):
        for q in range(start[new[k]], start[new[k]]+count[new[k]]): ids[recs[q]] = base[recs[start[k]]]
    first = own; w = len(first)
    # highest id first
    tail = np.empty(w, np.int64); t = 0
    for k in range(n-1, -1, -1):
        if master[new[k]] >= 0: tail[t] = master[new[k]]; t += 1          # its fields are made at their first use and stay
    t = 0
    for x in first:
        if x == -1: a[m] = tail[t]; t += 1
        else: a[m] = x
        m += 1
    for p in range(len(sav)):
        rough(a[:m], sav[p], fl[p], ids)
        b = np.empty(len(size), np.int64); j = 0
        for q in range(nfresh[p]): b[j] = fresh[p, q]; j += 1
        for q in range(m):
            if keep[p, a[q]]: b[j] = a[q]; j += 1
        a[:j] = b[:j]; m = j
    final(a[:m], size, f2, ids, off, flip)
    return place(a[:m], kind, size, lo, hi, frame, want, loc)

def wants(loc, move, s):
    w = {}
    for k, v in loc.items():
        width = int(k.split('/')[1]); to = {}
        for q in move:
            if v-s <= q < v-s+width:
                for b, c in move[q].items(): to[b-q] = to.get(b-q, 0)+c
        if len(to) == 1: w[k] = v+next(iter(to))
    return w

class Model:
    def __init__(self, spec, params=0, declared=None):
        """declared: number of declarators at the top of the function. Only they may move then; without it every run of ids counts as one block."""
        r, refs, self.loc, move, code = I.setup(*spec); self.r = r; W = wants(self.loc, move, I.biases(code)); self.want = W
        passes = r['rough']; lists = [*passes, r['before']]; key = P.key
        K = {}
        for l in lists:
            for n in l: K.setdefault(key(n), (len(K), n))
        N = len(K); ix = {k: v[0] for k, v in K.items()}; rec = [v[1] for v in K.values()]; B = {key(n): n for n in r['before']}
        syms = {n['id']: n['sym'] for l in lists for n in l if n['sym'] and n['sym'] < 1 << 20}
        groups = [[]]
        for x in sorted(syms):                                         # consecutive ids: the declarations of one block
            if groups[-1] and (x != groups[-1][-1]+1 or syms[x] != syms[groups[-1][-1]]+1): groups.append([])
            groups[-1].append(x)
        if declared is not None:                                       # numbers of the symbols: parameters, then the declarations in their order
            lo, i = min(syms.values()), min(syms); self.first = lo-(i-1 if i <= params else i-2)+params
            top = [x for x in sorted(syms) if self.first <= syms[x] < self.first+declared]
            if not top: raise ValueError('no declaration at the top has a name in the list')
            groups = sorted([top, *[[x] for x in sorted(syms) if x not in top]])
        self.groups = groups; self.syms = syms; self.names = [x for g in groups for x in g]; of = {}
        for n in [*passes[0], *[n for l in lists[1:] for n in l]]:
            if n['id'] in syms and key(n) not in [key(z) for z in of.get(n['id'], [])]: of.setdefault(n['id'], []).append(n)
        recs, start, count = [], [], []
        for x in self.names: start.append(len(recs)); count.append(len(of[x])); recs += [ix[key(n)] for n in of[x]]
        arr = lambda v: np.array(v, np.int64)
        last = {n['id']: ix[key(n)] for n in passes[0] if n['id'] in syms}; heads = set(last.values())
        sav = np.full((len(passes), N), -9, np.int64); fl = np.zeros((len(passes), N), np.bool_); keep = np.zeros((len(passes), N), np.bool_); fresh = np.zeros((len(passes), N), np.int64); nf = np.zeros(len(passes), np.int64)
        for p, l in enumerate(passes):
            for n in l: sav[p, ix[key(n)]] = -1 if n['savings'] is None else n['savings']; fl[p, ix[key(n)]] = bool(n['flags'] & 256)
            old = {key(n) for n in l}; new = {key(n) for n in lists[p+1]}
            for k in old & new: keep[p, ix[k]] = True
            f = [ix[key(n)] for n in lists[p+1] if key(n) not in old]; fresh[p, :len(f)] = f; nf[p] = len(f)
        single = {int(i): v for i, v in r['single'].items()}; iv = {int(i): v for i, v in r['intervals'].items()}; kind = np.zeros(N, np.int64); lo = np.zeros(N, np.int64); hi = np.zeros(N, np.int64); want = np.ones(N, np.int64)
        for k, n in B.items():
            i, q = ix[k], refs.get(k, 0)
            if n['flags'] & 2 or n['usage'] & 0xc0 != 0x80: continue
            if n['usage'] & 10 or n['block'] == 65535:
                kind[i] = 0 if not n['usage'] & 8 and (not q or q == 1 and not single.get(n['id'], True)) else 1
            else:
                lo[i], hi[i] = iv[n['id']]; kind[i] = 2 if lo[i] != hi[i] else 0
            if k in W: want[i] = W[k]
        flags = [B.get(k, n)['flags'] for k, (i, n) in K.items()]
        self.args = (arr([n['id'] for n in rec]), arr([-1 if ix[key(n)] in heads else ix[key(n)] for n in passes[0]]), arr([last.get(x, -1) for x in self.names]), arr(start), arr(count), arr(recs), sav, fl, fresh, nf,
                     arr([n['size'] for n in rec]), arr([bool(x & 512) for x in flags]), arr([n['offset'] for n in rec]), int(r['flip']), kind, lo, hi, r['initial']+r['bias'], want)
        self.out = np.zeros(N, np.int64); self.keep = keep; self.ix = ix; self.same = np.arange(len(self.names))
        self.span = []
        for g in groups: self.span.append((self.names.index(g[0]), len(g)))
        self.top = self.span[groups.index(top)] if declared is not None else max(self.span, key=lambda q: q[1])
    def bad(self, order):
        return run(order, *self.args, self.out, self.keep)
    def check(self):
        b = self.bad(self.same); return b, all(self.out[self.ix[k]] == v for k, v in self.loc.items())
    def wrong(self, order):
        self.bad(order); return {k: (int(self.out[self.ix[k]]), v) for k, v in self.want.items() if self.out[self.ix[k]] != v}

@njit(cache=True)
def climb(seed, rounds, base, spans, args, out, keep, again=0):
    np.random.seed(seed); n = len(base); top = base.copy(); best = 1 << 30; tried = 0; free = [s for s in range(len(spans)) if spans[s, 1] > 1]
    for _ in range(rounds):
        cur = base.copy()
        if tried or again:
            for s in free: np.random.shuffle(cur[spans[s, 0]:spans[s, 0]+spans[s, 1]])
        b = run(cur, *args, out, keep); stale = 0
        while stale < 400:
            x = cur.copy()
            for _ in range(np.random.randint(1, 4)):
                s = free[np.random.randint(len(free))]; a, w = spans[s, 0], spans[s, 1]; i, j = a+np.random.randint(w), a+np.random.randint(w)
                if np.random.random() < .5: x[i], x[j] = x[j], x[i]
                else:
                    v = x[i]
                    if i < j: x[i:j] = x[i+1:j+1].copy()
                    else: x[j+1:i+1] = x[j:i].copy()
                    x[j] = v
            c = run(x, *args, out, keep); tried += 1; stale = 0 if c < b else stale+1
            if c <= b: b = c; cur = x
            if b == 0: break
        if b < best: best = b; top = cur.copy()
        if best == 0: break
    return best, top, tried

def prepare(spec, params=0, declared=None):
    import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)      # below normal
    global M
    M = Model(spec, params, declared)

FIRST = re.compile(r'\s*((?:extern |const |unsigned |signed )*(?:struct(?:\s+\w+)?\s*\{.*?\}|(?:struct )?[A-Za-z_]\w*))(\s+\w|\s*\*+\s*\w|\s+\(\*)', re.S)
def declarations(body):
    """(start, end, [(type, declarator)]) of the declarations at the top of a function body."""
    body = re.sub(r'(?s)/\*.*?\*/|//[^\n]*', lambda m: re.sub(r'[^\n]', ' ', m[0]), body)      # same offsets
    start = at = body.index('{')+1; out = []
    while True:
        m = FIRST.match(body, at)
        if not m or m[1].split()[0] in ('return', 'goto', 'static', 'else', 'typedef'): break
        i, depth = m.end(1), 0
        while i < len(body) and (body[i] != ';' or depth): depth += body[i] in '({['; depth -= body[i] in ')}]'; i += 1
        out += [(m[1], x.strip()) for x in re.split(r',\s*(?![^()\[{]*[)\]}])', body[m.end(1):i])]; at = i+1
    if body[start] == '\n': start += 1
    return start, at+(body[at:at+1] == '\n'), out

def parameters(head):
    t = head[head.index('(')+1:head.rindex(')')].strip(); return 0 if t in ('', 'void') else t.count(',')+1

def reorder(body, order):
    """The body with its declarations in the order found; names that have no record keep their place."""
    a, b, d = declarations(body); lo, n = M.top; at = [M.syms[M.names[lo+k]]-M.first for k in range(n)]; new = list(d)
    for k, o in zip(at, order[lo:lo+n]): new[k] = d[at[o-lo]]
    rows = []
    for t, n in new:
        if rows and rows[-1][0] == t and '=' not in n+rows[-1][1][-1]: rows[-1][1].append(n)
        else: rows.append((t, [n]))
    return body[:a]+''.join(f'    {t} {", ".join(n)};\n' for t, n in rows)+body[b:]

def work(job):
    """Best orders found by one process: every order with the lowest count it meets, at most 60."""
    seed, seconds = job; t0 = time.time(); best, found, tried, k = 1 << 30, set(), 0, 0; free = np.array(M.span, np.int64)
    while time.time()-t0 < seconds and len(found) < 60:
        b, o, n = climb(seed*100003+k, 1 if best == 0 else 4, M.same, free, M.args, M.out, M.keep, k); k += 1; tried += n
        if b < best: best, found = b, set()
        if b == best: found.add(tuple(int(x) for x in o))
    return tried, best, found

def reach(spec, folder, body, seconds, seed=0, many=60):
    """(wrong homes under the best order, model reproduces the trace, score of that order when compiled, its text, Model). Needs bsearch.start(spec). Only the declarations at the top
    of the function move. The compiled score is the check of the prediction: 0 is exact."""
    import bsearch as B, shutil
    global M
    u = B.UNIT; d = Path(folder); shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True); (d/'a.c').write_bytes(u.full(body).encode('latin1')); n = len(declarations(body)[2])
    M = Model((spec[0], str(d/'a.c'), spec[2], spec[3], str(d/'t')), parameters(u.head), n); start, ok = M.check(); t0, k = time.time(), 0; pool = {tuple(int(x) for x in M.same): int(start)}
    if M.top[1] > 1:
        while (min(pool.values()) or sum(not b for b in pool.values()) < many) and time.time()-t0 < seconds:
            b, o, _ = climb(seed*1009+k, 2, M.same, np.array(M.span, np.int64), M.args, M.out, M.keep); k += 1
            pool[tuple(int(x) for x in o)] = int(b)
    low = min(pool.values()); orders = [o for o, b in pool.items() if b == low][:many]; texts = [reorder(body, o) for o in orders]; rows = {}
    for i in range(0, len(texts), B.BATCH):                          # orders with the same homes can still differ in the rest: 18 of 340 were exact in tpath_alien_
        rows.update({i+j: r[2] for j, r in B.compile_batch(texts[i:i+B.BATCH]).items()})
    k = min(rows, key=rows.get, default=0); M.best = np.array(orders[k], M.same.dtype)
    return low, bool(ok), rows.get(k, 99999), texts[k], M

def solve(spec, seconds=20, jobs=8, params=0, declared=None):
    prepare(spec, params, declared)
    ok = M.check()
    if not any(w > 1 for _, w in M.span): return ok, 0, [(int(ok[0]), tuple(int(x) for x in M.same))]
    with Pool(jobs, prepare, (spec, params, declared)) as p: R = p.map(work, [(i+1, seconds) for i in range(jobs)])
    return ok, sum(n for n, _, _ in R), sorted({(int(b), o) for _, b, f in R for o in f})

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for x in ('tu', 'file', 'public', 'va', 'out'): ap.add_argument(x)
    ap.add_argument('--seconds', type=float, default=20); ap.add_argument('--jobs', type=int, default=8); ap.add_argument('--write')
    a = ap.parse_args(); spec = (a.tu, a.file, a.public, int(a.va, 16), a.out); t = time.time()
    import bsearch as B
    B.start(spec[:4]); u = B.UNIT; body = u.src[u.h+len(u.head):u.b]
    ok, n, R = solve(spec, a.seconds, a.jobs, parameters(u.head), len(declarations(body)[2]))
    print(f'{a.public}: {len(M.r["before"])} names, {M.top[1]} declarations with a name; model reproduces this version: {ok[1]}; {ok[0]} homes wrong of {len(M.want)}; {n} orders, best leaves {R[0][0]} wrong, {len(R)} different; {time.time()-t:.0f}s')
    got = []
    for i in range(0, min(len(R), 600), 100):
        part = [(q, reorder(body, o)) for q, o in R[i:i+100]]; got += [(v[2], v[3], part[j][0], part[j][1]) for j, v in B.compile_batch([x for _, x in part]).items()]
    got.sort(key=lambda g: (*g[:3], g[3].count('\n')))             # equal ones: the shortest list of declarations
    print(f'  compiled {len(got)} of them: {sum(not g[0] for g in got)} exact, best score {got[0][0]:g} ({got[0][1]} bytes, {got[0][2]} homes predicted wrong)')
    print('  left:', {k: (hex(-x), hex(-y)) for k, (x, y) in list(M.wrong(np.array(R[0][1])).items())[:20]})
    if a.write: Path(a.write).write_bytes(u.full(got[0][3]).encode('latin1'))
