"""Batched source search. Many renamed variants of one function per compile.

Diagnostic only: a hit is reported only after a normal full-TU gate.rebuild with every peer protected,
and publication still goes through promote.py. Variants are appended to the unmodified TU behind #line
directives, so __LINE__ and the preceding context are unchanged.

  python tools/bsearch.py src/main/x.c func_=00401234 [--src candidate.c] [--minutes 5] [--jobs 12]
"""
import argparse
import bisect
import collections
import difflib
import hashlib
import json
import os
import pickle
import random
import re
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from functools import lru_cache
from pathlib import Path

import capstone

import cc
import compare
import gate
import omf
import parked
import pe
import permute
import symbols
import bsearch_ops
import bsearch_undo
from common import INFRA, SRC, load_json
from permute_build import Compiler
from permute_edits import bounds, catalogue, clean

BATCH = 120
WIDTH = re.compile(r'[a-z]+ ptr')                                     # float and double constants differ only here
HOME = re.compile(r'\bebp - (?:0x[0-9a-f]+|\d+)')                      # a moved stack home is one cheap difference


def header_start(src, name, brace):
    blank = lambda m: re.sub(r'[^\n]', ' ', m[0])
    text = re.sub(r'(?m)^[ \t]*#(?:[^\n]*\\\n)*[^\n]*', blank, bsearch_ops.strip_comments(src[:brace]))
    i = max(text.rfind(c, 0, text.rfind(name)) for c in ';}')+1
    return i+re.match(r'\s*', text[i:]).end()


MERGED = 4                                                             # price of one home of ours that stands for two of the original


def shared(pairs):
    """How often one home of ours stands for a further home of the original: one variable doing the work of two. The bytes get closer and the program is wrong."""
    of = collections.defaultdict(set)
    for p, q in pairs:
        if p and q:
            of[q].add(p)
    return sum(len(v)-1 for v in of.values())


