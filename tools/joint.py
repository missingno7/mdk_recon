"""Search source spellings and the way globals are referred to at the same time.

  python tools/joint.py TU func_=VA CAND.c [--minutes 10] [--jobs 8] [--seed 1] --out DIR

For functions whose instructions are right and whose registers or stack homes are not. Both the spelling of a statement and the reference style of a global change the
allocator's list, and a change of one alone often makes the score worse (D47). bsearch.py keeps the best scores and never crosses such a valley. This keeps the two parts of a
state apart (body with plain names, style of every global) and mutates both. Known structures switch as a whole half of the time.
Output: DIR/best.c, DIR/hit*.c (byte-exact in the batch) and DIR/hits.json (labels and styles). Hits are leads: write the real fields and confirm in place.
"""
import argparse, json, random, sys, time
from multiprocessing import Pool
from pathlib import Path
import bsearch as B
import members as M
import refs as F

def start(spec, forbid=None):
    F.start(spec)
    u = B.UNIT
    root = u.src[u.h+len(u.head):u.b]
    u.decl = M.declarations(u)
    u.ch = F.choices(u, root)
    u.root = root
    if forbid:
        import re
        B.FORBID = forbid

def styles(rng, ch, views):
    r = rng.random()
    if r < .3 or not ch:
        return views
    v = dict(views)
    if r < .6:                                                         # one to three names
        for g in rng.sample(list(ch), min(len(ch), rng.choice((1, 1, 2, 3)))):
            v[g] = rng.choice(ch[g])
    elif r < .8:                                                       # every name of one structure
        s = rng.choice([x for c in ch.values() for x in c if x])
        on = rng.random() < .6
        for g, c in ch.items():
            if s in c:
                v[g] = s if on else ''
    else:
        p = rng.choice((.2, .5, .8))
        v = {g: rng.choice(c[1:]) if rng.random() < p else '' for g, c in ch.items()}
    return {g: x for g, x in v.items() if x}

def job(item):
    seed, states, count = item
    u, rng, tasks = B.UNIT, random.Random(seed), []
    body, views, label = rng.choice(states)
    try:
        kids = list(B.children(body).items())
    except Exception:
        kids = []
    for _ in range(count):
        b, l, v = body, label, styles(rng, u.ch, views)
        if kids and rng.random() < .8:
            b, k = rng.choice(kids)
            l = label+[k]
        try:
            tasks.append((b, v, l, F.apply(u, b, {g: x for g, x in v.items()})))
        except (KeyError, ValueError, IndexError):
            pass
    uniq = {t[3]: t for t in tasks}
    tasks, out = list(uniq.values()), []
    for i in range(0, len(tasks), B.BATCH):
        part = tasks[i:i+B.BATCH]
        out += [(r[2], r[3], *part[j][:3]) for j, r in B.compile_batch([t[3] for t in part]).items()]
    return len(tasks), sorted(out, key=lambda r: r[:2])[:12]

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('tu'); ap.add_argument('target'); ap.add_argument('file')
    ap.add_argument('--minutes', type=float, default=10); ap.add_argument('--jobs', type=int, default=8); ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--out', required=True); ap.add_argument('--pool', type=int, default=250); ap.add_argument('--hits', type=int, default=40)
    ap.add_argument('--forbid')
    a = ap.parse_args()
    name, va = a.target.rsplit('=', 1)
    spec = (a.tu, a.file, name, int(va, 16))
    start(spec)
    u, out, rng = B.UNIT, Path(a.out), random.Random(a.seed)
    out.mkdir(parents=True, exist_ok=True)
    full = lambda b, v: u.full(F.apply(u, b, v)).encode('latin1')
    with Pool(a.jobs, start, (spec, a.forbid)) as pool:
        base = pool.apply(B.baseline, (u.root,))
        top = (base[2], base[3]) if base else (1 << 30, 0)
        best = {u.root: (*top, u.root, {}, [])}
        hits, n, t0, seed, said = [], 0, time.time(), a.seed*1000003, top[0]
        pending = []
        while time.time()-t0 < a.minutes*60 and len(hits) < a.hits:
            while len(pending) < a.jobs*2:
                rows = list(best.values())
                st = [(r[2], r[3], r[4]) for r in (rng.choices(rows, k=4) if rng.random() < .7 else [best[u.root]])]
                seed += 1
                pending.append(pool.apply_async(job, ((seed, st, 90),)))
            done = [p for p in pending if p.ready()]
            if not done:
                time.sleep(.05); continue
            pending = [p for p in pending if not p.ready()]
            for p in done:
                try:
                    k, rows = p.get()
                except Exception as e:
                    print('job failed', repr(e)[:120], flush=True); continue
                n += k
                for r in rows:
                    key = r[2]+json.dumps(sorted(r[3].items()))
                    if not r[0]:
                        hits.append(r); (out/f'hit{len(hits)}.c').write_bytes(full(r[2], r[3]))
                    best.setdefault(key, r)
                    if r[0] < said:
                        said = r[0]; (out/'best.c').write_bytes(full(r[2], r[3]))
                        print(f'{time.time()-t0:5.0f}s {n:7d} {r[0]} {r[1]}', r[4], r[3], flush=True)
            if len(best) > a.pool*2:
                # Different styles live side by side: at most three states for one set of styles.
                seen, keep = {}, {}
                for k, r in sorted(best.items(), key=lambda x: (x[1][0], len(x[1][3])+len(x[1][4]))):
                    s = json.dumps(sorted(r[3].items())); seen[s] = seen.get(s, 0)+1
                    if seen[s] <= 3 and len(keep) < a.pool:
                        keep[k] = r
                keep[u.root] = best[u.root]
                best = keep
        pool.terminate()
    hits.sort(key=lambda r: len(r[3])+len(r[4]))
    (out/'hits.json').write_text(json.dumps([dict(styles=r[3], labels=r[4]) for r in hits], indent=1))
    print(f'{name} base {top[0]} best {said}, {n} variants, {len(hits)} hits, {time.time()-t0:.0f}s')

if __name__ == '__main__':
    main()
