"""Search the structure (scopes, temporaries, statement forms) of a function by the best homes that ANY declaration order can give it.

  python research/stackslots/scopes.py TU func_=VA FILE.c TEMPLATE.txt --out DIR [--minutes 8] [--jobs 16] [--seconds 3]

The plain score of a structure depends mostly on the luck of its declaration order. Here every sampled structure is compiled, traced once and gets its best order from order.py, so two
structures are compared by what they can reach. The best order is compiled too: if its score does not fit the prediction, the prediction failed. Score: homes that stay wrong; 1000 and more: the instructions are not right. TEMPLATE as for tools/forms.py."""
import argparse, json, os, random, shutil, sys, time
from multiprocessing import Pool
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2]/'tools')]

def start(spec, template, out, seconds):
    global S, OUT, SEC
    import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)
    import bsearch as B, forms as F
    S, OUT, SEC = spec, Path(out), seconds; B.start(spec); F.SEQ = F.number(F.parse(Path(template).read_text('latin1').replace('\r\n', '\n').strip()+'\n')[0], [0])

def job(item):
    import bsearch as B, forms as F, order as O, numpy as np
    seed, keep = item; rng = random.Random(seed); pick = {}; F.KEEP = 1
    body = F.declarations(F.render(F.SEQ, rng, pick, keep), rng, pick, keep).rstrip('\n')
    u = B.UNIT; got = []; sc = u.score; u.score = lambda g, n=(): (got.append(bytes(g)), sc(g, n))[1]
    try: v = B.compile_batch([body]).get(0)
    finally: u.score = sc
    choice = {k: x for k, x in pick.items() if isinstance(x, int)}
    if not v: return 9999, 0, choice, body, {}
    if not v[2]: return 0, 0, choice, body, {}
    moved = F.displaced(u.want, got[-1])
    if moved is None: return 1000+v[2], 0, choice, body, {}
    try: best, ok, real, new, M = O.reach(S, OUT/f't{os.getpid()}', body, SEC, seed)
    except (Exception, SystemExit) as e: return 998, 0, choice, body, {'error': str(e)[-200:]}
    return best+(0 if ok else 500), real, choice, new, {k: (-x, -y) for k, (x, y) in M.wrong(M.best).items()}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for x in ('tu', 'target', 'file', 'template'): ap.add_argument(x)
    ap.add_argument('--out', required=True); ap.add_argument('--minutes', type=float, default=8); ap.add_argument('--jobs', type=int, default=16); ap.add_argument('--seconds', type=float, default=3); ap.add_argument('--seed', type=int, default=1)
    a = ap.parse_args(); name, va = a.target.rsplit('=', 1); spec = (a.tu, a.file, name, int(va, 16)); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    start(spec, a.template, a.out, a.seconds); import bsearch as B, forms as F
    sizes = {}
    def walk(seq):
        for x in seq:
            if not isinstance(x, str):
                if x[1] == '=': sizes.setdefault(x[0], len(x[2]))
                for s in x[2]: walk(s)
    walk(F.SEQ); rng = random.Random(a.seed); done, seen, pending, t0, seed = [], set(), [], time.time(), a.seed*100000
    with Pool(a.jobs, start, (spec, a.template, a.out, a.seconds)) as pool:
        while time.time()-t0 < a.minutes*60 and not any(r[1] == 0 and r[0] < 500 for r in done[:40]):
            tries = 0
            while len(pending) < a.jobs+4 and tries < 3000:
                tries += 1
                if len(done) < 3*a.jobs or rng.random() < .15: g = {k: rng.randrange(n) for k, n in sizes.items()}
                else:
                    x, y = (min(rng.sample(done[:40], min(3, len(done))), key=lambda r: r[0])[2] for _ in 'ab'); g = {k: rng.choice((x, y)).get(k, rng.randrange(n)) for k, n in sizes.items()}
                    for k in rng.sample(sorted(sizes), rng.choice((0, 1, 1, 2))): g[k] = rng.randrange(sizes[k])
                key = json.dumps(g, sort_keys=True)
                if key in seen and rng.random() > .3: continue                 # a structure may come again with another order inside its blocks
                seen.add(key); seed += 1; pending.append(pool.apply_async(job, ((seed, g),)))
            if not pending: break
            for p in [p for p in pending if p.ready()]:
                pending.remove(p); r = p.get(); top = done[0][:2] if done else (1 << 30, 0); done.append(r); done.sort(key=lambda r: r[:2])
                if r[:2] < top: print(f'{time.time()-t0:4.0f}s {len(done)} {r[0]} wrong homes, compiled score {r[1]}', r[2], flush=True); (out/'best.c').write_bytes(B.UNIT.full(r[3]).encode('latin1'))
            time.sleep(.05)
        pool.terminate()
    print(f'{name}: {len(done)} structures, {sum(r[0] < 500 for r in done)} with the right instructions; best {done[0][0]}')
    for k in sizes:
        q = {}
        for r in done: q.setdefault(r[2].get(k), []).append(r[0])
        print(' ', k, ' | '.join(f'{v}: {min(x)} ({len(x)})' for v, x in sorted(q.items(), key=lambda z: (z[0] is None, z[0]))))
    for r in done[:4]: print(r[0], 'compiled', r[1], r[2], {k: tuple(hex(z) for z in v) for k, v in list(r[4].items())[:24]})
