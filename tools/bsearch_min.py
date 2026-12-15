"""Reduce a bsearch hit to the smallest change from the starting source that still matches.

  python tools/bsearch_min.py src/main/x.c func_=00401234 build/bsearch/00401234/hit1.c [--src start.c]

Token-level hunks between the two bodies are reverted one at a time, then in pairs, while the batch
object stays exact. The result is confirmed by a full-TU rebuild with peers protected.
"""
import argparse
import difflib
import itertools
import re
import sys
from pathlib import Path

import bsearch as B

TOK = re.compile(r'\s+|\w+|->|[-+*/%&|^<>=!]=|&&|\|\||\+\+|--|<<|>>|.', re.S)


def hunks(a, b):
    """Opcodes of the non-space tokens, with whitespace glued to the following token."""
    s = lambda t: re.findall(r'\s*(?:\w+|->|\+\+|--|&&|\|\||[-+*/%&|^<>=!]=|\S)|\s+$', t)
    x, y = s(a), s(b)
    kx, ky = [w.strip() for w in x], [w.strip() for w in y]
    return x, y, [o for o in difflib.SequenceMatcher(None, kx, ky, autojunk=False).get_opcodes()]


def build(x, y, ops, keep):
    out = []
    for n, (op, l, r, u, v) in enumerate(ops):
        out += x[l:r] if op == 'equal' or n not in keep else y[u:v]
    return ''.join(out)


def exact(bodies):
    good = set()
    for i in range(0, len(bodies), B.BATCH):
        for j, r in B.compile_batch(bodies[i:i+B.BATCH]).items():
            if r[2] == 0:
                good.add(i+j)
    return good


def reduce(root, hit):
    best, cost = hit, None
    while True:
        x, y, ops = hunks(root, best)
        live = [n for n, o in enumerate(ops) if o[0] != 'equal']
        size = lambda keep: sum(ops[n][2]-ops[n][1]+ops[n][4]-ops[n][3] for n in keep)
        tries = []
        for k in (1, 2, 3):
            if k == 3 and len(live) > 18:
                break
            tries += [tuple(n for n in live if n not in c) for c in itertools.combinations(live, k)]
        # contiguous runs, for moved blocks
        tries += [tuple(live[:i]+live[j:]) for i in range(len(live)) for j in range(i+4, len(live)+1)]
        tries = sorted(set(tries), key=size)[:20000]
        bodies = [build(x, y, ops, set(t)) for t in tries]
        found = None
        for i in range(0, len(bodies), 2400):
            g = exact(bodies[i:i+2400])
            if g:
                found = i+min(g)
                break
        if found is None or bodies[found] == best:
            return best, size(live)
        if cost is not None and size(tries[found]) >= cost:
            return best, cost
        best, cost = bodies[found], size(tries[found])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('tu')
    ap.add_argument('target')
    ap.add_argument('hits', nargs='+')
    ap.add_argument('--src')
    a = ap.parse_args()
    name, va = a.target.rsplit('=', 1)
    B.start((a.tu, a.src or a.tu, name, int(va, 16)))
    u = B.UNIT
    root = u.src[u.h+len(u.head):u.b]
    res = []
    for h in a.hits:
        body = u.body(Path(h).read_bytes().decode('latin1').replace('\r\n', '\n'))
        b, cost = reduce(root, body)
        res.append((cost, b, h))
    res.sort(key=lambda r: r[0])
    work = Path(a.hits[0]).parent
    for i, (cost, b, h) in enumerate(res[:4], 1):
        status, lost, _ = B.confirm(u, u.full(b), work)
        p = work/f'min{i}.c'
        p.write_bytes(u.full(b).encode('latin1'))
        print(f'## {p.as_posix()} cost {cost} {status} lost {lost} (from {h})')
        print('\n'.join(l for l in difflib.unified_diff(root.split('\n'), b.split('\n'), lineterm='', n=1))[:6000])


if __name__ == '__main__':
    main()
