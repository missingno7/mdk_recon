"""Search for the most natural source that still matches, starting from an exact variant.

  python tools/bsearch_polish.py src/main/x.c func_=00401234 EXACT.c [...] [--minutes 4] [--jobs 12]

Uses the bsearch edits, but ranks states by a readability cost. Exact objects are preferred; a state a few
bytes off is kept as a stepping stone. The cost is only a ranking aid: read the result before using it.
"""
import argparse
import random
import re
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import bsearch as B
import bsearch_ops

CAST = re.compile(r'\(\s*(?:unsigned|signed|int|float|double|short|long|char|byte)[\w ]*\**\s*\)')


ROOT = None


def features(body):
    s = bsearch_ops.strip_comments(body)
    return (Counter(re.findall(r'\w+|->|\+\+|--|[^\w\s]', s)),
            Counter(x for x in (re.sub(r'\s+', '', l) for l in s.split('\n')) if x))


def cost(body):
    s = re.sub(r'\s+', ' ', bsearch_ops.strip_comments(body))
    bag, lines = features(body)
    c = sum(((bag-ROOT[0])+(ROOT[0]-bag)).values())+3*sum(((lines-ROOT[1])+(ROOT[1]-lines)).values())
    c += 8*len(CAST.findall(s))
    c += 25*len(re.findall(r'[;{}] ?\{', s[1:]))                                  # bare block
    c += 12*len({m for m in re.findall(r'\b(?:value|temp|current|saved)\b', s)})
    c += 4*len(re.findall(r'\b(?:value|temp|current|saved)\b', s))
    c += 6*len(re.findall(r'[-+]= 1\b|\b\d+ [<>=!]=? ?[A-Za-z(]|\(\w+\) ?[-+*/<>=]', s))
    c += 10*len(re.findall(r'(\b[\w.>\[\]-]+) = \1 [-+*/&|]', s))
    c += 10*len(re.findall(r'if \(([^;{}]*)\) do \{', s))
    return c


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('tu')
    ap.add_argument('target')
    ap.add_argument('exact', nargs='+')
    ap.add_argument('--root', help='source to stay close to (default: the TU)')
    ap.add_argument('--minutes', type=float, default=4)
    ap.add_argument('--jobs', type=int, default=12)
    ap.add_argument('--beam', type=int, default=48)
    ap.add_argument('--show', type=int, default=4)
    a = ap.parse_args()
    name, va = a.target.rsplit('=', 1)
    spec = (a.tu, a.exact[0], name, int(va, 16))
    B.start(spec)
    u = B.UNIT
    global ROOT
    ROOT = features(u.body(Path(a.root or a.tu).read_bytes().decode('latin1').replace('\r\n', '\n')))
    roots = [u.body(Path(p).read_bytes().decode('latin1').replace('\r\n', '\n')) for p in a.exact]
    good = {i: r for i, r in B.compile_batch(roots).items() if r[2] == 0}
    if not good:
        raise SystemExit('no exact input')
    states = {roots[i]: (cost(roots[i]), 0) for i in good}
    first = min(states.values())[0]
    near, expanded = {}, set()
    t0, rng, total = time.time(), random.Random(1), 0
    with ProcessPoolExecutor(a.jobs, initializer=B.start, initargs=(spec,)) as pool:
        while time.time()-t0 < a.minutes*60:
            todo = sorted((b for b in states if b not in expanded),
                          key=lambda b: states[b][0]+(20+states[b][1] if states[b][1] else 0)+rng.random())
            if not todo:
                break
            for f in as_completed([pool.submit(B.expand, (b, 400, rng.random(), False, 0)) for b in todo[:a.beam]]):
                parent, res, n, _ = f.result()
                expanded.add(parent)
                total += n
                for body, label, key, size, score, nb, d, *_ in res:
                    if body in states or score > 60:
                        continue
                    if score:
                        near[key] = near.get(key, 0)+1
                        if near[key] > 4:
                            continue
                    states[body] = (cost(body), score)
    exact = sorted((v[0], b) for b, v in states.items() if not v[1])
    work = Path(a.exact[0]).parent
    print(f'{name}: {total} variants, {len(exact)} exact spellings, cost {first} -> {exact[0][0]}')
    root = u.src.split('\n')
    for i, (c, b) in enumerate(exact[:a.show], 1):
        status, lost, _ = B.confirm(u, u.full(b), work)
        p = work/f'polish{i}.c'
        p.write_bytes(u.full(b).encode('latin1'))
        print(f'{p.as_posix()} cost {c} {status} lost {lost}')


if __name__ == '__main__':
    main()