@lru_cache(maxsize=4096)
def decode(data):
    """([(bytes, mnemonic, operands without registers and homes, homes, operands with registers but without homes)], offsets).

    Branch distances are dropped, so a size change elsewhere does not count twice. Until 2026-12-16 the registers were only in the bytes, and [esi - 3] passed for a stack home."""
    out, offs, o, md = [], [], 0, capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    md.skipdata = True
    for a, n, m, op in md.disasm_lite(data, 0):
        raw = data[a:a+n]
        offs.append(o)
        o += n
        if m[0] == 'j' or m == 'call' and raw[:1] == b'\xe8' or m.startswith('loop'):
            raw, op = m, ''
        real = HOME.sub('slot', op)
        out.append((raw, m, parked.REG.sub('R', real), ''.join(HOME.findall(op)), real))
    return out, offs+[o]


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
        self.goal = {}                                                # masked field -> original target
        raw = img.read_va(va, self.size)
        for k in range(self.size):
            if va+k in sites:
                want[k:k+4] = b'\0\0\0\0'
                self.goal[k] = int.from_bytes(raw[k:k+4], 'little')
        for i in md.disasm(raw, va):
            if raw[i.address-va] in (0xe8, 0xe9) and i.size == 5:
                t = int(i.op_str, 16)
                if not va <= t < va+self.size:
                    want[i.address-va+1:i.address-va+5] = b'\0\0\0\0'
                    self.goal[i.address-va+1] = t
        self.want = bytes(want[:self.size])
        self.img = img
        rows = symbols.load()
        rows = rows.get('symbols', rows) if isinstance(rows, dict) else rows
        self.names = {symbols.external(n, r): int(r['va'], 16) for n, r in rows.items() if r.get('scope', tu) in ('', tu)}
        self.own = load_json('recovery.json')['tus'].get(tu, {}).get('data_map', {})
        self.names.update((n, int(v, 16)) for n, v in self.own.items())      # this file's own names win, also over a static's namesake

    def same(self, ref, goal, op):
        """ref is the address a field refers to, or the bytes of a constant of this TU. Constants count by value."""
        if not isinstance(ref, bytes):
            return ref == goal
        try:
            orig = bytes(self.img.read_va(goal, 8))
        except Exception:                                              # a variable without initial value
            return False
        if 'ptr' not in op:                                            # the address itself: a string
            return ref.split(b'\0')[0] == orig.split(b'\0')[0]
        n = 8 if 'qword' in op else 4
        return ref[:n] == orig[:n]

    def body(self, text):
        a, b = bounds(text, self.name)
        return text[a:b]

    def full(self, body):
        return self.src[:self.h]+self.head+body+self.src[self.b:]

    def score(self, got, names=()):
        """(score, differing bytes, aligned distance, bit mask of original instructions reproduced, only stack homes differ).

        names maps masked fields of got to the address they refer to, where the symbol database knows it. A call or
        load of something else than the original is a difference even though the masked bytes agree."""
        (a, at), (b, bt) = decode(self.want), decode(got)
        names = dict(names)

        def wrong(i, j, count):
            return [k for k in range(count) for x in range(at[i+k], at[i+k+1])
                    if x in self.goal and not self.same(names.get(x-at[i+k]+bt[j+k], self.goal[x]), self.goal[x], a[i+k][2])]
        if got == self.want:
            mask, bad = (1 << len(a))-1, wrong(0, 0, len(a)) if names else []
            for k in bad:
                mask &= ~(1 << k)
            return 8*len(bad), 0, 2*len(bad), mask, not bad
        n = sum(x != y for x, y in zip(self.want, got))+abs(len(got)-self.size)
        lo = 0
        while lo < min(len(a), len(b)) and a[lo] == b[lo]:
            lo += 1
        hi = 0
        while hi < min(len(a), len(b))-lo and a[-1-hi] == b[-1-hi]:
            hi += 1
        mask = (1 << lo)-1 | ((1 << hi)-1) << len(a)-hi
        d, homes, pairs = 0, set(), {(p[3], q[3]) for p, q in [*zip(a[:lo], b[:lo]), *zip(a[len(a)-hi:], b[len(b)-hi:])] if p[3]}
        bad = wrong(0, 0, lo)
        bad += [k+len(a)-hi for k in wrong(len(a)-hi, len(b)-hi, hi)]
        for op, l, r, u, v in difflib.SequenceMatcher(None, a[lo:len(a)-hi], b[lo:len(b)-hi], autojunk=False).get_opcodes():
            if op == 'equal':
                mask |= (1 << r-l)-1 << lo+l
                bad += [k+lo+l for k in wrong(lo+l, lo+u, r-l)]
                pairs |= {(p[3], p[3]) for p in a[lo+l:lo+r] if p[3]}
                continue
            d += abs((r-l)-(v-u))*6
            for p, q in zip(a[lo+l:lo+r], b[lo+u:lo+v]):
                if p[1:3] == q[1:3] and p[3] != q[3]:                  # count a moved home once, not once per use
                    homes.add((p[3], q[3]))
                    pairs.add((p[3], q[3]))
                    d += p[4] != q[4]                                  # another register as well
                else:
                    d += 1 if p[1:3] == q[1:3] else 6 if p[1] != q[1] else 3 if WIDTH.findall(p[2]) == WIDTH.findall(q[2]) else 8
        d += len(homes)+MERGED*shared(pairs)
        for k in bad:
            mask &= ~(1 << k)
        d += 2*len(bad)
        kin = not bad and len(a) == len(b) and all(p == q or (p[1], p[4]) == (q[1], q[4]) and p[3] != q[3] for p, q in zip(a, b))
        return d*4+min(n, 4*d+40)+2*abs(len(got)-self.size), n, d, mask, kin


def unpad(got, size):
    """Drop the filler that follows a copy here but not a function at the end of its TU."""
    if size < len(got) <= size+15:
        at = size
        for raw, m, op in permute.instructions(got[size:]):
            a = op.replace(' ', '').split(',')
            if not (m == 'nop' or m == 'mov' and len(a) == 2 and a[0] == a[1]
                    or m == 'lea' and re.fullmatch(r'(R|esp),\[\1\]', ','.join(a))):     # lea eax, [eax+0] in its lengths
                return got
            at += len(raw)
        if at == len(got):
            return got[:size]
    return got


UNIT = None
CC = None
FORBID = os.environ.get('BSEARCH_FORBID', '')
SEGMENTS = True                                                        # each copy in its own code segment, see start()
CODE = {}                                                              # object key -> bytes, when asked for
NAMES = {}                                                             # object key -> ((field, address), ...), when asked for


