"""One round of "reason, then search": score hand-written bodies of one function, search from the best of them, report briefly.

  python tools/round.py VA VARIANTS [VARIANTS ...] --lane NAME [--minutes 2] [--jobs 3] [--top 2] [--lines 40]
  python tools/round.py VA --lane NAME                 only search from the best body so far
  python tools/round.py VA --lane NAME --context COPY.c [VARIANTS]   start from a full file copy whose declarations you changed

VARIANTS: text files with one or more bodies `{ ... }`, separated by a line `=====`. The first comment of a body is its label. A good
batch has 5 to 30 bodies that test different causes (structure, types, statement shape), not spellings: the search does spellings and
orders. Bodies already tried in this lane are skipped. The search starts from the --top best new bodies even when they score worse than
the best so far: a body closer to the original source often does at first.

build/lanes/NAME/state/VA/ keeps best.c, tried.jsonl and the searches. An exact body is checked in the real file with every accepted
neighbour protected and written to build/lanes/NAME/exact/VA.c. Diagnostic only: src and config are never written, and only
tools/promote.py proves a match. Idea and layout from rayman_recon.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bsearch as B
from bsearch_try import differences
from packet import BEST, entry
from permute_edits import bounds


def read(p):
    return Path(p).read_bytes().decode('latin1').replace('\r\n', '\n')


def sha(body):
    return hashlib.sha1(re.sub(r'\s+', ' ', body).encode('latin1', 'replace')).hexdigest()[:10]


def label(body, i):
    m = re.match(r'\s*\{?\s*/\*(.*?)\*/', body, re.S)
    return ' '.join(m[1].split())[:70] if m else f'#{i}'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('va')
    ap.add_argument('variants', nargs='*')
    ap.add_argument('--lane', required=True)
    ap.add_argument('--context', type=Path, help='full file copy with changed declarations; becomes the new starting file')
    ap.add_argument('--minutes', type=float, default=2)
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--top', type=int, default=2)
    ap.add_argument('--lines', type=int, default=40)
    a = ap.parse_args()
    if not re.fullmatch(r'\w+', a.lane):
        raise SystemExit('--lane is a plain name')
    va, root_dir = f'{int(a.va, 16):08x}', Path.cwd()
    e, lane = entry(va), Path('build/lanes')/a.lane
    work = lane/'state'/va
    work.mkdir(parents=True, exist_ok=True)
    best = work/'best.c'
    if a.context:
        if best.exists():
            shutil.copyfile(best, work/f'before_{len(list(work.glob("before_*.c")))}.c')
        shutil.copyfile(a.context, best)
    elif not best.exists():
        shutil.copyfile(BEST/f'{va}.c', best)
    B.start((e['tu'], best, e['name'], int(va, 16)))
    u = B.UNIT
    root = u.src[u.h+len(u.head):u.b]
    log = work/'tried.jsonl'
    tried = {json.loads(x)['sha'] for x in log.read_text('utf-8').splitlines()} if log.exists() else set()
    rounds = len({p.name.split('_')[0] for p in work.glob('r[0-9]*')})+1
    base = B.compile_batch([root]).get(0)
    if not base:
        raise SystemExit('the best body so far does not compile in the batch')
    print(f"{va} {e['name']} round {rounds}: best so far {base[2]} (bytes {base[3]}, distance {base[4]}, size {base[1]}/{u.size})")
    bodies = []
    for f in a.variants:
        for x in re.split(r'\n=====[ \t]*\n', read(f)):
            x = x.strip('\n')
            if x.strip() and sha(x) not in tried:
                i, j = (x.index('{'), x.rindex('}')+1) if x.lstrip()[:1] in '{/' else bounds(x, u.name)
                tried.add(sha(x))
                bodies.append((label(x, len(bodies)), x[i:j]))
    rows = {}
    for i in range(0, len(bodies), B.BATCH):
        for j, r in B.compile_batch([b for _, b in bodies[i:i+B.BATCH]]).items():
            rows[i+j] = r
    with open(log, 'a', encoding='utf-8') as f:
        for i, (n, b) in enumerate(bodies):
            r = rows.get(i)
            f.write(json.dumps(dict(sha=sha(b), label=n, score=r and r[2], distance=r and r[4], round=rounds))+'\n')
    order = sorted(rows, key=lambda i: rows[i][2])
    for i in order[:15]:
        r = rows[i]
        print(f'  {r[2]:5d} bytes {r[3]:4d} distance {r[4]:4d} size {r[1]}  {bodies[i][0]}')
    bad = [bodies[i] for i in range(len(bodies)) if i not in rows]
    if bad:
        print(f'  rejected (no compile, or reads a local before it is set): {len(bad)}:', '; '.join(n for n, _ in bad[:6]))
    starts, seen = [], set()
    for i in order:                                                        # the same object twice is one start
        if rows[i][0] not in seen and len(starts) < a.top:
            seen.add(rows[i][0])
            starts.append(bodies[i])
    if not bodies:
        starts = [('best so far', root)]
    top, winner = base[2], root

    def search(job):
        k, (n, body) = job
        d = work/f'r{rounds}_{k}'
        d.mkdir(exist_ok=True)
        (d/'start.c').write_bytes(u.full(body).encode('latin1'))
        p = subprocess.run([sys.executable, 'tools/bsearch.py', e['tu'], f"{e['name']}={va}", '--src', str(d/'start.c'), '--minutes', str(a.minutes),
                            '--jobs', str(max(1, a.jobs//max(1, len(starts)))), '--out', str(work), '--key', d.name, '--seed', str(rounds)],
                           capture_output=True, text=True, cwd=root_dir, creationflags=getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0))
        if p.returncode:
            return n, None, d, (p.stderr.strip().splitlines() or ['?'])[-1][:160]
        return n, json.loads((d/'report.json').read_text()), d, ''

    exact = None
    if a.minutes > 0 and starts:
        with ThreadPoolExecutor(len(starts)) as ex:
            done = list(ex.map(search, enumerate(starts)))
        for n, rep, d, err in done:
            if not rep:
                print(f'  search from "{n}" failed: {err}')
                continue
            print(f"  search {rep['baseline'][0]} -> {rep['best']} ({rep['variants']} variants) from \"{n}\"; edits:", ' | '.join(rep['top'][0]['edits'])[:260])
            hits = sorted(d.glob('hit*.c'))
            exact = exact or (hits and u.body(read(hits[0]))) or None
            found = next(iter(hits), d/'best.c')
            if rep['best'] < top and found.exists():
                top, winner = rep['best'], u.body(read(found))
            (d/'pool.json').unlink(missing_ok=True)
    if order and rows[order[0]][2] < top:
        top, winner = rows[order[0]][2], bodies[order[0]][1]
    if top == 0 and not exact:
        (work/'confirm').mkdir(exist_ok=True)
        status, lost, _ = B.confirm(u, u.full(winner), work/'confirm')
        print(f'  in the real file: {status}, lost {lost}')
        exact = winner if status == 'STRICT' and not lost else None
    if exact:
        winner = exact
    if winner != root:
        best.write_bytes(u.full(winner).encode('latin1'))
    if exact:
        (lane/'exact').mkdir(exist_ok=True)
        (lane/'exact'/f'{va}.c').write_bytes(u.full(exact).encode('latin1'))
        print(f"DONE {va} {e['name']} is exact: build/lanes/{a.lane}/exact/{va}.c. If the body came from the search, rewrite it as the natural C a person "
              'would write, test that with --minutes 0, then take the next function.')
        return
    print(f'best now {top}'+(f' (was {base[2]})' if top < base[2] else ', unchanged')+f'. Body: {best.as_posix()}')
    if a.lines:
        r = B.compile_batch([winner], code=True).get(0)
        text = differences(u, B.CODE[r[0]]) if r else []
        print('\n'.join(text[:a.lines]+([f'  ... {len(text)-a.lines} more lines'] if len(text) > a.lines else [])))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
