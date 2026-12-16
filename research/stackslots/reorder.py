"""Compute the best declaration order for EVERY stored version of a function whose instructions are right, and for their single edits.

  python research/stackslots/reorder.py VA,VA.. --minutes 8 [--jobs 10] [--seconds 3] [--edits 2] [--out build/reorder]

order.py answers for one version. camera_check_walls_ was exact under 17 computed orders of one stored version while the search went on from others: a version with one wrong home is no better than one with six if the order
can repair the six. So all structures are compared by what they can reach. Versions that differ only in the order of their declarations count once; those with the fewest wrong homes come first."""
import argparse, json, os, random, re, sys, time
from multiprocessing import Pool
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2]/'tools')]

def structure(body):
    """The body with its declarations at the top as a sorted list."""
    lines = body.split('\n'); k = 1
    while k < len(lines) and (not lines[k].strip() or re.match(r'\s*(?!return\b|goto\b)(?:(?:unsigned|struct|const)\s+)?[A-Za-z_]\w*[\s*]+[A-Za-z_][\w\s,*\[\]]*;\s*$', lines[k])): k += 1
    top = [(m[1].replace(' ', ''), d.replace(' ', '')) for l in lines[1:k] if (m := re.match(r'\s*((?:(?:unsigned|struct|const)\s+)?[A-Za-z_]\w*)[\s]*(.*);', l)) for d in m[2].split(',')]
    return repr(sorted(top))+re.sub(r'\s+', ' ', '\n'.join(lines[k:]))

def start(spec, out, seconds):
    global S, OUT, SEC
    import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)
    import bsearch as B
    S, OUT, SEC = spec, Path(out), seconds; B.start(spec)

def wrong(bodies):
    """[(wrong homes, body)] of the bodies that have the right instructions."""
    import bsearch as B, forms as F
    u, out = B.UNIT, []
    rows = B.compile_batch(bodies, True)
    for i, r in rows.items():
        g = B.CODE.get(r[0])
        m = F.displaced(u.want, g) if g else None
        if m is not None: out.append((m, bodies[i]))
    return out

def edits(body):
    import bsearch as B
    kids = list(B.children(body)); random.Random(1).shuffle(kids); out = []
    for k in range(0, min(1500, len(kids)), B.BATCH): out += wrong(kids[k:k+B.BATCH])
    return out

def solve(item):
    import order as O
    seed, body = item
    try: best, ok, real, new, M = O.reach(S, OUT/f't{os.getpid()}', body, SEC, seed)
    except (Exception, SystemExit) as e: return 998, 9999, body, body, str(e)[-200:]
    return best+(0 if ok else 500), real, new, body, str({k: (-x, -y) for k, (x, y) in M.wrong(M.best).items()})

def main():
    import missing, best_bodies, bsearch as B
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('only'); ap.add_argument('--minutes', type=float, default=8)
    ap.add_argument('--jobs', type=int, default=10); ap.add_argument('--seconds', type=float, default=3); ap.add_argument('--edits', type=int, default=2); ap.add_argument('--out', type=Path, default=Path('build/reorder')); a = ap.parse_args()
    work = json.loads(Path('build/p4/work.json').read_text()); only = a.only.split(','); found = best_bodies.scan([work[v]['name'].rstrip('_') for v in only]); old = missing.renames()
    for va in only:
        w = work[va]; name = w['name']; src = Path('build/best')/f'{va}.c'; spec = (w['tu'], str(src if src.is_file() else w['tu']), name, int(va, 16)); out = a.out/va; out.mkdir(parents=True, exist_ok=True); t0 = time.time()
        B.start(spec); u = B.UNIT; texts = [u.src[u.h+len(u.head):u.b]]+[b for b, _ in missing.versions(va, u.name, found[name.rstrip('_')], old)]
        seen, queue, done = set(), [], []
        def admit(rows):
            for n, b in rows:
                s = structure(b)
                if s not in seen: seen.add(s); queue.append((n, len(queue), b))
            queue.sort()
        with Pool(a.jobs, start, (spec, str(out), a.seconds)) as pool:
            for rows in pool.imap_unordered(wrong, [texts[k:k+B.BATCH] for k in range(0, len(texts), B.BATCH)]): admit(rows)
            first = len(queue)
            for rows in pool.imap_unordered(edits, [b for *_, b in queue[:a.edits]]): admit(rows)
            print(f'{va} {name}: {len(texts)} versions, {first} structures with the right instructions, {len(queue)} with edits', flush=True); pending, seed = [], 0
            while (queue or pending) and time.time()-t0 < a.minutes*60 and not any(r[1] == 0 for r in done):
                while queue and len(pending) < a.jobs+2: seed += 1; pending.append(pool.apply_async(solve, ((seed, queue.pop(0)[2]),)))
                for p in [p for p in pending if p.ready()]:
                    pending.remove(p); r = p.get(); top = min((x[:2] for x in done), default=(1 << 30, 0)); done.append(r)
                    if r[:2] < top: print(f'  {time.time()-t0:4.0f}s {len(done)}: {r[0]} wrong homes, compiled score {r[1]} {r[4]}', flush=True); (out/'best.c').write_bytes(u.full(r[2]).encode('latin1'))
                time.sleep(.05)
            __import__("forms").stop(pool)
        count = {}
        for r in done: count[r[0]] = count.get(r[0], 0)+1
        print(f'  {len(done)} solved, wrong homes: count', dict(sorted(count.items())), 'EXACT' if any(r[1] == 0 for r in done) else '', flush=True)
        (out/'done.json').write_text(json.dumps(sorted(done, key=lambda r: r[:2])[:200]))

if __name__ == '__main__': main()