def start(args):
    """Load one function and choose the batch layout that agrees with the function compiled in place.

    Watcom shares equal tails inside a segment, so plain copies influence each other; with own segments a few other functions
    differ. Over 994 testable accepted functions 25 deviate (2026-12-16; 55 before this choice and the filler fix)."""
    global UNIT, CC, BATCH, SEGMENTS
    UNIT = Unit(*args)
    BATCH = max(10, min(120, 120000//UNIT.size))     # a batch of the largest functions would hit the compiler timeout
    CC = Compiler(cc.profile(cc.default_profile(UNIT.tu)))
    SEGMENTS, body = True, UNIT.src[UNIT.h+len(UNIT.head):UNIT.b]
    real = inplace(body)
    miss = {}
    for SEGMENTS in (True, False) if real else ():
        r = compile_batch([body]*2)
        miss[SEGMENTS] = sum(abs(r[i][2]-real[2]) if i in r else 10**6 for i in range(2))
        if not miss[SEGMENTS]:
            break
    SEGMENTS = min(miss, key=miss.get) if miss else True               # the first wins a tie


DECLARATION = re.compile(r'(?m)(?:^|(?<=[{;]))[ \t]*(?!return\b|goto\b|else\b|case\b|extern\b|static\b|typedef\b)'
                         r'(?:(?:const|unsigned|signed|struct|union|enum|register)\s+)*[A-Za-z_]\w*[ \t*]+([^;(){}]+);')


def unset(body, known=None):
    """Scalar locals whose first use in the text is a read. Such a variant gains its bytes by being wrong.

    A macro may assign its argument, but only to a name of the starting source (known), not to an invented one."""
    text = re.sub(r'(?s)/\*.*?\*/|"(?:\\.|[^"\\])*"', ' ', body)
    out = set()
    for m in DECLARATION.finditer(text):
        for k, part in enumerate(m[1].split(',')):
            n = re.fullmatch(r'[\s*]*([A-Za-z_]\w*)\s*', part)      # no array, no initialiser
            if not n:
                continue
            use = re.compile(r'(?<![\w.])(?<!->)'+n[1]+r'\b').search(text, m.end())
            if not use:
                continue
            before, after = text[:use.start()].rstrip(), text[use.end():].lstrip()
            through = before.endswith('*') or ('*' in part or not k and '*' in m[0][:m.start(1)-m.start()]) and after[:1] == '['        # *p = x and p[i] = x read p; until 2026-12-16 they passed as writes
            if re.match(r'=(?!=)|\.|\[', after) and not through or before.endswith('sizeof(') or re.search(r'(?<!&)&$', before):
                continue
            if re.search(r'\bfor\s*\([^;{}]*;[^;{}]*;[^;{}]*$', before):      # for (...; p = next)
                continue
            if (known is None or n[1] in known) and re.search(r'\b[A-Z][A-Z0-9_]{2,}\([^;]*$', text[m.end():use.start()]):
                continue
            out.add(n[1])
    return out


def constant(mod, seg, at, fixed):
    """Eight bytes of an unnamed constant, or None when the address is something else."""
    s = mod.segments[seg]
    if s.name not in ('CONST', 'CONST2') or any((seg, x) in fixed for x in range(at-3, at+8)):
        return None
    return bytes(s.data[at:at+8]).ljust(8, b'\0') or None


def compile_batch(bodies, code=False):
    """Return {index: (key, size, score, n, d)} for the bodies that compile."""
    u = UNIT
    if not hasattr(u, 'unset'):
        start_body = u.src[u.h+len(u.head):u.b]
        u.known = set(re.findall(r'\w+', start_body))
        u.unset = unset(start_body, u.known)                           # tolerated if the start already has it
    live = [i for i, b in enumerate(bodies) if unset(b, u.known) <= u.unset]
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
            own = f'#pragma code_seg("zv{i:05d}_TEXT", "CODE")\n' if SEGMENTS else ''
            parts.append(f'\n{own}#line {u.line} "zv{i:05d}.c"\n{h}{bodies[i]}\n')
            if SEGMENTS:
                parts.append(f'void zw{i:05d}(void) {{}}\n')               # the copy needs the padding that follows a function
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
        kind, d = f.target[0] & 3, f.target[1]
        fx.setdefault(f.seg, []).append((f.off, u.names.get(mod.externs[d]) if kind == 2 else ('seg', d) if kind == 0 else None,
                                         f.disp or 0, f.self_rel))
    pubs = {(i, o): '' if l and n not in u.own else n for n, i, o, l in mod.publics}
    fixed = {(f.seg, f.off) for f in mod.fixups}
    seen = {}
    for si, seg in enumerate(mod.segments):
        if not seg or not compare.code(seg):
            continue
        pub = sorted((o, n) for n, i, o, l in mod.publics if i == si)
        offs = sorted(fx.get(si, []), key=lambda f: f[0])
        data = bytearray(seg.data)
        refs, starts = {}, [o for o, _ in pub]
        for o, va, disp, rel in offs:
            add = disp+int.from_bytes(data[o:o+4], 'little') & 0xffffffff
            if isinstance(va, tuple):                                  # a public of this TU, or unknown
                home, va = va[1], None
                k = bisect.bisect(starts, o)-1
                if rel and home == si and k >= 0 and add == starts[k]:     # a recursive call: the distance is part of the code
                    data[o:o+4] = (add-o-4 & 0xffffffff).to_bytes(4, 'little')
                    continue
                if (home, add) in pubs:
                    va, add = u.names.get(pubs[home, add]), 0
                elif (c := constant(mod, home, add, fixed)) is not None:
                    refs[o] = c
            if va is not None:
                refs[o] = va+add & 0xffffffff
            data[o:o+4] = b'\0\0\0\0'
        for k, (o, n) in enumerate(pub):
            m = re.match(r'_?zv(\d{5})', n)
            if not m:
                continue
            e = pub[k+1][0] if k+1 < len(pub) else seg.size
            got = bytes(data[o:e])
            got = unpad(got, u.size)                                   # first: the filler may end in a zero byte
            while len(got) > u.size and got[-1] == 0:
                got = got[:-1]
            if len(got) < u.size and not any(u.want[len(got):]) and u.size-len(got) < 4:
                got += bytes(u.size-len(got))
            got = unpad(got, u.size)
            names = tuple((x-o, refs[x]) for x in range(o, min(e, o+len(got))) if x in refs) if refs else ()
            key = hashlib.sha1(got+repr(names).encode()).digest()[:10]
            if key not in seen:
                seen[key] = (key, len(got), *u.score(got, names))
                if code:
                    CODE[key] = got
                    NAMES[key] = names
            out[int(m[1])] = seen[key]
    return out


def inplace(body):
    """Compile the real TU with this body. Slower, but the surroundings are right: (key, size, score, n, d, mask)."""
    u = UNIT
    with tempfile.TemporaryDirectory(prefix='b', dir=INFRA/'cc') as td:
        class L:
            tu, path, input = u.tu, u.path, u.path.parent
        obj, _ = CC.compile(L, Path(td), u.full(body).encode('latin1'))
        if obj is None:
            return None
        mod, _ = omf.parse_module(obj.read_bytes())
    spot = next(((i, o) for n, i, o, l in mod.publics if n == u.target), None)
    if not spot:
        return None
    i, o = spot
    pubs = {(j, p): '' if l and n not in u.own else n for n, j, p, l in mod.publics}
    fixed = {(f.seg, f.off) for f in mod.fixups}
    data, refs = bytearray(mod.segments[i].data), {}
    end = min([p for j, p in pubs if j == i and p > o], default=mod.segments[i].size)
    for f in mod.fixups:
        if f.seg == i and o <= f.off < end:
            kind, d = f.target[0] & 3, f.target[1]
            add = (f.disp or 0)+int.from_bytes(data[f.off:f.off+4], 'little') & 0xffffffff
            if kind == 0 and f.self_rel and (d, add) == (i, o):
                data[f.off:f.off+4] = (o-f.off-4 & 0xffffffff).to_bytes(4, 'little')
                continue
            va = u.names.get(mod.externs[d]) if kind == 2 else u.names.get(pubs.get((d, add))) if kind == 0 else None
            if va is not None:
                refs[f.off-o] = va+(add if kind == 2 else 0) & 0xffffffff
            elif kind == 0 and (d, add) not in pubs and (c := constant(mod, d, add, fixed)) is not None:
                refs[f.off-o] = c
            data[f.off:f.off+4] = b'\0\0\0\0'
    got = unpad(bytes(data[o:end]), u.size)
    while len(got) > u.size and got[-1] == 0:
        got = got[:-1]
    got = unpad(got, u.size)
    names = tuple(sorted((k, v) for k, v in refs.items() if k < len(got)))
    return hashlib.sha1(got+repr(names).encode()).digest()[:10], len(got), *u.score(got, names)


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
    for edits in (bsearch_ops.edits(text, u.name, body), bsearch_undo.edits(body)):
        try:                                                           # one set that fails must not silence the other
            for label, b in edits:
                out.setdefault(b, label)
        except (ValueError, IndexError, AttributeError, TypeError):
            if os.environ.get('BSEARCH_DEBUG'):
                raise
    out.pop(body, None)
    if FORBID:
        out = {b: l for b, l in out.items() if not re.search(FORBID, l)}
    return out


LOCAL = re.compile(r'^\s*(?!return\b|goto\b)(?:\{\s*)?[A-Za-z_]\w*(?:\s+[A-Za-z_]\w*)*[\s*]+([A-Za-z_]\w*)\s*(?:=[^;]*)?;')


TOKEN = re.compile(r'\w+|\s+|[^\w\s]')


def tokens(x, y, z):
    """merge() for the tokens of a few lines; a wins."""
    ha, hb = ([(l, r, p[u:v]) for o, l, r, u, v in difflib.SequenceMatcher(None, x, p, autojunk=False).get_opcodes() if o != 'equal'] for p in (y, z))
    hb = [h for h in hb if not any(g[0] <= h[1] and h[0] <= g[1] for g in ha)]
    out, last = [], 0
    for l, r, new in sorted(ha+hb, key=lambda h: h[:2]):
        out += x[last:l]+new
        last = r
    return ''.join(out+x[last:])


def merge(root, a, b):
    """Both sets of line changes relative to root. Where they overlap, a wins."""
    x, y, z = (t.split('\n') for t in (root, a, b))
    known = set(x)
    old = {m[1] for s in x if (m := LOCAL.match(s))}

    def added(p):
        return {m[1]: s for s in p if s not in known and (m := LOCAL.match(s)) and m[1] not in old}
    # Two edits that each add a local call it by the same name. Unless it is the same local (some line besides the declaration is the same
    # in both), b's gets another name: without this every merge of two caches, captures or snapshots was wrong.
    na, nb = added(y), added(z)
    words = set(re.findall(r'\w+', a+b)) if na.keys() & nb.keys() else ()
    for n in na.keys() & nb.keys():
        word = re.compile(r'(?<![\w.])(?<!->)'+n+r'\b')
        lines = [{s.strip() for s in p if s not in known and word.search(s) and s.strip() != d[n].strip()} for p, d in ((y, na), (z, nb))]
        if lines[0] & lines[1] or na[n] == nb[n] and '=' in na[n]:
            continue
        other = next(f'{n}{k}' for k in range(2, 99) if f'{n}{k}' not in words)
        z = [word.sub(other, s) for s in z]
        words = words | {other}

    def ops(p):
        return [o for o in difflib.SequenceMatcher(None, x, p, autojunk=False).get_opcodes() if o[0] != 'equal']
    ha = [(l, r, y[u:v]) for _, l, r, u, v in ops(y)]
    hb = [(l, r, z[u:v]) for _, l, r, u, v in ops(z)]

    def clash(g, h):
        if g[0] == g[1] == h[0] == h[1]:                                 # two insertions at one place: both, if they are declarations
            return not all(LOCAL.match(s) for s in g[2]+h[2])
        if g[0] == g[1] or h[0] == h[1]:
            return g[0] < h[1] and h[0] < g[1]
        return max(g[0], h[0]) < min(g[1], h[1])                         # neighbouring lines are independent
    used = {s for h in ha for s in h[2]}
    hb = [(l, r, [s for s in new if s not in used] if l == r and all(map(LOCAL.match, new)) else new) for l, r, new in hb]
    keep = []
    for h in hb:
        hit = [k for k, g in enumerate(ha) if clash(g, h)]
        if not hit:
            keep.append(h)
        elif len(hit) == 1 and sum(clash(ha[hit[0]], q) for q in hb) == 1:   # both changed the same lines: try their tokens
            g = ha[hit[0]]
            lo, hi = min(g[0], h[0]), max(g[1], h[1])
            if any(q is not g and q[0] < hi and lo < q[1] for q in ha) or any(q is not h and q[0] < hi and lo < q[1] for q in hb):
                continue
            side = [TOKEN.findall('\n'.join(x[lo:q[0]]+q[2]+x[q[1]:hi])) for q in (g, h)]
            both = tokens(TOKEN.findall('\n'.join(x[lo:hi])), *side)
            if all(both.count(o)-both.count(c) == ''.join(side[0]).count(o)-''.join(side[0]).count(c) for o, c in ('()', '[]', '{}')):
                ha[hit[0]] = lo, hi, both.split('\n')
    hb = keep
    out, last = [], 0
    for l, r, new in sorted(ha+hb, key=lambda h: h[:2]):
        out += x[last:l]+new
        last = r
    new = '\n'.join(out+x[last:])
    for n, d in added(z).items():                                        # a local of b whose declaration lost against a
        if n not in na and d not in new and re.search(r'(?<![\w.])(?<!->)'+n+r'\b', new):
            return a
    # A statement move is two changes; when only one of them survives, a statement is there twice or not at all.
    n, p, q, r = effects(new), effects(a), effects('\n'.join(z)), effects(root)
    return new if all(n[k] in (p[k], q[k], p[k]+q[k]-r[k]) for k in {*n, *p, *q}) else a


@lru_cache(4096)
def effects(body):
    """How often each function is called and each name assigned."""
    return collections.Counter(re.findall(r'\b([A-Za-z_]\w*)\s*(\(|[-+*/|&^]?=(?!=)|<<=|>>=|\+\+|--)', body))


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


DEAD = collections.Counter()                                            # edit -> failures in this process, or a large negative number


def edit_key(old, body, label):
    """The same edit in another state: its label, the lines it makes and the lines around the last of them, invented names as @. Without the
    neighbours two failures at one place blocked the edit at every other place (found by rayman_recon). None if it only moves or removes lines."""
    lines, words = old
    text = body.split('\n')
    new = [i for i, s in enumerate(text) if s not in lines]
    if not new:
        return None
    return (label, *(re.sub(r'[A-Za-z_]\w*', lambda m: m[0] if m[0] in words else '@', text[i]) for i in new), *text[max(0, new[-1]-1):new[-1]+2:2])


def expand(job):
    """One turn: the next `limit` children, whether more are left included in the answer. The order belongs to the body, so a later turn goes on
    where the last one stopped. Until 2026-12-16 a state counted as finished after one random sample; large functions have four times as many children."""
    body, limit, seed, homes, turn = job
    rng = random.Random(seed)
    kids = list(children(body).items())
    more = len(kids) > limit*(turn+1)
    if len(kids) > limit:
        random.Random(body).shuffle(kids)
        kids = kids[limit*turn:limit*(turn+1)]
    old = set(body.split('\n')), set(re.findall(r'\w+', body))
    keys = {b: edit_key(old, b, l) for b, l in kids}                   # the same edits fail in every state
    kids = [k for k in kids if DEAD[keys[k[0]]] < 2]
    if homes and not turn:
        known = {b for b, _ in kids}
        kids += [(b, 'declaration shuffle') for b in set(bsearch_ops.shuffles(body, limit, rng)) if b not in known]
    res = []
    for i in range(0, len(kids), BATCH):
        part = kids[i:i+BATCH]
        r = compile_batch([b for b, _ in part])
        res += [(part[j][0], part[j][1], *v) for j, v in r.items()]
        for j, (b, _) in enumerate(part):
            if keys.get(b) is not None:
                DEAD[keys[b]] += 1 if j not in r else -10**6
    return body, res, len(kids), more


def baseline(body):
    return compile_batch([body]).get(0)


def confirm(u, text, work):
    """Independent full-TU check with peers protected."""
    if any(Path(d).resolve() in (work.resolve(), *work.resolve().parents) for d in ('src', 'assets', 'config', 'tools')):
        raise SystemExit(f'{work}: the check copy would overwrite a project file')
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


class Workers(ThreadPoolExecutor):
    """One child process per thread, spoken to over stdin and stdout. The pipes of ProcessPoolExecutor are refused in the
    sandbox of a Codex worker; lanes used threads instead and their whole search ran on one core."""
    def __init__(self, jobs, unit):
        self.unit, self.own, self.all = unit, threading.local(), []
        super().__init__(jobs)

    def child(self):
        p = getattr(self.own, 'child', None)
        if p is None or p.poll() is not None:
            p = self.own.child = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), '--child'],
                                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE)
            self.all.append(p)
            pickle.dump(self.unit, p.stdin)
        return p

    def ask(self, name, args):
        p = self.child()
        pickle.dump((name, args), p.stdin)
        p.stdin.flush()
        ok, value = pickle.load(p.stdout)
        if not ok:
            raise RuntimeError(value)
        return value

    def submit(self, fn, *args):
        return super().submit(self.ask, fn.__name__, args)

    def __exit__(self, *exc):
        super().__exit__(*exc)
        for p in self.all:
            p.stdin.close()
            p.wait()


