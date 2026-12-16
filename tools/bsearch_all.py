"""Keep bsearch running over many functions, giving time to the ones that improve.

  python tools/bsearch_all.py WORK.json --hours 2 [--par 4] [--jobs 8] [--slice 5] [--out build/bsearch/all]

WORK.json: {"va": {"tu": ..., "name": public name, "src": ..., "dist": ...}}. Files dropped into
candidates/<lane>/ready/<va>.c (full TU copies) are picked up as additional starting points. State is kept in OUT, so a run can be
stopped and started again. A file OUT/<key>/rejected (with the reason) takes a wrong lead out. Functions with a hit (hit*.c or 3 bind*.c) are skipped.
"""
import argparse
import hashlib
import json
import os
import random
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('work')
    ap.add_argument('--hours', type=float, default=1)
    ap.add_argument('--par', type=int, default=4)
    ap.add_argument('--jobs', type=int, default=8)
    ap.add_argument('--slice', type=float, default=5)
    ap.add_argument('--out', type=Path, default=Path('build/bsearch/all'))
    ap.add_argument('--no-drafts', action='store_true', help='only the starting points of WORK.json, not candidates/*/ready')
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    work = json.loads(Path(a.work).read_text())
    book = a.out/'book.json'
    base = dict(work)
    runs = json.loads(book.read_text()) if book.exists() else {}
    os.environ['CC_TIMEOUT'] = '900'                                   # at low priority a compile may wait long
    lock, busy, t0 = threading.Lock(), set(), time.time()

    accepted = set()

    def done(key):
        return key[:8] in accepted or (a.out/key/'rejected').exists() or any(any(d.glob('hit*.c')) or len(list(d.glob('bind?.c'))) >= 3 for d in a.out.glob(key[:8]+'*') if d.is_dir())

    def pickup():
        accepted.clear()
        accepted.update(f['va'] for t in json.loads(Path('recovery.json').read_text())['tus'].values()
                        for f in t['functions'].values())
        for p in () if a.no_drafts else Path('candidates').glob('*/ready/*.c'):
            va = p.stem[:8]
            if va not in base:
                continue
            tag = hashlib.sha1(p.read_bytes()).hexdigest()[:6]
            key = f'{va}-{tag}'
            if key not in work:
                d = a.out/key
                d.mkdir(exist_ok=True)
                if not (d/'start.c').exists():
                    (d/'start.c').write_bytes(p.read_bytes())          # lanes may overwrite their file
                    (d/'lane').write_text(p.parts[1])
        for d in a.out.glob('*-*'):
            if d.name not in work and (d/'start.c').exists() and d.name[:8] in base:
                lane = (d/'lane').read_text() if (d/'lane').exists() else '?'
                work[d.name] = dict(base[d.name[:8]], src=(d/'start.c').as_posix(), dist=0, lane=lane,
                                    time=(d/'start.c').stat().st_mtime)

    def priority(va):
        """Untried first, then expected relative gain per slice, then small scores."""
        r = runs.get(va, [])
        best = lambda k: runs[k][-1]['to'] if runs.get(k) else work[k].get('dist', 500)*4
        if '-' not in va and any(k != va and k[:8] == va and best(k) < best(va) for k in work):
            return 0                                                   # a lane rebuilt it
        if '-' in va and not r and any(work[k].get('lane') == work[va]['lane'] and work[k]['time'] > work[va]['time']
                                       for k in work if k != va and k[:8] == va[:8] and '-' in k):
            return 0                                                   # the lane has a newer draft
        if not r:
            return 1000-work[va].get('dist', 500)/100
        last = r[-1]
        gain = (last['from']-last['to'])/max(1, last['from'])
        prev = (r[-2]['from']-r[-2]['to'])/max(1, r[-2]['from']) if len(r) > 1 else gain
        near = 60/(60+last['to'])
        return (0.02+max(gain, prev/2))*(0.3+near)*random.uniform(0.7, 1.3)/(1+0.15*len(r))

    def loop():
        while time.time()-t0 < a.hours*3600:
            with lock:
                pickup()
                todo = [v for v in work if v not in busy and not done(v)]
                if not todo:
                    break
                va = max(todo, key=priority)
                busy.add(va)
            w = work[va]
            n = len(runs.get(va, []))
            r = subprocess.run([sys.executable, 'tools/bsearch.py', w['tu'], f"{w['name']}={va[:8]}", '--src', w['src'],
                                '--minutes', str(a.slice*(1+min(n, 3)/2)), '--jobs', str(a.jobs), '--seed', str(n+1),
                                '--out', str(a.out), '--key', va], capture_output=True, text=True,
                               creationflags=getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0))     # its workers and compilers inherit it
            with open(a.out/(va+'.log'), 'a') as f:
                f.write(r.stdout+r.stderr[-1500:])
            try:
                rep = json.loads((a.out/va/'report.json').read_text()) if not r.returncode else None
            except OSError:
                rep = None
            with lock:
                busy.discard(va)
                past = runs[va][-1]['to'] if runs.get(va) else int((w.get('dist') or 500)*4)       # a failed run is no progress
                row = dict({'from': rep['seeded'], 'to': rep['best']}, variants=rep['variants'], seconds=rep['seconds']) \
                    if rep else {'from': past, 'to': past, 'error': (r.stderr.strip().split('\n') or [''])[-1][:200]}
                runs.setdefault(va, []).append(row)
                book.write_text(json.dumps(runs, indent=1))
                print(time.strftime('%H:%M'), va, w['name'], f"run {n+1}", row['from'], '->', row['to'],
                      'DONE' if done(va) else '', row.get('error', ''), flush=True)

    with ThreadPoolExecutor(a.par) as ex:
        for f in [ex.submit(loop) for _ in range(a.par)]:
            f.result()


if __name__ == '__main__':
    main()
