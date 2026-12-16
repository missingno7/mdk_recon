"""Broad single edits for bsearch, from a small span-preserving C statement/expression parser.

Edits need not preserve meaning: byte equality with the original is the only acceptance test, and a
wrong program cannot pass it. Every edit must still be an ordinary C construct (no volatile, asm,
unused locals or empty statements).
"""
import re

from permute_edits import clean

TOK = re.compile(r'''\s+|(?P<num>(?:0[xX][0-9a-fA-F]+|(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?)[uUlLfF]*)|(?P<id>[A-Za-z_]\w*)|
(?P<str>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|(?P<op>->|\+\+|--|<<=|>>=|<<|>>|<=|>=|==|!=|&&|\|\||[-+*/%&|^]=|\.\.\.|[^\s\w])''', re.X)
TYPES = {'int', 'char', 'short', 'long', 'float', 'double', 'unsigned', 'signed', 'void', 'struct', 'union',
         'const', 'enum', 'typedef', 'static', 'register', 'extern', 'byte', 'FILE'}
BIN = [('||',), ('&&',), ('|',), ('^',), ('&',), ('==', '!='), ('<', '>', '<=', '>='), ('<<', '>>'),
       ('+', '-'), ('*', '/', '%')]
ASSIGN = {'=', '+=', '-=', '*=', '/=', '%=', '&=', '|=', '^=', '<<=', '>>='}
FLIP = {'<': '>', '>': '<', '<=': '>=', '>=': '<=', '==': '==', '!=': '!='}
NEG = {'<': '>=', '>': '<=', '<=': '>', '>=': '<', '==': '!=', '!=': '=='}


class N:
    __slots__ = ('k', 'op', 'a', 'b', 'c')

    def __init__(self, k, op, a, b, c=()):
        self.k, self.op, self.a, self.b, self.c = k, op, a, b, list(c)

    def walk(self):
        yield self
        for x in self.c:
            yield from x.walk()