def child():
    """The other end of Workers.ask."""
    out, sys.stdout = sys.stdout.buffer, sys.stderr
    start(pickle.load(sys.stdin.buffer))
    while True:
        try:
            name, args = pickle.load(sys.stdin.buffer)
        except EOFError:
            return
        try:
            answer = True, globals()[name](*args)
        except Exception as e:
            answer = False, repr(e)
        pickle.dump(answer, out)
        out.flush()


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
    ap.add_argument('--forbid', default='', help='regex of edit labels not to use')
    ap.add_argument('--probe', action='store_true', help='experiment: keep byte-exact variants without asking the gate')
    ap.add_argument('--walk', action='store_true', help='only stack homes differ: explore all such versions instead of the best scores')
    ap.add_argument('--fresh', action='store_true', help='ignore the saved pool')
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--out', type=Path, default=Path('build/bsearch'))
    a = ap.parse_args()
    if a.forbid:
        os.environ['BSEARCH_FORBID'] = a.forbid                        # read by the worker processes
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
    turns = collections.Counter()
    print(f'{name} size {u.size} baseline size {base[1]} score {base[2]} bytes {base[3]} dist {base[4]}', flush=True)

    kin, layouts = ({root}, {base[0]}) if base[6] else (set(), set())                                        # states where only stack homes are wrong, and their objects

    def admit(body, parent, label, key, size, score, nb, d, mask, only=False):
        nonlocal best
        if body in states or perkey.get(key, 0) >= (6 if only and a.walk else 3):
            return
        if only:
            kin.add(body)
            layouts.add(key)
        perkey[key] = perkey.get(key, 0)+1
        states[body] = (score, nb, d, key, states[parent][4]+(label,), parent)
        masks[body] = mask
        if score < best:
            best = score
            print(f'  gen {gen} {time.time()-t0:5.0f}s {total} variants: score {score} bytes {nb} '
                  f'dist {d} <- {" | ".join(states[body][4])}', flush=True)
            (work/'best.c').write_bytes(u.full(body).encode('latin1'))
        if score == 0 and len(hits)+len(bound) < 8:
            status, lost, row = ('PROBE', [], {}) if a.probe else confirm(u, u.full(body), work)
            print(f'  EXACT {status} lost peers {lost} <- {states[body][4]}', flush=True)
            kind, keep = ('hit', hits) if status == 'STRICT' and not lost else ('bind', bound)
            keep.append(body)                    # bind: every byte agrees, a relocation target is open
            (work/f'{kind}{len(keep)}.c').write_bytes(u.full(body).encode('latin1'))
            if kind == 'bind' and len(keep) == 1:
                (work/'bind.json').write_text(json.dumps(row, indent=1, default=str))

    real = inplace(root)
    blind = real is not None and real[2] != base[2]                    # copies at the end compile differently here
    checked = set()
    if blind:
        print(f'  in place the source scores {real[2]}: checking the best variants in place too', flush=True)
        states[root] = (min(real[2], base[2]), *states[root][1:])
        best = min(best, real[2])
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
    end = t0+a.minutes*60
    with Workers(a.jobs, spec) as pool:
        while time.time()-t0 < a.minutes*60 and not hits and len(bound) < 4:
            gen += 1
            order = sorted(states, key=lambda b: (states[b][0], len(states[b][4]), rng.random()))
            ranked = [(b, masks[b], states[b][0]) for b in order[:3000]]
            todo = [p for p in ranked if p[0] not in expanded]
            futs = []
            fresh = [b for b in kin if b in states and b not in expanded] if a.walk else []
            if len(fresh) > 5:                                         # the score says nothing between these: walk widely
                pick = rng.sample(sorted(fresh), min(len(fresh), a.beam//2))+[p[0] for p in todo[:a.beam//8]]
                futs = [pool.submit(expand, (b, a.limit//2, rng.random(), True, turns[b])) for b in dict.fromkeys(pick)]
                for _ in range(a.beam//4):                             # and add up edits that are harmless alone
                    x = rng.choice(fresh)
                    futs.append(pool.submit(cross, [(root, x, y) for y in rng.sample(sorted(kin & states.keys()), min(len(kin & states.keys()), BATCH))]))
                rng.shuffle(futs)
            elif todo:
                new = [p for p in todo if not turns[p[0]]] or todo
                pick = [p[0] for p in new[:a.beam//3]]+[p[0] for p in todo if turns[p[0]]][:a.beam//6]     # good states with children left
                pick += lexicase(todo, a.beam//2, width, rng)
                pick += [p[0] for p in rng.sample(todo, min(len(todo), a.beam//6))]
                pick = list(dict.fromkeys(pick))
                rng.shuffle(pick)                                          # a cut generation is then a fair sample
                # every instruction lines up and only registers or stack homes differ
                homes = lambda b: states[b][2] == width-masks[b].bit_count()
                futs = [pool.submit(expand, (b, a.limit, rng.random(), homes(b), turns[b])) for b in pick]
            elif len(states) < 3:
                break
            if len(ranked) > 20 and len(fresh) <= 5:                   # merge complementary states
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
                if f.cancelled():
                    continue
                if time.time() > end:                                      # keep the finished part of the last generation
                    for x in futs:
                        x.cancel()
                r = f.result()
                if len(r) == 4:
                    parent, res, n, more = r
                    turns[parent] += 1
                    if not more:
                        expanded.add(parent)
                    total += n
                    for body, label, *v in res:
                        admit(body, parent, label, *v)
                else:
                    res, n = r
                    total += n
                    for body, parent, *v in res:
                        admit(body, parent, 'merge', *v)
            if blind and time.time() < end:
                todo = [b for b in sorted(states, key=lambda b: states[b][0])[:400] if states[b][3] not in checked][:8*a.jobs]
                checked.update(states[b][3] for b in todo)
                for body, v in zip(todo, pool.map(inplace, todo)):
                    total += 1
                    if v and v[2] < states[body][0]:
                        s = states.pop(body)
                        s = (*s[:4], s[4][:-1], s[5]) if s[4] else s
                        if s[5] is None:
                            states[body] = s
                        else:
                            lab = (s[4] and 'in place') or 'in place'
                            admit(body, s[5], lab, b'!'+v[0], *v[1:])
    dt = time.time()-t0
    rows = sorted(states.values(), key=lambda s: s[0])[:20]
    order = sorted(states, key=lambda b: (states[b][0], len(states[b][4])))
    ranked = [(b, masks[b], states[b][0]) for b in order[:3000]]
    count = max(40, min(300, 1500000//len(root)))
    keep = list(dict.fromkeys(order[:count//2]+lexicase(ranked, count//2, width, rng)))
    if a.walk and kin:                                                  # what the walk can and cannot reach
        wrong = ((1 << width)-1) & ~masks[root]
        right = sorted((b for b in kin if b in states and masks[b] & wrong == wrong), key=lambda b: states[b][0])
        once = sum(1 for k in range(width) if wrong >> k & 1 and any(masks[b] >> k & 1 for b in kin if b in states))
        print(f'{wrong.bit_count()} instructions have the wrong home; {once} of them are right in some version, all together in {len(right)}', flush=True)
        for b in right[:3]:
            at = [k for k in range(width) if not masks[b] >> k & 1]
            print(f'  then {len(at)} others are wrong (score {states[b][0]}): instructions {at[:12]} <- {" | ".join(states[b][4])[:300]}')
    saved.write_text(json.dumps({'source': tag, 'states': [[b, states[b][4]] for b in keep if b != root]}))
    report = dict(kin=len(kin), layouts=len(layouts), target=name, va=va, tu=a.tu, src=str(spec[1]), seconds=round(dt, 1), variants=total,
                  objects=len(perkey), generations=gen, baseline=base[2:5], seeded=seeded, best=best, hits=len(hits), bound=len(bound),
                  top=[dict(score=r[0], bytes=r[1], dist=r[2], edits=r[4]) for r in rows])
    (work/'report.json').write_text(json.dumps(report, indent=1))
    print(f'{name}: {total} variants, {len(perkey)} distinct objects, {dt:.0f}s, best {best} (from {base[2]}), hits {len(hits)} bound {len(bound)}'
          f', {len(layouts)} layouts of the right instructions')


if __name__ == '__main__':
    child() if sys.argv[1:] == ['--child'] else main()
