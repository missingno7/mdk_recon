"""Batched source search. Many renamed variants of one function per compile.

Diagnostic only: a hit is reported only after a normal full-TU gate.rebuild with every peer protected,
and publication still goes through promote.py. Variants are appended to the unmodified TU behind #line
directives, so __LINE__ and the preceding context are unchanged.

  python tools/bsearch.py src/main/x.c func_=00401234 [--src candidate.c] [--minutes 5] [--jobs 12]
"""
import argparse
import difflib
import hashlib
import json
import os
import random
import re
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
from pathlib import Path

import capstone

import cc
import compare
import gate
import omf
import pe
import permute
import symbols
import bsearch_ops
from common import INFRA, SRC, load_json
from permute_build import Compiler
from permute_edits import bounds, catalogue, clean

BATCH = 120
SLOT = re.compile(r'R - 0x[0-9a-f]+')                                 # a moved stack home is one cheap difference


def header_start(src, name, brace):
    blank = lambda m: re.sub(r'[^\n]', ' ', m[0])
    text = re.sub(r'(?m)^[ \t]*#(?:[^\n]*\\\n)*[^\n]*', blank, bsearch_ops.strip_comments(src[:brace]))
    i = max(text.rfind(c, 0, text.rfind(name)) for c in ';}')+1
    return i+re.match(r'\s*', text[i:]).end()


@lru_cache(maxsize=4096)
def decode(data):
    """Instructions with branch distances dropped, so a size change elsewhere does not count twice."""
    out = []
    for raw, m, op in permute.instructions(data):
        if m[0] == 'j' or m == 'call' and raw[:1] == b'\xe8' or m.startswith('loop'):
            raw, op = m, ''
        out.append((raw, m, SLOT.sub('slot', op)))
    return out


class Unit:
    """Everything a worker needs. One per (tu, source, function)."""
    def __init__(self, tu, path, target, va):
        self.tu, self.path, self.target, self.va = tu, Path(path).resolve(), target, va
        self.src = self.path.read_bytes().decode('latin1').replace('\r\n', '\n')
        self.name = permute.source_name(self.src, target)
        a, b = bounds(self.src, self.name)
        self.h = header_start(self.src, self.name, a)
        self.b = b
        self.line = self.src.count('\n', 0, self.h)+1
        self.head = self.src[self.h:a]
        funcs = {f['va']: f for f in load_json(compare.ROOT/'config/functions.json')['functions']} \
            if hasattr(compare, 'ROOT') else {f['va']: f for f in load_json('config/functions.json')['functions']}
        self.size = funcs[f'{va:08x}']['size']
        img = pe.load()
        want = bytearray(img.read_va(va, self.size))
        sites = img.reloc_sites()
        md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
        for k in range(self.size):
            if va+k in sites:
                want[k:k+4] = b'\0\0\0\0'
        raw = img.read_va(va, self.size)
        for i in md.disasm(raw, va):
            if raw[i.address-va] in (0xe8, 0xe9) and i.size == 5:
                t = int(i.op_str, 16)
                if not va <= t < va+self.size:
                    want[i.address-va+1:i.address-va+5] = b'\0\0\0\0'
        self.want = bytes(want[:self.size])

    def body(self, text):
        a, b = bounds(text, self.name)
        return text[a:b]

    def full(self, body):
        return self.src[:self.h]+self.head+body+self.src[self.b:]

    def score(self, got):
        """(score, differing bytes, aligned distance, bit mask of original instructions reproduced)."""
        a, b = decode(self.want), decode(got)
        if got == self.want:
            return 0, 0, 0, (1 << len(a))-1
        n = sum(x != y for x, y in zip(self.want, got))+abs(len(got)-self.size)
        lo = 0
        while lo < min(len(a), len(b)) and a[lo] == b[lo]:
            lo += 1
        hi = 0
        while hi < min(len(a), len(b))-lo and a[-1-hi] == b[-1-hi]:
            hi += 1
        mask = (1 << lo)-1 | ((1 << hi)-1) << len(a)-hi
        d = 0
        for op, l, r, u, v in difflib.SequenceMatcher(None, a[lo:len(a)-hi], b[lo:len(b)-hi], autojunk=False).get_opcodes():
            if op == 'equal':
                mask |= (1 << r-l)-1 << lo+l
                continue
            d += abs((r-l)-(v-u))*6
            for p, q in zip(a[lo+l:lo+r], b[lo+u:lo+v]):
                d += 1 if p[1:] == q[1:] else 3 if p[1] == q[1] else 6
        return d*4+min(n, 4*d+40)+2*abs(len(got)-self.size), n, d, mask