class Parser:
    def __init__(self, text):
        self.t = text
        masked = re.sub(r'(?m)^[ \t]*#.*$', lambda m: ' '*len(m[0]), strip_comments(text))
        self.toks = [(m.lastgroup, m[0], m.start(), m.end()) for m in TOK.finditer(masked) if m.lastgroup]
        self.i = 0
        self.types = set(TYPES)

    def peek(self, k=0):
        return self.toks[self.i+k][1] if self.i+k < len(self.toks) else ''

    def next(self):
        x = self.toks[self.i]
        self.i += 1
        return x

    def need(self, s):
        x = self.next()
        if x[1] != s:
            raise ValueError(f'expected {s} got {x[1]} at {x[2]}')
        return x

    def pos(self):
        return self.toks[self.i][2]

    def last(self):
        return self.toks[self.i-1][3]

    # statements
    def block(self):
        a = self.need('{')[2]
        out = []
        while self.peek() != '}':
            out.append(self.stmt())
        self.next()
        return N('block', '', a, self.last(), out)

    def is_decl(self):
        g, s, _, _ = self.toks[self.i]
        if s in self.types:
            return True
        if g != 'id' or s in ('return', 'goto', 'else', 'sizeof'):
            return False
        j = 1
        while self.peek(j) == '*':
            j += 1
        if self.i+j < len(self.toks) and self.toks[self.i+j][0] == 'id' and self.peek(j+1) in ('=', ';', ',', '['):
            return True
        return j == 1 and self.i+1 < len(self.toks) and self.toks[self.i+1][0] == 'id'

    def stmt(self):
        s, a = self.peek(), self.pos()
        if s == '{':
            return self.block()
        if s == ';':
            self.next()
            return N('empty', '', a, self.last())
        if s in ('if', 'while', 'switch'):
            self.next()
            self.need('(')
            c = self.expr()
            self.need(')')
            kids = [c, self.stmt()]
            if s == 'if' and self.peek() == 'else':
                self.next()
                kids.append(self.stmt())
            return N(s, '', a, self.last(), kids)
        if s == 'for':
            self.next()
            self.need('(')
            parts = []
            for end in (';', ';', ')'):
                parts.append(N('none', '', self.pos(), self.pos()) if self.peek() == end else self.expr())
                self.need(end)
            return N('for', '', a, self.last(), []) if 0 else self.fin('for', a, parts)
        if s == 'do':
            self.next()
            body = self.stmt()
            self.need('while')
            self.need('(')
            c = self.expr()
            self.need(')')
            self.need(';')
            return N('do', '', a, self.last(), [c, body])
        if s in ('case', 'default'):
            while self.next()[1] != ':':
                pass
            return N('label', '', a, self.last())
        if self.toks[self.i][0] == 'id' and self.peek(1) == ':':
            self.next()
            self.next()
            return N('label', '', a, self.last())
        if s in ('break', 'continue', 'goto'):
            while self.next()[1] != ';':
                pass
            return N(s, '', a, self.last())
        if s == 'return':
            self.next()
            kids = [] if self.peek() == ';' else [self.expr()]
            self.need(';')
            return N('return', '', a, self.last(), kids)
        if self.is_decl():
            return self.decl()
        e = self.expr()
        if self.peek() != ';':
            if e.k != 'call':
                raise ValueError(f'expected ; at {self.pos()} got {self.peek()}')
            return N('macro', '', a, self.last())    # statement macro without semicolon
        self.next()
        return N('expr', '', a, self.last(), [e])

    def fin(self, k, a, parts):
        body = self.stmt()
        return N(k, '', a, self.last(), parts+[body])

    def decl(self):
        a = self.pos()
        while self.peek() in self.types or self.peek(1) not in ('=', ';', ',', '[', '*') and self.peek() not in ('*', '('):
            self.next()
            if self.i >= len(self.toks):
                raise ValueError('declaration')
        # a typedef name directly before '*' belongs to the type
        if self.toks[self.i][0] == 'id' and self.peek(1) == '*':
            self.next()
        if self.peek() == '(' or self.peek(1) == '(':              # function pointer or prototype: opaque
            while self.next()[1] != ';':
                pass
            return N('decl', self.t[a:self.last()], a, self.last())
        ty = self.t[a:self.last()] if self.last() > a else ''
        items = []
        while True:
            b = self.pos()
            stars = 0
            while self.peek() == '*':
                stars += 1
                self.next()
            if self.peek() == '(':
                raise ValueError('function pointer declaration')
            nm = self.next()
            while self.peek() == '[':
                d = 0
                while True:
                    x = self.next()[1]
                    d += (x == '[')-(x == ']')
                    if not d:
                        break
            e = self.last()
            init = []
            if self.peek() == '=':
                self.next()
                if self.peek() == '{':
                    d = 0
                    while True:
                        x = self.next()[1]
                        d += (x == '{')-(x == '}')
                        if not d:
                            break
                    init = [N('init', '', e, self.last())]
                else:
                    init = [self.assign()]
            items.append(N('item', (nm[1], '*'*stars, '[' in self.t[nm[3]:e]), b, self.last(), init))
            if self.peek() == ',':
                self.next()
                continue
            self.need(';')
            return N('decl', ty, a, self.last(), items)

    # expressions
    def expr(self):
        a = self.assign()
        while self.peek() == ',':
            self.next()
            b = self.assign()
            a = N('bin', ',', a.a, b.b, [a, b])
        return a

    def assign(self):
        l = self.cond()
        if self.peek() in ASSIGN:
            op = self.next()[1]
            r = self.assign()
            return N('assign', op, l.a, r.b, [l, r])
        return l

    def cond(self):
        c = self.binary(0)
        if self.peek() == '?':
            self.next()
            x = self.expr()
            self.need(':')
            y = self.cond()
            return N('cond', '', c.a, y.b, [c, x, y])
        return c

    def binary(self, lv):
        if lv == len(BIN):
            return self.unary()
        l = self.binary(lv+1)
        while self.peek() in BIN[lv]:
            op = self.next()[1]
            r = self.binary(lv+1)
            l = N('bin', op, l.a, r.b, [l, r])
        return l

    def fptr_cast(self):
        # (type (*)(...)) or (type (CONV *)(...))
        j = 1
        while self.peek(j) == '*' or self.i+j < len(self.toks) and self.toks[self.i+j][0] == 'id':
            j += 1
        if j == 1 or self.peek(j) != '(':
            return 0
        k = j+1
        while self.i+k < len(self.toks) and self.toks[self.i+k][0] == 'id':
            k += 1
        if self.peek(k) != '*' or self.peek(k+1) != ')' or self.peek(k+2) != '(':
            return 0
        d, k = 0, 0
        while True:
            d += (self.peek(k) == '(')-(self.peek(k) == ')')
            k += 1
            if not d:
                return k

    def is_cast(self):
        if self.peek() != '(':
            return False
        j, n = 1, 0
        while self.i+j < len(self.toks) and self.toks[self.i+j][0] == 'id':
            j += 1
            n += 1
        if not n:
            return False
        st = 0
        while self.peek(j) == '*':
            j += 1
            st += 1
        if self.peek(j) != ')':
            return False
        if self.peek(1) in self.types or st or n > 1:
            return True
        g = self.toks[self.i+j+1] if self.i+j+1 < len(self.toks) else ('', '')
        return g[0] in ('id', 'num', 'str')

    def unary(self):
        s, a = self.peek(), self.pos()
        if self.is_cast():
            while self.next()[1] != ')':
                pass
            ty = self.t[a:self.last()]
            e = self.unary()
            return N('cast', ty, a, e.b, [e])
        if s in ('-', '+', '!', '~', '*', '&', '++', '--'):
            self.next()
            e = self.unary()
            return N('un', s, a, e.b, [e])
        if s == 'sizeof':
            self.next()
            if self.peek() == '(':
                d = 0
                while True:
                    x = self.next()[1]
                    d += (x == '(')-(x == ')')
                    if not d:
                        break
            else:
                self.unary()
            return N('num', 'sizeof', a, self.last())
        return self.postfix()

    def postfix(self):
        g, s, a, b = self.next()
        if s == '(':
            e = self.expr()
            self.need(')')
            n = N('paren', '', a, self.last(), [e])
        elif g in ('id', 'num', 'str'):
            n = N(g, s, a, b)
            while g == 'str' and self.i < len(self.toks) and self.toks[self.i][0] in ('str',):
                n.b = self.next()[3]
        else:
            raise ValueError(f'unexpected {s} at {a}')
        while True:
            s = self.peek()
            if s == '[':
                self.next()
                e = self.expr()
                self.need(']')
                n = N('index', '', a, self.last(), [n, e])
            elif s == '(':
                self.next()
                args = []
                while self.peek() != ')':
                    if self.peek() == ',':                         # empty macro argument
                        self.next()
                        continue
                    args.append(self.assign())
                    if self.peek() == ',':
                        self.next()
                self.next()
                n = N('call', '', a, self.last(), [n]+args)
            elif s in ('.', '->'):
                self.next()
                f = self.next()
                n = N('field', f[1], a, f[3], [n])
            elif s in ('++', '--'):
                self.next()
                n = N('post', s, a, self.last(), [n])
            else:
                return n


def strip_comments(t):
    return re.sub(r'/\*.*?\*/|//[^\n]*', lambda m: re.sub(r'[^\n]', ' ', m[0]), t, flags=re.S)


def tail_ret(stmts):
    return bool(stmts) and stmts[-1].k in ('return', 'goto', 'break', 'continue')


