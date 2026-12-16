"""Inverse edits for tools/bsearch.py: the way back for edits of bsearch_ops and permute_edits that had none (from rayman_recon 727d79b).

An edit without an inverse is a trap: a step that looks good at first can never be taken back, and the population fills with such bodies.
Measured there with tools/bsearch_audit.py: before this module 27 of 100 single wrong steps could not be undone by any single edit.
"""
import re

from bsearch_ops import NEG, Parser

NAME = r'(?<![\w.])(?<!->)'


def bare(n):
    while n.k == 'paren':
        n = n.c[0]
    return n


def edits(body):
    tree = Parser(body).block()
    t = body
    masked = re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|/\*.*?\*/|//[^\n]*', lambda m: ' '*len(m[0]), t, flags=re.S)

    def S(n):
        return t[n.a:n.b]

    def rep(*subs):
        s = t
        for a, b, new in sorted(subs, key=lambda x: (x[0], x[1]), reverse=True):
            s = s[:a]+new+s[b:]
        return s

    def par(n):
        return S(n) if n.k in ('id', 'num', 'paren', 'call', 'index', 'field', 'post') else f'({S(n)})'

    def indent(a):
        return re.search(r'[ \t]*$', t[:a])[0]

    def uses(v, a, b):
        return [m.start()+a for m in re.finditer(NAME+re.escape(v)+r'\b', masked[a:b])]

    def written(v, at):
        return re.match(re.escape(v)+r'\s*(?:\+\+|--|(?:[-+*/%&|^]|<<|>>)?=(?!=))', masked[at:]) or re.search(r'(?:\+\+|--|&)\s*$', masked[:at])

    for B in tree.walk():
        if B.k != 'block':
            continue
        ss = B.c
        lead = next((i for i, s in enumerate(ss) if s.k != 'decl'), len(ss))
        for i, s in enumerate(ss[:lead]):                              # { T v = e; ... v ... }  ->  ... e ...
            if len(s.c) == 1 and s.c[0].c and not s.c[0].op[2] and s.c[0].c[0].k != 'list':
                v, e = s.c[0].op[0], s.c[0].c[0]
                u = uses(v, s.b, B.b)
                if 0 < len(u) <= 8 and not any(written(v, x) for x in u):
                    subs = []
                    for x in u:
                        star = re.search(r'\(\s*\*\s*$', t[:x])
                        if S(e)[:1] == '&' and star and t[x+len(v):x+len(v)+1] == ')':
                            subs.append((star.start(), x+len(v)+1, S(e)[1:].strip()))
                        else:
                            subs.append((x, x+len(v), par(e)))
                    yield 'undo local', rep((s.a, s.b, ''), *subs)
        if not lead and B is not tree and ss:                          # braces that no longer hold a declaration
            before = t[:B.a].rstrip()
            if before[-1:] in ';{}':
                yield 'undo block', rep((B.a, B.a+1, ''), (B.b-1, B.b, ''))
        for i, s in enumerate(ss):
            nxt = ss[i+1] if i+1 < len(ss) else None
            if s.k == 'if' and len(s.c) == 3 and s.c[2].k == 'if' and len(s.c[2].c) == 2:     # join as else
                yield 'undo else', rep((s.c[1].b, s.c[2].a, '\n'+indent(s.a)))
            if s.k == 'expr' and s.c[0].k == 'assign' and nxt and nxt.k == 'while' and nxt.c[1].k == 'block' and nxt.c[1].c:
                w, last = nxt.c[1], nxt.c[1].c[-1]
                if last.k == 'expr' and not any(x.k == 'continue' for x in w.walk()):
                    yield 'undo while', rep((s.a, nxt.a, ''), (nxt.a, w.a, f'for ({S(s.c[0])}; {S(nxt.c[0])}; {S(last.c[0])}) '), (last.a, last.b, ''))
            if s.k == 'expr' and s.c[0].k == 'assign' and nxt and nxt.k == 'do' and nxt.c[1].k == 'block' and nxt.c[1].c:
                w, last = nxt.c[1], nxt.c[1].c[-1]
                if last.k == 'expr' and not any(x.k == 'continue' for x in w.walk()):
                    yield 'undo do', rep((s.a, nxt.a, ''), (nxt.a, w.a, f'for ({S(s.c[0])}; {S(nxt.c[0])}; {S(last.c[0])}) '), (last.a, last.b, ''), (w.b, nxt.b, ''))
            if s.k == 'if' and len(s.c) == 2 and nxt and nxt.k == 'return' and nxt.c and S(bare(nxt.c[0])) in ('0', '1'):
                q = s.c[1].c[0] if s.c[1].k == 'block' and len(s.c[1].c) == 1 else s.c[1]
                if q.k == 'return' and q.c and {S(bare(q.c[0])), S(bare(nxt.c[0]))} == {'0', '1'}:
                    yield 'undo return', rep((s.a, nxt.b, 'return '+('' if S(bare(q.c[0])) == '1' else '!')+f'({S(s.c[0])});'))
    for n in tree.walk():
        if n.k == 'un' and n.op == '!' and bare(n.c[0]).k == 'bin' and bare(n.c[0]).op in NEG:
            q = bare(n.c[0])
            yield 'undo negation', rep((n.a, n.b, f'{S(q.c[0])} {NEG[q.op]} {S(q.c[1])}'))
        if n.k == 'bin' and n.op in ('+', '*', '&', '|', '^') and n.c[1].k == 'paren' and bare(n.c[1]).k == 'bin' and bare(n.c[1]).op == n.op:
            q = bare(n.c[1])
            yield 'undo reassociate', rep((n.a, n.b, f'{S(n.c[0])} {n.op} {S(q.c[0])} {n.op} {S(q.c[1])}'))
        if n.k == 'cond':
            c, x, y = (bare(q) for q in n.c)
            if {S(x), S(y)} == {'0', '1'}:
                yield 'undo ternary', rep((n.a, n.b, f'({S(c)})' if S(x) == '1' else f'!({S(c)})'))
