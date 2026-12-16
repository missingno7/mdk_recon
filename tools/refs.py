"""Try all ways to refer to the globals of a function together: separate variable, own structure, member of damp_loc, member of GAME_STATE.

  python tools/refs.py TU func_=VA CAND.c [--seconds 60] [--jobs 8] [--alts ALTS.json] [--groups "a,b;c,d"] [--out FILE]

The register allocator of WCC386 11.0 ranks all names of a function with an unstable sort, and every global that the body names counts. A member of a structure and a
separate variable give different lists. So a single correct change can make the score worse, and only the complete set is exact (draw_view_, D47). members.py keeps
single changes that improve the score. This samples complete sets. Output: the best sets and how often each choice occurs in them. Write the winner with the real
parent structures and their real fields; a set that mixes two styles for one structure is a lead and not a match.
ALTS.json is a list of [text in the body, alternative, alternative, ...]: natural spellings that are sampled together with the references. The result marks them alt N:M.
--groups: names that belong to one structure switch together, all other names stay as they are. Use it when the real structures are known.
"""
import argparse, json, random, re, sys, time
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
import bsearch as B
import members as M

OBJECTS = {'damp': ('damp_loc', 0x5739c0, 0x574000), 'state': ('quit_game', 0x57425e, 0x574324)}

def apply(u, body, views):
    inside = {n: v for n, v in views.items() if v in OBJECTS}
    body = M.apply(u, body, {n: v for n, v in views.items() if n not in inside})
    for n, v in inside.items():
        (ty, st), (obj, lo, _) = u.decl[n], OBJECTS[v]
        new = f'(*({ty} {st}*)((char *)&{obj} + {u.names["_"+n]-lo}))'
        body = re.sub(r'(?<![\w.])(?<!->)'+n+r'\b', lambda m: new, body)
    if 'quit_game' in body and not re.search(r'\bquit_game\b', M.closure(u)):
        i = body.index('{')+1
        body = body[:i]+'\n    extern int quit_game;'+body[i:]
    return body

def choices(u, root):
    plain = re.sub(r'(?s)/\*.*?\*/|"(?:\\.|[^"\\])*"', ' ', root)
    used = [n for n in u.decl if re.search(r'(?<![\w.])(?<!->)'+n+r'\b', plain) and not re.search(r'(?<![\w.>])'+n+r'\s*(\.|\()', plain)]
    out = {}
    for n in sorted(used, key=lambda n: (u.names.get('_'+n) or 0, n)):
        va = u.names.get('_'+n) or 0
        out[n] = ['', 'own']+[k for k, (obj, lo, hi) in OBJECTS.items() if lo < va < hi and (k != 'damp' or re.search(r'\bdamp_loc\b', M.closure(u)))]
    u.fields = M.fields(u, plain)
    out.update({n: ['', 'sep'] for n in u.fields})
    return out

def start(spec):
    B.start(spec)
    u = B.UNIT
    u.known = set(re.findall(r'\w+', u.src))
    u.unset = B.unset(u.src[u.h+len(u.head):u.b], u.known)

def work(items):
    return [(r[2], r[3], items[j][0]) for j, r in B.compile_batch([b for _, b in items]).items()]

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('tu'); ap.add_argument('target'); ap.add_argument('file')
    ap.add_argument('--seconds', type=float, default=60); ap.add_argument('--jobs', type=int, default=8)
    ap.add_argument('--seed', type=int, default=1); ap.add_argument('--alts'); ap.add_argument('--groups'); ap.add_argument('--out'); ap.add_argument('--save')
    a = ap.parse_args()
    name, va = a.target.rsplit('=', 1)
    spec = (a.tu, a.file, name, int(va, 16))
    start(spec)
    u = B.UNIT
    root = u.src[u.h+len(u.head):u.b]
    u.decl = M.declarations(u)
    ch = choices(u, root)
    groups = [g.split(',') for g in a.groups.split(';')] if a.groups else []
    if groups:
        ch = {f'group {g[0]}': ['']+[x for x in ch[g[0]][1:] if all(x in ch[n] for n in g)] for g in groups}
    if not ch and not a.alts:
        print(f'{name}: no globals to vary'); return
    alts = json.loads(Path(a.alts).read_text('utf-8')) if a.alts else []
    for i, (q, *_) in enumerate(alts):
        assert root.count(q) == 1, f'alternative {i} occurs {root.count(q)} times'
        ch[f'alt {i}'] = ['']+[str(j) for j in range(1, len(alts[i]))]
    def build(k):
        b, v = root, dict(k)
        for g in groups:
            x = v.pop(f'group {g[0]}', '')
            v.update({n: x for n in g if x})
        for i, row in enumerate(alts):
            b = b.replace(row[0], row[int(v.pop(f'alt {i}', 0))])
        return apply(u, b, {g: x for g, x in v.items() if re.search(r'(?<![\w.>])'+re.escape(g)+r'\b', b)})
    rng, seen, n, t0, best = random.Random(a.seed), {()}, 0, time.time(), []
    total = 1
    for c in ch.values():
        total *= len(c)
    def pick():
        for _ in range(60):
            p = rng.choice((.15, .5, 1))
            mode = rng.random()
            if mode < .5:                                                # one style for each object, as a programmer would do it
                style = {o: rng.random() < .5 for o in ('damp', 'state', 'own', 'sep')}
                v = {g: next((x for x in c[:0:-1] if style.get(x)), '') if g[:4] != 'alt ' else rng.choice(c) for g, c in ch.items()}
                if rng.random() < .5:
                    g = rng.choice(list(ch)); v[g] = rng.choice(ch[g])
            else:
                v = {g: rng.choice(c) if rng.random() < p else '' for g, c in ch.items()}
            k = tuple(sorted((g, x) for g, x in v.items() if x))
            if k not in seen:
                seen.add(k)
                return k
        return None
    base = None
    with Pool(a.jobs, start, (spec,)) as pool:
        base = pool.apply(work, ([((), root)],))
        while time.time()-t0 < a.seconds and len(seen) < total:
            jobs = []
            for _ in range(a.jobs*3):
                ks = [k for k in (pick() for _ in range(30)) if k is not None]
                if ks:
                    jobs.append([(k, build(k)) for k in ks])
            if not jobs:
                break
            for r in pool.imap_unordered(work, jobs):
                n += len(r); best += r
            best = sorted(best, key=lambda r: (r[0], len(r[2])))[:4000]
    print(f'{name} base {base[0][0] if base else "?"}, {len(ch)} globals, {total} sets, {n} tested, {time.time()-t0:.0f}s, best {best[0][0] if best else "-"}', flush=True)
    top = [r for r in best if r[0] == best[0][0]] if best else []
    for r in top[:4]:
        print('   ', r[0], r[1], ' '.join(f'{g}:{x}' for g, x in r[2]) or 'as it is')
    if best and not best[0][0]:
        c = Counter(f'{g}:{x}' for r in top for g, x in r[2])
        print('    exact', len(top), 'sets; in all of them:', ' '.join(k for k, v in c.items() if v == len(top)) or 'nothing')
    if a.save:
        Path(a.save).write_text(json.dumps([(r[0], r[2], build(r[2])) for r in top[:400]]))
    if a.out and best:
        Path(a.out).write_bytes(u.full(build(best[0][2])).encode('latin1'))

if __name__ == '__main__':
    main()
