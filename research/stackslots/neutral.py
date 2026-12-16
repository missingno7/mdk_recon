"""Which single natural edits leave the instructions alone and change what the best declaration order can reach?

  python research/stackslots/neutral.py TU func_=VA FILE.c [--minutes 8] [--jobs 16] [--write DIR]

Takes every edit of tools/bsearch.py, keeps those whose instructions are still right, traces them and gives each its best order (order.py)."""
import argparse, os, random, re, shutil, sys, time, collections
from multiprocessing import Pool
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2]/'tools')]

def start(spec, out, seconds):
    global S, OUT, SEC
    import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)
    import bsearch as B
    S, OUT, SEC = spec, Path(out), seconds; B.start(spec)

def filter_job(part):
    import bsearch as B, forms as F
    u = B.UNIT; got = {}; sc = u.score
    def keep(g, n=()):
        v = sc(g, n); got[(v[0], v[1])] = F.displaced(u.want, g) is not None; return v
    u.score = keep
    try: r = B.compile_batch([b for b, _ in part])
    finally: u.score = sc
    return [(part[j][0], part[j][1], v[2]) for j, v in r.items() if got.get((v[2], v[3])) or not v[2]]

def job(item):
    import bsearch as B, order as O, numpy as np
    body, label, score = item; u = B.UNIT
    try: best, ok, real, new, M = O.reach(S, OUT/f't{os.getpid()}', body, SEC, 7)
    except (Exception, SystemExit) as e: return 998, label, score, None, body
    return best+(0 if ok else 500), label, real, len(M.r['before']), new

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for x in ('tu', 'target', 'file'): ap.add_argument(x)
    ap.add_argument('--extra', help='file with lines OLD => NEW: more edits'); ap.add_argument('--write', default='build/p4/w9/nt'); ap.add_argument('--minutes', type=float, default=8); ap.add_argument('--jobs', type=int, default=16); ap.add_argument('--seconds', type=float, default=3)
    a = ap.parse_args(); name, va = a.target.rsplit('=', 1); spec = (a.tu, a.file, name, int(va, 16)); out = Path(a.write); out.mkdir(parents=True, exist_ok=True)
    import bsearch as B
    start(spec, a.write, a.seconds); u = B.UNIT; root = u.src[u.h+len(u.head):u.b]; t0 = time.time()
    kids = [(root, '(as it is)')]
    if a.extra:
        for l in Path(a.extra).read_text().splitlines():
            if ' => ' in l:
                x, y = l.split(' => '); x, y = x.replace('\\n', '\n'), y.replace('\\n', '\n')
                for m in re.finditer(re.escape(x), root): kids.append((root[:m.start()]+y+root[m.end():], f'{x.strip()} => {y.strip()} @{root.count(chr(10), 0, m.start())}'))
    else: kids += list(B.children(root).items())
    with Pool(a.jobs, start, (spec, a.write, a.seconds)) as p:
        ok = [x for r in p.imap_unordered(filter_job, [kids[i:i+60] for i in range(0, len(kids), 60)]) for x in r]
        print(f'{len(kids)} edits, {len(ok)} keep the instructions, {time.time()-t0:.0f}s', flush=True)
        random.Random(1).shuffle(ok); ok.sort(key=lambda x: x[1] != '(as it is)'); R = []
        it = p.imap_unordered(job, ok)
        for _ in ok:
            try: R.append(it.next(max(1, a.minutes*60-(time.time()-t0))))
            except Exception: break
        p.terminate()
    base = next((r for r in R if r[1] == '(as it is)'), None); print('traced', len(R), '; as it is:', base and base[:4]); print('names in the list:', collections.Counter(r[3] for r in R)); print('wrong homes:', sorted(collections.Counter(r[0] for r in R).items()))
    R.sort(key=lambda r: (r[0], r[2])); print('wrong homes predicted, edit, compiled score, names')
    for i, r in enumerate(R[:30]): print(*r[:4]); (out/f'n{i}.c').write_bytes(u.full(r[4]).encode('latin1'))