def edits(text, name, body):
    """Yield (label, new_body) for each applicable single edit."""
    try:
        p = Parser(body)
        tree = p.block()
    except (ValueError, IndexError):
        return
    t = body
    S = lambda n: t[n.a:n.b]

    def rep(*subs):
        out, last = [], 0
        for a, b, s in sorted(subs, key=lambda x: (x[0], x[1])):
            if a < last:
                return t
            out += [t[last:a], s]
            last = b
        return ''.join(out)+t[last:]

    def par(n):
        return S(n) if n.k in ('id', 'num', 'paren', 'index', 'call', 'field', 'post') else f'({S(n)})'

    nodes = list(tree.walk())
    decls = {}
    for n in nodes:
        if n.k == 'decl':
            for it in n.c:
                decls[it.op[0]] = (n.op, it.op[1], it.op[2], n, it)
    lead = len(tree.c) and next((i for i, s in enumerate(tree.c) if s.k != 'decl'), len(tree.c))
    uses = {v: [m.start() for m in re.finditer(r'(?<!\.)(?<!->)\b'+v+r'\b', strip_comments(t))] for v in decls}
    floaty = {v for v, d in decls.items() if re.search(r'\b(float|double)\b', d[0]) and not d[1]}

    # ---- declarations
    flat = [(d.op, S(it), it) for d in tree.c[:lead] for it in d.c] if lead else []
    simple = lead and all(not it.c for d in tree.c[:lead] for it in d.c)
    if simple and len(flat) > 1:
        a, b = tree.c[0].a, tree.c[lead-1].b
        ind = t[t.rfind('\n', 0, a)+1:a]
        lines = [f'{ty} {s};' for ty, s, _ in flat]
        for i in range(len(lines)):
            rest = lines[:i]+lines[i+1:]
            for j in range(len(lines)):
                if j != i:
                    yield 'declaration move', rep((a, b, ('\n'+ind).join(rest[:j]+[lines[i]]+rest[j:])))
        for i in range(len(lines)):
            for j in range(i+2, len(lines)):
                q = lines[:]
                q[i], q[j] = q[j], q[i]
                yield 'declaration swap', rep((a, b, ('\n'+ind).join(q)))
    scal = {'int': ('unsigned', 'short', 'long'), 'unsigned': ('int',), 'short': ('int',), 'char': ('int', 'unsigned char'),
            'long': ('int',), 'float': ('double',), 'double': ('float',), 'byte': ('int',), 'unsigned int': ('int',)}
    for v, (ty, star, arr, d, it) in decls.items():
        if not star and not arr and ty in scal:
            for q in scal[ty]:
                if len(d.c) == 1:
                    yield f'type {ty}->{q}', rep((d.a, d.a+len(ty), q))
                else:
                    others = ', '.join(S(x) for x in d.c if x is not it)
                    ind = t[t.rfind('\n', 0, d.a)+1:d.a]
                    yield f'type {ty}->{q}', rep((d.a, d.b, f'{ty} {others};\n{ind}{q} {S(it)};'))
        if it.c and it.c[0].k != 'init' and len(d.c) == 1:          # split initialiser
            pass
    masked = strip_comments(t)
    fresh = next(v for v in ('value', 'temp', 'current', 'saved', *(f'value{i}' for i in range(2, 99)))
                 if v not in decls and not re.search(r'\b'+v+r'\b', masked))
    types = re.findall(r'(?:^|[;{}(,]|\bconst\b|\bstruct\b)\s*([A-Za-z_]\w*)\s*\*\s*\w+\s*[;,=)\[]', strip_comments(text[max(0, text.find(body)-400):text.find(body)])+masked, re.M)
    values = ('int', 'float', *(p+' *' for p in [p for p in dict.fromkeys(types) if p not in decls and p not in ('return', 'sizeof', 'void', 'int', 'float')
                                                 and not re.fullmatch(r'[A-Z0-9_]+', p)][:3]))
    names = list(decls)
    for i, v in enumerate(names):                                     # one variable for two roles
        for w in names:
            if v != w and decls[v][:3] == decls[w][:3] and not decls[v][2] and not decls[v][4].c:
                d, it = decls[v][3], decls[v][4]
                if len(d.c) == 1:
                    cut = (d.a, d.b, '')
                else:
                    cut = (d.a, d.b, f'{d.op} '+', '.join(S(x) for x in d.c if x is not it)+';')
                subs = [cut]+[(u, u+len(v), w) for u in uses[v] if not d.a <= u < d.b]
                yield 'reuse variable', rep(*subs)

    # ---- statements
    blocks = [n for n in nodes if n.k == 'block']
    for B in blocks:
        ss = B.c
        first = next((i for i, s in enumerate(ss) if s.k != 'decl'), len(ss))
        for i in range(first, len(ss)):
            if ss[i].k in ('label', 'decl'):
                continue
            for j in range(i+1, min(i+5, len(ss))):
                if ss[j].k in ('label', 'return', 'break', 'continue', 'goto', 'decl') or any(
                        x.k == 'label' for x in ss[i:j]):
                    break
                mid = t[ss[i].b:ss[j].b]
                yield 'statement down', rep((ss[i].a, ss[j].b, mid.lstrip()+t[ss[i].b:ss[i+1].a]+S(ss[i])))
                if j > i+1:
                    yield 'statement up', rep((ss[i].a, ss[j].b, S(ss[j])+t[ss[i].b:ss[i+1].a]+t[ss[i].a:ss[j-1].b]))
        for i, s in enumerate(ss):
            nxt = ss[i+1] if i+1 < len(ss) else None
            ind = t[t.rfind('\n', 0, s.a)+1:s.a]
            ind = ind if not ind.strip() else '    '
            if s.k == 'expr' and s.c[0].k == 'assign' and nxt and nxt.k == 'expr' and nxt.c[0].k == 'assign':
                x, y = s.c[0], nxt.c[0]
                if x.op == y.op == '=' and S(x.c[1]) == S(y.c[1]):
                    yield 'chain assignment', rep((s.a, nxt.b, f'{S(x.c[0])} = {S(y)};'))
                    yield 'chain assignment', rep((s.a, nxt.b, f'{S(y.c[0])} = {S(x)};'))
                if x.op == '=' and y.op == '=' and x.c[0].k == 'id' and re.search(r'\b'+S(x.c[0])+r'\b', S(y.c[1])):
                    u = re.sub(r'\b'+S(x.c[0])+r'\b', lambda m: f'({S(x.c[1])})', S(y.c[1]))
                    yield 'forward value', rep((y.c[1].a, y.c[1].b, u))
            if s.k == 'expr' and s.c[0].k == 'assign' and s.c[0].op == '=' and s.c[0].c[1].k == 'assign':
                x = s.c[0]
                y = x.c[1]
                while y.c[1].k == 'assign':
                    y = y.c[1]
                yield 'split chain', rep((s.a, s.b, f'{S(x.c[1])};\n{ind}{S(x.c[0])} = {S(y.c[1])};'))
                yield 'split chain', rep((s.a, s.b, f'{S(x.c[0])} = {S(y.c[1])};\n{ind}{S(x.c[1])};'))
            if s.k == 'if':
                c, th = s.c[0], s.c[1]
                inner = th.c if th.k == 'block' else [th]
                if len(s.c) == 3:
                    el = s.c[2]
                    yield 'invert if/else', rep((s.a, s.b, f'if ({negate(t, c)}) {S(el) if el.k == "block" else "{ "+S(el)+" }"} '
                                                          f'else {S(th) if th.k == "block" else "{ "+S(th)+" }"}'))
                    ei = el.c if el.k == 'block' else [el]
                    if len(inner) == len(ei) == 1 and inner[0].k == ei[0].k == 'expr':
                        x, y = inner[0].c[0], ei[0].c[0]
                        if x.k == y.k == 'assign' and x.op == y.op and S(x.c[0]) == S(y.c[0]):
                            yield 'if to ternary', rep((s.a, s.b, f'{S(x.c[0])} {x.op} {S(c)} ? {S(x.c[1])} : {S(y.c[1])};'))
                            if x.op == '=':
                                yield 'default then override', rep((s.a, s.b, f'{S(y)};\n{ind}if ({S(c)}) {S(x)};'))
                                yield 'default then override', rep((s.a, s.b, f'{S(x)};\n{ind}if ({negate(t, c)}) {S(y)};'))
                    if inner and ei and S(inner[-1]) == S(ei[-1]) and len(inner) > 1 and len(ei) > 1:
                        yield 'factor tail', rep((inner[-1].a, inner[-1].b, ''), (ei[-1].a, ei[-1].b, ''),
                                                 (s.b, s.b, f'\n{ind}{S(inner[-1])}'))
                    if tail_ret(inner):
                        body2 = '\n'.join(ind+S(x) for x in ei)
                        yield 'drop else', rep((th.b, s.b, '\n'+body2))
                    if nxt and nxt.k == 'expr' and th.k == el.k == 'block' and not tail_ret(inner):
                        yield 'duplicate tail', rep((th.b-1, th.b-1, S(nxt)+'\n'), (el.b-1, el.b-1, S(nxt)+'\n'),
                                                    (nxt.a, nxt.b, ''))
                else:
                    if c.k == 'bin' and c.op == '&&':
                        yield 'nest condition', rep((s.a, s.b, f'if ({S(c.c[0])}) {{ if ({S(c.c[1])}) {S(th)} }}'))
                    if c.k == 'bin' and c.op == '||' and tail_ret(inner):
                        yield 'split condition', rep((s.a, s.b, f'if ({S(c.c[0])}) {S(th)}\n{ind}if ({S(c.c[1])}) {S(th)}'))
                    if len(inner) == 1 and inner[0].k == 'if' and len(inner[0].c) == 2:
                        q = inner[0]
                        yield 'join condition', rep((s.a, s.b, f'if ({par(c)} && {par(q.c[0])}) {S(q.c[1])}'))
                    if B is tree and i == len(ss)-1 and th.k == 'block':
                        yield 'guard return', rep((s.a, s.b, f'if ({negate(t, c)}) return;\n{t[th.a+1:th.b-1]}')) \
                            if not any(x.k == 'decl' for x in inner) else t
                    if B is tree and len(inner) == 1 and inner[0].k == 'return' and not inner[0].c and nxt and not any(
                            x.k in ('decl', 'label') for x in ss[i+1:]):
                        yield 'wrap rest', rep((s.a, nxt.a, f'if ({negate(t, c)}) {{\n{ind}'), (ss[-1].b, ss[-1].b, f'\n{ind}}}'))
                    if tail_ret(inner) and nxt and B is not tree:
                        rest = t[nxt.a:ss[-1].b]
                        yield 'add else', rep((s.b, ss[-1].b, f' else {{\n{ind}{rest}\n{ind}}}'))
                    if nxt and nxt.k == 'if' and len(nxt.c) == 2:
                        yield 'join as else', rep((s.b, nxt.a, ' else '))
                    if i and ss[i-1].k == 'expr' and ss[i-1].c[0].k == 'assign' and len(inner) == 1 and inner[0].k == 'expr' \
                            and inner[0].c[0].k == 'assign' and S(inner[0].c[0].c[0]) == S(ss[i-1].c[0].c[0]):
                        x, y = inner[0].c[0], ss[i-1].c[0]
                        yield 'override to if/else', rep((ss[i-1].a, s.b, f'if ({S(c)}) {S(x)};\n{ind}else {S(y)};'))
            if s.k == 'for':
                a, c, n2, b2 = s.c
                inner = t[b2.a+1:b2.b-1] if b2.k == 'block' else S(b2)
                if not any(x.k == 'continue' for x in b2.walk()):
                    pre = S(a)+';\n'+ind if a.k != 'none' else ''
                    post = f'{ind}    {S(n2)};\n' if n2.k != 'none' else ''
                    if c.k != 'none':
                        yield 'for to while', rep((s.a, s.b, f'{pre}while ({S(c)}) {{{inner.rstrip()}\n{post}{ind}}}'))
                        yield 'for to do', rep((s.a, s.b, f'{pre}do {{{inner.rstrip()}\n{post}{ind}}} while ({S(c)});'))
                if n2.k == 'bin' and n2.op == ',':
                    yield 'swap steps', rep((n2.a, n2.b, f'{S(n2.c[1])}, {S(n2.c[0])}'))
                    if b2.k == 'block':
                        yield 'step into body', rep((n2.a, n2.b, S(n2.c[0])), (b2.b-1, b2.b-1, f'    {S(n2.c[1])};\n{ind}'))
                        yield 'step into body', rep((n2.a, n2.b, S(n2.c[1])), (b2.b-1, b2.b-1, f'    {S(n2.c[0])};\n{ind}'))
                elif b2.k == 'block' and b2.c and b2.c[-1].k == 'expr' and b2.c[-1].c[0].k in ('post', 'un', 'assign') \
                        and n2.k != 'none':
                    q = b2.c[-1]
                    yield 'body into step', rep((n2.b, n2.b, f', {S(q.c[0])}'), (q.a, q.b, ''))
                    yield 'body into step', rep((n2.a, n2.a, f'{S(q.c[0])}, '), (q.a, q.b, ''))
                if a.k == 'bin' and a.op == ',':
                    yield 'init before loop', rep((s.a, s.a, f'{S(a.c[0])};\n{ind}'), (a.a, a.b, S(a.c[1])))
                    yield 'init before loop', rep((s.a, s.a, f'{S(a.c[1])};\n{ind}'), (a.a, a.b, S(a.c[0])))
                elif a.k == 'assign':
                    yield 'init before loop', rep((s.a, s.a, f'{S(a)};\n{ind}'), (a.a, a.b, ''))
                if i and ss[i-1].k == 'expr' and ss[i-1].c[0].k == 'assign':
                    yield 'init into loop', rep((ss[i-1].a, ss[i-1].b, ''), (a.a, a.b, S(ss[i-1].c[0])+(', '+S(a) if a.k != 'none' else '')))
            if s.k == 'while':
                yield 'while to do', rep((s.a, s.b, f'if ({S(s.c[0])}) do {S(s.c[1])} while ({S(s.c[0])});'))
                yield 'while to do', rep((s.a, s.b, f'do {S(s.c[1])} while ({S(s.c[0])});'))
            if s.k == 'do':
                yield 'do to while', rep((s.a, s.b, f'while ({S(s.c[0])}) {S(s.c[1])}'))
            if s.k == 'expr' and s.c[0].k == 'assign' and s.c[0].op == '=' and s.c[0].c[1].k == 'cond':
                x = s.c[0]
                c, y, z = x.c[1].c
                yield 'ternary to if', rep((s.a, s.b, f'if ({S(c)}) {S(x.c[0])} = {S(y)};\n{ind}else {S(x.c[0])} = {S(z)};'))
                yield 'ternary to override', rep((s.a, s.b, f'{S(x.c[0])} = {S(z)};\n{ind}if ({S(c)}) {S(x.c[0])} = {S(y)};'))
            if s.k in ('expr', 'if', 'return', 'while', 'for') and s.c and s.k not in ('while', 'for') or s.k == 'for':
                roots = [s.c[0]] if s.k != 'for' else [s.c[0]]
                cand = []
                for r in roots:
                    for q in r.walk():
                        if q.k in ('bin', 'call', 'index', 'field', 'cast', 'cond') and not (
                                q is r and s.k == 'expr') and q.op not in (',', '&&', '||'):
                            cand.append(q)
                lhs = s.c[0].c[0] if s.c[0].k == 'assign' else None
                for q in cand[:40]:
                    if q is lhs or q.b-q.a > 160:
                        continue
                    for ty in (*values, 'double'):
                        isf = q.k in ('bin', 'call', 'cond', 'cast') or True
                        if ty == 'double' and q.k in ('index', 'field') or ty[-1] == '*' and q.k in ('bin', 'cond') and q.op not in '+-':
                            continue
                        yield f'capture {ty}', rep((s.a, s.b, '{\n'+ind+f'    {ty}{"" if ty[-1] == "*" else " "}{fresh} = {S(q)};\n{ind}    '
                                                              + t[s.a:q.a]+fresh+t[q.b:s.b]+f'\n{ind}}}'))
                if s.k == 'expr' and lhs is not None and lhs.k == 'id' and S(lhs) in decls and s.c[0].op == '=':
                    d = decls[S(lhs)]
                    if not d[2]:
                        yield 'named copy', rep((s.a, s.b, f'{{\n{ind}    {d[0]} {d[1]}{fresh} = {S(s.c[0].c[1])};\n{ind}    '
                                                           f'{S(lhs)} = {fresh};\n{ind}}}'))
                if s.k == 'expr' and s.c[0].k == 'assign' and s.c[0].op == '=' and s.c[0].c[1].k == 'bin':
                    x, r = s.c[0], s.c[0].c[1]
                    if r.op in '+-*/|&^' and r.c[1].k != 'none':
                        yield 'accumulate', rep((s.a, s.b, f'{S(x.c[0])} = {S(r.c[0])};\n{ind}{S(x.c[0])} {r.op}= {S(r.c[1])};'))
        # move a declaration with initialiser apart / together
        for i, s in enumerate(ss):
            if s.k == 'decl' and len(s.c) == 1 and s.c[0].c and s.c[0].c[0].k != 'init' and first < len(ss):
                it = s.c[0]
                eq = t.find('=', it.a)
                yield 'split initialiser', rep((it.a, it.b, t[it.a:eq].rstrip()),
                                               (ss[first-1].b, ss[first-1].b, f'\n    {it.op[0]} = {S(it.c[0])};'))
            if s.k == 'decl':
                for it in s.c:
                    if not it.c and not it.op[2]:
                        q = ss[first] if first < len(ss) else None
                        if q and q.k == 'expr' and q.c[0].k == 'assign' and q.c[0].op == '=' and S(q.c[0].c[0]) == it.op[0]:
                            yield 'join initialiser', rep((it.b, it.b, f' = {S(q.c[0].c[1])}'), (q.a, q.b, ''))
            if s.k == 'decl' and B is not tree:                        # widen scope
                for it in s.c:
                    others = [S(x) for x in s.c if x is not it]
                    if it.c and it.c[0].k == 'init':
                        continue
                    keep = f'{s.op} {", ".join(others)};' if others else ''
                    if it.c:
                        keep += f'{it.op[0]} = {S(it.c[0])};' if first == i+1 and not others else '@'
                    if '@' in keep:
                        continue
                    nm = t[it.a:it.b].split('=')[0].strip()
                    at = tree.c[0].a
                    yield 'widen scope', rep((at, at, f'{s.op} {nm};\n    '), (s.a, s.b, keep))
                    if lead:
                        at = tree.c[lead-1].b
                        yield 'widen scope', rep((at, at, f'\n    {s.op} {nm};'), (s.a, s.b, keep))

    # ---- values and lifetimes
    line = lambda a: t.rfind('\n', 0, a)+1
    indent = lambda a: (lambda w: w if not w.strip() else '    ')(t[line(a):a])
    top = tree.c[lead-1].b if lead else tree.a+1
    for B in blocks:                                                   # cache a repeated expression
        ss = B.c
        first = next((i for i, s in enumerate(ss) if s.k != 'decl'), len(ss))
        spots = {}
        for i in range(first, len(ss)):
            for q in ss[i].walk():
                if q.k in ('field', 'index', 'bin', 'cast', 'un') and q.op not in (',', '&&', '||', '=', '++', '--') \
                        and q.b-q.a < 120 or q.k == 'id' and q.op not in decls:
                    spots.setdefault(S(q), []).append((i, q))
        calls = {id(c.c[0]) for s in ss for c in s.walk() if c.k == 'call'}
        left = {id(c.c[0]) for s in ss for c in s.walk() if c.k in ('assign', 'post') or c.k == 'un' and c.op in '&++--'}
        for key, uses_ in spots.items():
            uses_ = [(i, q) for i, q in uses_ if id(q) not in calls and id(q) not in left]
            if len(uses_) < 2 or len(uses_) > 12:
                continue
            for cnt in {len(uses_), 2}:
                use = uses_[:cnt]
                if any(use[k][1].b > use[k+1][1].a for k in range(len(use)-1)):
                    continue
                at = ss[use[0][0]]
                ind = indent(at.a)
                for ty in (values if not re.search(r'\d\.\d|sizeof', key) else ('float',)):
                    yield f'cache {ty}', rep((top, top, f'\n    {ty}{"" if ty[-1] == "*" else " "}{fresh};'), (at.a, at.a, f'{fresh} = {key};\n{ind}'),
                                             *[(q.a, q.b, fresh) for _, q in use])
        for v, d in decls.items():                                     # a reused variable gets one name per value
            if d[2] or d[4].c:
                continue
            at = [s for s in ss if s.k == 'expr' and s.c[0].k == 'assign' and s.c[0].op == '=' and S(s.c[0].c[0]) == v
                  and not re.search(r'(?<!\.)(?<!->)\b'+v+r'\b', masked[s.c[0].c[1].a:s.c[0].c[1].b])]
            rest = [x for x in uses[v] if x >= d[3].b]
            if len(at) < 2 or len(at) > 12 or rest[0] < at[0].a or rest[-1] >= B.b:
                continue
            names = [n for n in (f'{v}{k}' for k in range(1, 40)) if n not in masked][:len(at)-1]
            parts = []
            for k, n in enumerate(names):
                end = at[k+2].a if k+2 < len(at) else B.b
                parts.append((f'\n{indent(d[3].a)}{d[0]} {d[1]}{n};', [(x, x+len(v), n) for x in rest if at[k+1].a <= x < end]))
            yield 'separate values', rep((d[3].b, d[3].b, ''.join(q[0] for q in parts)), *[x for q in parts for x in q[1]])
            if len(parts) > 1:
                for q in parts:
                    yield 'separate values', rep((d[3].b, d[3].b, q[0]), *q[1])
        for i, s in enumerate(ss):                                     # remove a local that only names a value
            if s.k == 'expr' and s.c[0].k == 'assign' and s.c[0].op == '=' and s.c[0].c[0].k == 'id' \
                    and S(s.c[0].c[0]) in decls and s.c[0].c[1].k != 'assign':
                v = S(s.c[0].c[0])
                u = [x for x in uses[v] if x >= s.b]
                if 0 < len(u) <= 8:
                    e = s.c[0].c[1]
                    d, it = decls[v][3], decls[v][4]
                    subs = [(s.a, s.b, '')]+[(x, x+len(v), par(e)) for x in u]
                    yield 'inline value', rep(*subs)
                    if len(d.c) == 1 and not it.c and len(uses[v]) == len(u)+2:
                        yield 'inline value', rep((d.a, d.b, ''), *subs)
            if s.k in ('for', 'while', 'do', 'if', 'block') and B.b-B.a:      # separate variable for this statement
                for v, d in decls.items():
                    inside = [x for x in uses[v] if s.a <= x < s.b]
                    if inside and len(inside) < len(uses[v])-1 and not d[2] and not d[4].c and d[3].a < s.a:
                        yield 'separate variable', rep((d[3].b, d[3].b, f'\n{indent(d[3].a)}{d[0]} {d[1]}{fresh};'),
                                                       *[(x, x+len(v), fresh) for x in inside])
            run = ss[i:i+3]                                            # component copies and struct copies
            if len(run) == 3 and all(r.k == 'expr' and r.c[0].k == 'assign' and r.c[0].op == '='
                                     and r.c[0].c[0].k == r.c[0].c[1].k == 'field' for r in run):
                f = [(S(r.c[0].c[0].c[0]), r.c[0].c[0].op, S(r.c[0].c[1].c[0]), r.c[0].c[1].op) for r in run]
                if [x[1] for x in f] == [x[3] for x in f] == ['x', 'y', 'z'] and len({x[0] for x in f}) == len({x[2] for x in f}) == 1:
                    for l, r in ((f[0][0], f[0][2]), ('*'+f[0][0], f[0][2]), (f[0][0], '*'+f[0][2]), ('*'+f[0][0], '*'+f[0][2])):
                        yield 'struct copy', rep((run[0].a, run[2].b, f'{l} = {r};'))
            if s.k == 'if' and len(s.c) == 2 and i+1 < len(ss) and ss[i+1].k == 'return' and ss[i+1].c:
                q = s.c[1].c[0] if s.c[1].k == 'block' and len(s.c[1].c) == 1 else s.c[1]
                if q.k == 'return' and q.c:
                    yield 'return ternary', rep((s.a, ss[i+1].b, f'return {S(s.c[0])} ? {S(q.c[0])} : {S(ss[i+1].c[0])};'))
                    yield 'return order', rep((s.a, ss[i+1].b, f'if ({negate(t, s.c[0])}) {S(ss[i+1])}\n{indent(s.a)}{S(q)}'))
    for n in nodes:
        if n.k in ('for', 'while', 'do'):
            b2 = n.c[-1]
            if b2.k == 'block' and b2.c:
                q = b2.c[-1]
                if q.k == 'if' and len(q.c) == 2 and q.c[1].k == 'block' and not any(x.k == 'decl' for x in q.c[1].c):
                    yield 'guard continue', rep((q.a, q.b, f'if ({negate(t, q.c[0])}) continue;\n{t[q.c[1].a+1:q.c[1].b-1]}'))
                for i, q in enumerate(b2.c[:-1]):
                    if q.k == 'if' and len(q.c) == 2:
                        inner = q.c[1].c if q.c[1].k == 'block' else [q.c[1]]
                        if len(inner) == 1 and inner[0].k == 'continue' and not any(x.k == 'decl' for x in b2.c[i+1:]):
                            yield 'wrap continue', rep((q.a, b2.c[i+1].a, f'if ({negate(t, q.c[0])}) {{\n{indent(q.a)}'),
                                                       (b2.c[-1].b, b2.c[-1].b, f'\n{indent(q.a)}}}'))
            if n.k == 'for':
                a, c, st, _ = n.c
                if a.k == 'assign' and a.c[0].k == 'id' and S(a.c[1]) == '0' and c.k == 'bin' and c.op == '<' \
                        and S(c.c[0]) == S(a.c[0]) and st.k == 'post' and st.op == '++':
                    v = S(a.c[0])
                    if not re.search(r'(?<!\.)(?<!->)\b'+v+r'\b', masked[n.c[3].a:n.c[3].b]):
                        e = par(c.c[1])
                        yield 'count down', rep((a.a, st.b, f'{v} = {S(c.c[1])}; {v} > 0; {v}--'))
                        yield 'count down', rep((a.a, st.b, f'{v} = {S(c.c[1])}; {v}; {v}--'))
        if n.k == 'bin' and n.op in ('&&', '||'):
            yield 'swap condition', rep((n.a, n.b, f'{S(n.c[1])} {n.op} {S(n.c[0])}'))
        if n.k == 'bin' and n.op in FLIP:
            for q in n.c:
                if q.k in ('id', 'field', 'index', 'un', 'call'):
                    for ty in ('unsigned', 'short', 'unsigned char'):
                        yield f'cast {ty}', rep((q.a, q.b, f'({ty}){S(q)}'))

    # ---- expressions
    for n in nodes:
        if n.k == 'bin':
            x, y = n.c
            if n.op in '+*&|^' and len(n.op) == 1:
                yield 'commute', rep((n.a, n.b, f'{par(y) if y.k == "bin" else S(y)} {n.op} {par(x) if x.k == "bin" and x.op != n.op and n.op != "+" else S(x)}'))
                if x.k == 'bin' and x.op == n.op:
                    yield 'reassociate', rep((n.a, n.b, f'{S(x.c[0])} {n.op} ({S(x.c[1])} {n.op} {S(y)})'))
                    yield 'rotate', rep((n.a, n.b, f'{S(x.c[0])} {n.op} {S(y)} {n.op} {S(x.c[1])}'))
            if n.op == '-' and x.k == 'bin' and x.op in '+-':
                yield 'rotate', rep((n.a, n.b, f'{S(x.c[0])} - {S(y)} {x.op} {S(x.c[1])}'))
            if n.op in FLIP:
                yield 'flip compare', rep((n.a, n.b, f'{S(y)} {FLIP[n.op]} {S(x)}'))
            if n.op == '*' and x.k == 'bin' and x.op == '/':
                yield 'rotate', rep((n.a, n.b, f'{S(x.c[0])} * {S(y)} / {S(x.c[1])}'))
            if n.op == '/' and x.k == 'bin' and x.op == '*':
                yield 'rotate', rep((n.a, n.b, f'{S(x.c[0])} / {S(y)} * {S(x.c[1])}'))
            if n.op in ('<', '<=', '>', '>=') and y.k == 'num' and re.fullmatch(r'\d+', S(y)):
                v = int(S(y))
                new = {'<': ('<=', v-1), '<=': ('<', v+1), '>': ('>=', v+1), '>=': ('>', v-1)}[n.op]
                yield 'bound form', rep((n.a, n.b, f'{S(x)} {new[0]} {new[1]}'))
            if n.op in ('!=', '==') and S(y) in ('0', 'NULL'):
                yield 'zero test', rep((n.a, n.b, S(x) if n.op == '!=' else '!'+par(x)))
            if n.op in '+-*/' and len(n.op) == 1:
                for ty in ('float', 'double', 'int'):
                    yield f'cast {ty}', rep((n.a, n.b, f'({ty})({S(n)})'))
        if n.k in ('field', 'index', 'id') and n.k != 'id' or (n.k == 'id' and n.op in floaty):
            yield 'cast double', rep((n.a, n.b, f'(double){S(n)}'))
        if n.k == 'cast':
            yield 'drop cast', rep((n.a, n.b, S(n.c[0])))
        if n.k == 'num' and n.op != 'sizeof':
            s = S(n)
            if re.fullmatch(r'\d*\.\d*[fF]', s):
                yield 'literal type', rep((n.a, n.b, s[:-1]))
            elif re.fullmatch(r'\d*\.\d*', s):
                yield 'literal type', rep((n.a, n.b, s+'f'))
                if float(s) == int(float(s)):
                    yield 'literal type', rep((n.a, n.b, str(int(float(s)))))
            elif re.fullmatch(r'\d+', s):
                yield 'literal type', rep((n.a, n.b, s+'.0'))
                yield 'literal type', rep((n.a, n.b, s+'.0f'))
        if n.k == 'un' and n.op == '!':
            yield 'zero test', rep((n.a, n.b, f'{par(n.c[0])} == 0'))
        if n.k == 'post' or n.k == 'un' and n.op in ('++', '--'):
            x = n.c[0]
            o = n.op
            yield 'increment', rep((n.a, n.b, f'{o}{S(x)}' if n.k == 'post' else f'{S(x)}{o}'))
            yield 'increment', rep((n.a, n.b, f'{S(x)} {o[0]}= 1'))
        if n.k == 'assign':
            x, y = n.c
            if n.op != '=':
                yield 'expand assignment', rep((n.a, n.b, f'{S(x)} = {S(x)} {n.op[:-1]} {par(y)}'))
                if n.op in ('+=', '*='):
                    yield 'expand assignment', rep((n.a, n.b, f'{S(x)} = {par(y)} {n.op[:-1]} {S(x)}'))
            elif y.k == 'bin' and y.op in '+-*/&|^' and S(y.c[0]) == S(x):
                yield 'compound assignment', rep((n.a, n.b, f'{S(x)} {y.op}= {S(y.c[1])}'))
            if n.op == '=' and y.k != 'cast':
                for ty in ('float', 'double', 'int'):
                    yield f'cast {ty}', rep((y.a, y.b, f'({ty}){par(y)}'))
        if n.k == 'un' and n.op == '&' and n.c[0].k == 'index':
            q = n.c[0]
            yield 'address form', rep((n.a, n.b, f'({S(q.c[0])} + {par(q.c[1])})'))
        if n.k == 'cond':
            c, x, y = n.c
            yield 'invert ternary', rep((n.a, n.b, f'{negate(t, c)} ? {S(y)} : {S(x)}'))
        if n.k in ('if', 'while') and n.c[0].k in ('id', 'field', 'index', 'call'):
            c = n.c[0]
            yield 'zero test', rep((c.a, c.b, f'{S(c)} != 0'))
        if n.k == 'paren' and n.c[0].k in ('id', 'field', 'call', 'index', 'num'):
            yield 'drop parentheses', rep((n.a, n.b, S(n.c[0])))