UNIT = None
CC = None
CODE = {}                                                              # object key -> bytes, when asked for


def start(args):
    global UNIT, CC
    UNIT = Unit(*args)
    CC = Compiler(cc.profile(cc.default_profile(UNIT.tu)))


def compile_batch(bodies, code=False):
    """Return {index: (key, size, score, n, d)} for the bodies that compile."""
    u = UNIT
    live = list(range(len(bodies)))
    head = re.sub(r'\b(static|__inline|inline)\b', '', u.head)
    out = {}
    if 'static' in u.head.split():
        pass
    for _ in range(12):
        if not live:
            return out
        parts = [u.src, '\n']
        for i in live:
            h = re.sub(r'\b'+re.escape(u.name)+r'\b', f'zv{i:05d}', head)
            parts.append(f'\n#line {u.line} "zv{i:05d}.c"\n{h}{bodies[i]}\n')
        parts.append('\nvoid zvend(void) {}\n')               # the last copy needs its inter-function padding too
        (INFRA/'cc').mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='b', dir=INFRA/'cc') as td:
            class L:
                tu, path, input = u.tu, u.path, u.path.parent
            obj, err = CC.compile(L, Path(td), ''.join(parts).encode('latin1'))
            if obj is None:
                errs = Path(td)/(Path(u.tu).stem+'.err')
                text = err+(errs.read_text('latin1') if errs.exists() else '')
                if os.environ.get('BSEARCH_DEBUG'):
                    print(text[:1500])
                bad = {int(x) for x in re.findall(r'zv(\d{5})\.c\(\d+\): Error', text)}
                if not bad:
                    if len(live) == 1:
                        return out
                    half = len(live)//2
                    for part in (live[:half], live[half:]):
                        for j, r in compile_batch([bodies[k] for k in part], code).items():
                            out[part[j]] = r
                    return out
                live = [i for i in live if i not in bad]
                continue
            mod, _ = omf.parse_module(obj.read_bytes())
        break
    else:                                                              # the compiler stops after 20 errors
        step = max(1, len(live)//8)
        for k in range(0, len(live), step):
            part = live[k:k+step]
            for j, r in compile_batch([bodies[i] for i in part], code).items():
                out[part[j]] = r
        return out
    fx = {}
    for f in mod.fixups:
        fx.setdefault(f.seg, []).append(f.off)
    seen = {}
    for si, seg in enumerate(mod.segments):
        if not seg or not compare.code(seg):
            continue
        pub = sorted((o, n) for n, i, o, l in mod.publics if i == si)
        offs = sorted(fx.get(si, []))
        data = bytearray(seg.data)
        for o in offs:
            data[o:o+4] = b'\0\0\0\0'
        for k, (o, n) in enumerate(pub):
            m = re.match(r'_?zv(\d{5})', n)
            if not m:
                continue
            e = pub[k+1][0] if k+1 < len(pub) else seg.size
            got = bytes(data[o:e])
            while len(got) > u.size and got[-1] == 0:
                got = got[:-1]
            if len(got) < u.size and not any(u.want[len(got):]) and u.size-len(got) < 4:
                got += bytes(u.size-len(got))
            key = hashlib.sha1(got).digest()[:10]
            if key not in seen:
                seen[key] = (key, len(got), *u.score(got))
                if code:
                    CODE[key] = got
            out[int(m[1])] = seen[key]
    return out


def children(body):
    """All single-edit successors of one body."""
    u = UNIT
    text = u.full(body)
    out = {}
    lo, hi = u.h, u.h+len(u.head)+len(body)
    try:
        edits = [e for e in catalogue(text, u.name) if e.start >= lo and e.end <= hi]
    except (ValueError, IndexError, TypeError, RuntimeError):      # the old catalogue rejects some bodies
        edits = []
    for e in edits:
        try:
            out.setdefault(u.body(e.apply(text)), e.label)
        except ValueError:
            pass
    for label, b in bsearch_ops.edits(text, u.name, body):
        out.setdefault(b, label)
    out.pop(body, None)
    return out


def merge(root, a, b):
    """Both sets of line changes relative to root. Where they overlap, a wins."""
    x, y, z = (t.split('\n') for t in (root, a, b))
    ops = lambda p: [o for o in difflib.SequenceMatcher(None, x, p, autojunk=False).get_opcodes() if o[0] != 'equal']
    ha = [(l, r, y[u:v]) for _, l, r, u, v in ops(y)]
    hb = [(l, r, z[u:v]) for _, l, r, u, v in ops(z)]
    hb = [h for h in hb if not any(h[0] <= r and l <= h[1] for l, r, _ in ha)]
    out, last = [], 0
    for l, r, new in sorted(ha+hb, key=lambda h: h[:2]):
        out += x[last:l]+new
        last = r
    return '\n'.join(out+x[last:])


def cross(job):
    """Compile the merges of (root, a, b) triples."""
    kids = {}
    for root, a, b in job:
        m = merge(root, a, b)
        if m not in (a, b, root):
            kids.setdefault(m, a)
    kids = list(kids.items())
    r = compile_batch([k for k, _ in kids])
    return [(kids[j][0], kids[j][1], *v) for j, v in r.items()], len(kids)


def lexicase(pool, count, width, rng):
    """Pick states that are best on random subsets of the original instructions."""
    out = []
    for _ in range(count):
        live, order = pool, rng.sample(range(width), min(width, 60))
        for k in order:
            keep = [p for p in live if p[1] >> k & 1]
            live = keep or live
            if len(live) == 1:
                break
        out.append(min(live, key=lambda p: (p[2], rng.random()))[0])
    return out


def expand(job):
    body, limit, seed, homes = job
    rng = random.Random(seed)
    kids = list(children(body).items())
    if len(kids) > limit:
        kids = rng.sample(kids, limit)
    if homes:
        known = {b for b, _ in kids}
        kids += [(b, 'declaration shuffle') for b in set(bsearch_ops.shuffles(body, limit, rng)) if b not in known]
    res = []
    for i in range(0, len(kids), BATCH):
        part = kids[i:i+BATCH]
        r = compile_batch([b for b, _ in part])
        res += [(part[j][0], part[j][1], *v) for j, v in r.items()]
    return body, res, len(kids)


def baseline(body):
    return compile_batch([body]).get(0)


def confirm(u, text, work):
    """Independent full-TU check with peers protected."""
    state = symbols.ledger()
    claims = {n: int(f['va'], 16) for n, f in state['tus'].get(u.tu, {'functions': {}})['functions'].items()}
    at = dict(claims, **{u.target: u.va})
    p = work/Path(u.tu).name
    p.write_bytes(text.encode('latin1'))
    rows, _ = gate.rebuild(p, u.tu, None, gate.context(state), at)
    by = {r['name']: r['status'] for r in rows}
    lost = [n for n in claims if by.get(n) != 'STRICT']
    row = next((r for r in rows if r['name'] == u.target), {})
    return by.get(u.target), lost, row


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('tu')
    ap.add_argument('target', help='public_=VA')
    ap.add_argument('--src')
    ap.add_argument('--minutes', type=float, default=5)
    ap.add_argument('--jobs', type=int, default=12)
    ap.add_argument('--beam', type=int, default=60)
    ap.add_argument('--limit', type=int, default=600, help='children per state')
    ap.add_argument('--key', help='state directory name under --out')
    ap.add_argument('--fresh', action='store_true', help='ignore the saved pool')
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--out', type=Path, default=Path('build/bsearch'))
    a = ap.parse_args()
    name, va = a.target.rsplit('=', 1)
    spec = (a.tu, a.src or a.tu, name, int(va, 16))
    start(spec)
    u = UNIT
    work = a.out/(a.key or f'{spec[3]:08x}')
    work.mkdir(parents=True, exist_ok=True)
    base = baseline(u.src[u.h+len(u.head):u.b])
    if not base:
        raise SystemExit('baseline does not compile in the batch harness')
    t0 = time.time()
    rng = random.Random(a.seed)
    root = u.src[u.h+len(u.head):u.b]
    states = {root: (base[2], base[3], base[4], base[0], (), None)}   # body -> score,n,d,key,labels,parent
    masks = {root: base[5]}
    width = base[5].bit_length() or 1
    perkey = {base[0]: 1}
    expanded, total, hits, bound, best = set(), 0, [], [], base[2]
    print(f'{name} size {u.size} baseline size {base[1]} score {base[2]} bytes {base[3]} dist {base[4]}', flush=True)

    def admit(body, parent, label, key, size, score, nb, d, mask):
        nonlocal best
        if body in states or perkey.get(key, 0) >= 3:
            return
        perkey[key] = perkey.get(key, 0)+1
        states[body] = (score, nb, d, key, states[parent][4]+(label,), parent)
        masks[body] = mask
        if score < best:
            best = score
            print(f'  gen {gen} {time.time()-t0:5.0f}s {total} variants: score {score} bytes {nb} '
                  f'dist {d} <- {" | ".join(states[body][4])}', flush=True)
            (work/'best.c').write_bytes(u.full(body).encode('latin1'))
        if score == 0 and len(hits)+len(bound) < 8:
            status, lost, row = confirm(u, u.full(body), work)
            print(f'  EXACT {status} lost peers {lost} <- {states[body][4]}', flush=True)
            kind, keep = ('hit', hits) if status == 'STRICT' and not lost else ('bind', bound)
            keep.append(body)                    # bind: every byte agrees, a relocation target is open
            (work/f'{kind}{len(keep)}.c').write_bytes(u.full(body).encode('latin1'))
            if kind == 'bind' and len(keep) == 1:
                (work/'bind.json').write_text(json.dumps(row, indent=1, default=str))

    gen = 0
    saved, tag = work/'pool.json', hashlib.sha256(u.src.encode('latin1')).hexdigest()
    if saved.exists() and not a.fresh:                                 # continue an earlier run on the same source
        old = json.loads(saved.read_text())
        if old['source'] == tag:
            bodies = [b for b, _ in old['states']]
            for i in range(0, len(bodies), BATCH):
                for j, v in compile_batch(bodies[i:i+BATCH]).items():
                    admit(bodies[i+j], root, ' | '.join(old['states'][i+j][1]), *v)
    seeded = best
    with ProcessPoolExecutor(a.jobs, initializer=start, initargs=(spec,)) as pool:
        while time.time()-t0 < a.minutes*60 and not hits and len(bound) < 4:
            gen += 1
            order = sorted(states, key=lambda b: (states[b][0], len(states[b][4]), rng.random()))
            ranked = [(b, masks[b], states[b][0]) for b in order[:3000]]
            todo = [p for p in ranked if p[0] not in expanded]
            futs = []
            if todo:
                pick = [p[0] for p in todo[:a.beam//3]]
                pick += lexicase(todo, a.beam//2, width, rng)
                pick += [p[0] for p in rng.sample(todo, min(len(todo), a.beam//6))]
                pick = list(dict.fromkeys(pick))
                # every instruction lines up and only registers or stack homes differ
                homes = lambda b: states[b][2] == width-masks[b].bit_count()
                futs = [pool.submit(expand, (b, a.limit, rng.random(), homes(b))) for b in pick]
            elif len(states) < 3:
                break
            if len(ranked) > 20:                                       # merge complementary states
                fa = lexicase(ranked, 25, width, rng)
                triples = []
                for x in fa:
                    mx = masks[x]
                    top = sorted(rng.sample(ranked, min(len(ranked), 300)), key=lambda p: -(p[1] & ~mx).bit_count())[:40]
                    triples += [(root, x, p[0]) for p in top]
                futs += [pool.submit(cross, triples[i:i+BATCH]) for i in range(0, len(triples), BATCH)]
            if not futs:
                break
            for f in as_completed(futs):
                r = f.result()
                if len(r) == 3:
                    parent, res, n = r
                    expanded.add(parent)
                    total += n
                    for body, label, *v in res:
                        admit(body, parent, label, *v)
                else:
                    res, n = r
                    total += n
                    for body, parent, *v in res:
                        admit(body, parent, 'merge', *v)
    dt = time.time()-t0
    rows = sorted(states.values(), key=lambda s: s[0])[:20]
    order = sorted(states, key=lambda b: (states[b][0], len(states[b][4])))
    ranked = [(b, masks[b], states[b][0]) for b in order[:3000]]
    count = max(40, min(300, 1500000//len(root)))
    keep = list(dict.fromkeys(order[:count//2]+lexicase(ranked, count//2, width, rng)))
    saved.write_text(json.dumps({'source': tag, 'states': [[b, states[b][4]] for b in keep if b != root]}))
    report = dict(target=name, va=va, tu=a.tu, src=str(spec[1]), seconds=round(dt, 1), variants=total,
                  objects=len(perkey), generations=gen, baseline=base[2:5], seeded=seeded, best=best, hits=len(hits), bound=len(bound),
                  top=[dict(score=r[0], bytes=r[1], dist=r[2], edits=r[4]) for r in rows])
    (work/'report.json').write_text(json.dumps(report, indent=1))
    print(f'{name}: {total} variants, {len(perkey)} distinct objects, {dt:.0f}s, best {best} (from {base[2]}), hits {len(hits)} bound {len(bound)}')


if __name__ == '__main__':
    main()