def negate(t, c):
    s = t[c.a:c.b]
    if c.k == 'bin' and c.op in NEG:
        return f'{t[c.c[0].a:c.c[0].b]} {NEG[c.op]} {t[c.c[1].a:c.c[1].b]}'
    if c.k == 'un' and c.op == '!':
        x = c.c[0]
        x = x.c[0] if x.k == 'paren' else x
        return t[x.a:x.b]
    if c.k == 'bin' and c.op in ('&&', '||'):
        o = '||' if c.op == '&&' else '&&'
        return f'({negate(t, c.c[0])}) {o} ({negate(t, c.c[1])})'
    return f'!{s}' if c.k in ('id', 'call', 'field', 'index', 'paren') else f'!({s})'


def shuffles(body, count, rng):
    """Random orders of the plain function-scope declarations, for states where only stack homes are wrong."""
    try:
        tree = Parser(body).block()
    except (ValueError, IndexError):
        return
    lead = next((i for i, s in enumerate(tree.c) if s.k != 'decl'), len(tree.c))
    decls = tree.c[:lead]
    flat = [f'{d.op} {body[it.a:it.b]};' for d in decls for it in d.c if not it.c]
    fixed = [body[d.a:d.b] if not d.c else f'{d.op} '+', '.join(body[it.a:it.b] for it in d.c if it.c)+';'
             for d in decls if not d.c or any(it.c for it in d.c)]
    if len(flat) < 2:
        return
    a, b = decls[0].a, decls[-1].b
    for _ in range(count):
        q = flat[:]
        if rng.random() < .5:
            rng.shuffle(q)
        else:
            for _ in range(rng.choice((2, 3, 4))):
                q.insert(rng.randrange(len(q)), q.pop(rng.randrange(len(q))))
        out = q+fixed if rng.random() < .5 else fixed+q
        yield body[:a]+'\n    '.join(out)+body[b:]
