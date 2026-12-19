"""The inverse of the matching search: from a matching unit, find simpler source that keeps the object.

  python tools/tidy.py TU [--file COPY.c] [--rules cast,parens,...] [--out OUT.c] [--gcc] [--jobs 12] [--report R.json]

The matching search (tools/bsearch.py) looks for a spelling that produces the original code. This tool starts where
that ends. It proposes small simplifying edits inside function bodies, compiles each one as the whole unit and keeps
it only when the object is unchanged (tools/keep.py: every byte, fixup and symbol). With --gcc an edit must also
add no warning when the native port compiles the unit with -Wconversion: a cast whose removal makes GCC warn is a
real conversion and stays, a cast that is silent in both compilers is noise.

Rules (each edit is one place):
  cast      remove an explicit cast `(T)x`
  parens    remove parentheses around a primary expression, doubled parentheses, a whole right-hand side, `return (x)`
  compound  `a = a + b;`  ->  `a += b;`   (also - * / % & | ^ << >>)
  incr      `a += 1;` -> `a++;`,  `a -= 1;` -> `a--;`   (statements and for-steps)
  index     `*(p + i)` -> `p[i]`,  `(*p).m` -> `p->m`,  `&p[0]` -> `p`
  block     remove the braces of a bare block that declares nothing
  return    remove `return;` at the very end of a void function
  empty     remove an empty statement `;;`
  fraction  a long decimal that is exactly a ratio of small integers: `0.03333333333333333` -> `(1.0 / 30)`,
            and `x * 0.14285714285714285` -> `x / 7.0` (the compiler turns a division by a constant into that product)

Edits are tested one by one, then together; a set that fails together is split until the largest kept set is found.
Rounds repeat because one removal exposes the next (nested casts). The result is written to --out (default
build/tidy/<file>) and never to src/: read the diff, take what is better, and say why the rest stays.
The report lists per rule what was tried and kept, and where the compiler needs the construct (rejected edits):
those places are the matching constraints worth a comment.

Reusable outside MDK: the only project parts are `build()` (compile one unit, return a comparable object identity)
and `gcc_warnings()`.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOKEN = re.compile(r'''
   (?P<ws>[ \t\r\n]+)
 | (?P<lc>//[^\n]*)
 | (?P<bc>/\*.*?\*/)
 | (?P<pp>^[ \t]*\#(?:\\\r?\n|[^\n])*)
 | (?P<str>L?"(?:[^"\\\n]|\\.)*")
 | (?P<chr>L?'(?:[^'\\\n]|\\.)*')
 | (?P<num>\.?\d(?:[eEpP][-+]|[\w.])*)
 | (?P<id>[A-Za-z_]\w*)
 | (?P<op>->|\+\+|--|<<=|>>=|<<|>>|<=|>=|==|!=|&&|\|\||[-+*/%&|^]=|\.\.\.|[-+*/%&|^~!<>=?:;,.(){}\[\]])
 | (?P<other>.)
''', re.S | re.M | re.X)

KEYWORD_TYPES = set('int char short long float double unsigned signed void struct union enum const volatile '
                    '__int64 far near __far __near'.split())
CONTROL = set('if while for switch return sizeof do else case goto'.split())
BINOPS = ('+', '-', '*', '/', '%', '&', '|', '^', '<<', '>>')
RULES = ('cast', 'parens', 'compound', 'incr', 'index', 'block', 'return', 'empty', 'fraction')


class Tok:
    __slots__ = ('kind', 'text', 'start', 'end')

    def __init__(self, kind, text, start):
        self.kind, self.text, self.start, self.end = kind, text, start, start+len(text)

    def __repr__(self):
        return f'{self.kind}:{self.text!r}'


def lex(text):
    """Significant tokens only (no white space, comments or preprocessor lines)."""
    return [Tok(m.lastgroup, m.group(), m.start()) for m in TOKEN.finditer(text)
            if m.lastgroup not in ('ws', 'lc', 'bc', 'pp')]


def typedef_names(*texts):
    names = set()
    for t in texts:
        t = re.sub(r'/\*.*?\*/|//[^\n]*', ' ', t, flags=re.S)
        names.update(re.findall(r'\btypedef\b[^;{}]*?\b([A-Za-z_]\w*)\s*(?:\[[^\]]*\]\s*)*;', t))
        names.update(re.findall(r'\}\s*\**\s*([A-Za-z_]\w*)\s*(?:\[[^\]]*\]\s*)*;', t))
        names.update(re.findall(r'\btypedef\b[^;{}]*\(\s*\*\s*([A-Za-z_]\w*)\s*\)', t))
    return names


def match_pairs(toks):
    pair, stack = {}, []
    for i, t in enumerate(toks):
        if t.kind != 'op':
            continue
        if t.text in '([{':
            stack.append(i)
        elif t.text in ')]}' and stack:
            j = stack.pop()
            pair[i], pair[j] = j, i
    return pair


def bodies(toks, pair):
    """(open, close) token indices of function bodies: a `{` at file level that follows `)`."""
    out, depth, i = [], 0, 0
    while i < len(toks):
        t = toks[i]
        if t.kind == 'op' and t.text == '{' and i in pair:
            if depth == 0 and i and toks[i-1].kind == 'op' and toks[i-1].text == ')':
                out.append((i, pair[i]))
            i = pair[i]+1                                               # initialisers and bodies are skipped as a whole
            continue
        i += 1
    return out


def primary_end(toks, pair, i, stop):
    """Index after the primary expression that starts at i (identifier or literal with . -> [] () suffixes), or None."""
    if i >= stop or toks[i].kind not in ('id', 'num', 'str', 'chr') or toks[i].text in CONTROL | KEYWORD_TYPES:
        return None
    literal = toks[i].kind != 'id'
    i += 1
    while i < stop and not literal:
        t = toks[i]
        if t.kind == 'op' and t.text in ('.', '->') and i+1 < stop and toks[i+1].kind == 'id':
            i += 2
        elif t.kind == 'op' and t.text in ('[', '(') and i in pair and pair[i] < stop:
            i = pair[i]+1
        else:
            break
    return i


def lvalue_end(toks, pair, i, stop):
    """Like primary_end but for something assignable (no call at the end, may start with `*`)."""
    j = i
    while j < stop and toks[j].kind == 'op' and toks[j].text == '*':
        j += 1
    e = primary_end(toks, pair, j, stop)
    if e is None or toks[j].kind != 'id' or (toks[e-1].kind == 'op' and toks[e-1].text == ')'):
        return None
    return e


def spell(toks, a, b):
    return ' '.join(t.text for t in toks[a:b])


def as_fraction(literal):
    """`(p.0 / q)` when a long decimal double literal is exactly p/q for small p and q, else None."""
    if not re.fullmatch(r"\d*\.\d{10,}", literal):
        return None
    value = float(literal)
    for q in range(2, 1001):
        p = round(value*q)
        if 0 < p <= 2000 and p % q and float(p)/q == value:
            return f"({p}.0 / {q})"
    return None


def proposals(text, types, rules):
    """[(start, end, replacement, rule, note)] on the text; they may overlap, the rounds sort that out."""
    toks = lex(text)
    pair = match_pairs(toks)
    out = []

    def line(i):
        return text.count('\n', 0, toks[i].start)+1

    def add(a, b, new, rule, i):
        out.append((a, b, new, rule, f'{line(i)}: {text[a:b].strip()[:60]!r} -> {new.strip()[:60]!r}'))

    def is_type(a, b):
        """Tokens a..b (inside parentheses) spell a type name."""
        if a >= b:
            return False
        words = toks[a:b]
        if any(t.kind not in ('id', 'op') or (t.kind == 'op' and t.text != '*') for t in words):
            return False
        ids = [t.text for t in words if t.kind == 'id']
        if not ids or words[0].kind != 'id':
            return False
        stars = [k for k, t in enumerate(words) if t.kind == 'op']
        if stars and stars != list(range(len(words)-len(stars), len(words))):
            return False                                                # stars only at the end
        if any(w in KEYWORD_TYPES for w in ids):
            return all(w in KEYWORD_TYPES or w in types or k == 1 and ids[0] in ('struct', 'union', 'enum')
                       for k, w in enumerate(ids))
        return len(ids) == 1 and ids[0] in types

    for lo, hi in bodies(toks, pair):
        for i in range(lo+1, hi):
            t = toks[i]
            prev, nxt = toks[i-1], toks[i+1]
            if 'fraction' in rules and t.kind == 'num':
                frac = as_fraction(t.text)
                if frac:
                    inside = prev.text == '(' and nxt.text == ')'              # already parenthesised: keep one pair
                    add(t.start, t.end, frac[1:-1] if inside else frac, 'fraction', i)
                    # `x * 0.142857...` is what this compiler makes of `x / 7.0`: offer the division itself
                    a, b = (i-1, i+1) if inside else (i, i)
                    if frac.startswith('(1.0 / ') and toks[a-1].kind == 'op' and toks[a-1].text == '*':
                        add(toks[a-1].start, toks[b].end, '/ '+frac[7:-1]+'.0', 'fraction', i)
            if t.kind == 'op' and t.text == '(' and i in pair:
                j = pair[i]
                after = toks[j+1] if j+1 <= hi else None
                called = prev.kind in ('id', 'num') and prev.text not in CONTROL or prev.kind == 'op' and prev.text in (')', ']')
                if 'cast' in rules and not called and prev.text != 'sizeof' and is_type(i+1, j) and after is not None and (
                        after.kind in ('id', 'num', 'str', 'chr') or after.kind == 'op' and after.text in ('(', '-', '!', '~', '*', '&', '+', '++', '--')):
                    a, b = t.start, after.start
                    add(a, b, '', 'cast', i)
                    continue
                if 'parens' in rules and not called and prev.text not in ('sizeof', 'if', 'while', 'for', 'switch') and not is_type(i+1, j):
                    inner_primary = primary_end(toks, pair, i+1, j) == j
                    doubled = toks[i+1].kind == 'op' and toks[i+1].text == '(' and pair.get(i+1) == j-1
                    whole = (prev.kind == 'op' and prev.text in ('=', '+=', '-=', '*=', '/=', '&=', '|=', '^=', '<<=', '>>=')
                             or prev.kind == 'id' and prev.text == 'return') and after is not None and after.text == ';'
                    if (inner_primary or doubled or whole) and j > i+1:
                        new = text[t.end:toks[j].start]
                        if prev.kind == 'id' and prev.end == t.start:
                            new = ' '+new                               # `return(x)` -> `return x`
                        add(t.start, toks[j].end, new, 'parens', i)
            if 'index' in rules and t.kind == 'op' and t.text == '*' and nxt.text == '(' and i+1 in pair and \
                    not (prev.kind in ('id', 'num', 'str', 'chr') and prev.text not in CONTROL or prev.text in (')', ']')):
                j = pair[i+1]
                if toks[i+2].kind == 'id' and toks[i+3].text == '+' and j > i+4:
                    e = primary_end(toks, pair, i+2, j)
                    if e == i+3 and all(x.text not in (',', '?') for x in toks[i+4:j]):
                        new = f'{toks[i+2].text}[{text[toks[i+4].start:toks[j].start].strip()}]'
                        add(t.start, toks[j].end, new, 'index', i)
            if 'index' in rules and t.kind == 'op' and t.text == '(' and nxt.text == '*' and i in pair and pair[i] == i+3 \
                    and toks[i+2].kind == 'id' and toks[i+4].text == '.' and not (prev.kind == 'id' and prev.text not in CONTROL):
                add(t.start, toks[i+4].end, toks[i+2].text+'->', 'index', i)
            if 'index' in rules and t.kind == 'op' and t.text == '&' and nxt.kind == 'id' and toks[i+2].text == '[' \
                    and toks[i+3].text == '0' and toks[i+4].text == ']' and toks[i+5].text not in ('.', '->', '[') \
                    and not (prev.kind in ('id', 'num') and prev.text not in CONTROL or prev.text in (')', ']')):
                add(t.start, toks[i+4].end, nxt.text, 'index', i)
            start_of_statement = prev.kind == 'op' and prev.text in (';', '{', '}', ')', ':') or prev.kind == 'id' and prev.text == 'else'
            if start_of_statement and ('compound' in rules or 'incr' in rules):
                e = lvalue_end(toks, pair, i, hi)
                if e is not None and e < hi:
                    lv = spell(toks, i, e)
                    if 'compound' in rules and toks[e].text == '=':
                        e2 = lvalue_end(toks, pair, e+1, hi)
                        if e2 is not None and spell(toks, e+1, e2) == lv and toks[e2].text in BINOPS:
                            semi = next(k for k in range(e2, hi+1) if toks[k].text == ';')
                            again = any(spell(toks, k, k+e-i) == lv for k in range(e2+1, semi))
                            if not again:                               # `d = d * d * d` reads better as it is
                                add(toks[e].start, toks[e2].end, toks[e2].text+'=', 'compound', i)
                    if 'incr' in rules and toks[e].text in ('+=', '-=') and toks[e+1].text == '1' and toks[e+2].text in (';', ')', ','):
                        add(toks[e-1].end, toks[e+1].end, '++' if toks[e].text == '+=' else '--', 'incr', i)
            if 'incr' in rules and prev.kind == 'op' and prev.text in (';', ',') and t.kind == 'id':
                e = lvalue_end(toks, pair, i, hi)                       # the step of a for statement
                if e is not None and toks[e].text in ('+=', '-=') and toks[e+1].text == '1' and toks[e+2].text == ')':
                    add(toks[e-1].end, toks[e+1].end, '++' if toks[e].text == '+=' else '--', 'incr', i)
            if 'block' in rules and t.kind == 'op' and t.text == '{' and i in pair and prev.kind == 'op' and prev.text in (';', '{', '}'):
                j = pair[i]
                first = toks[i+1]
                declares = first.kind == 'id' and (first.text in KEYWORD_TYPES | {'static', 'register', 'extern'} or first.text in types)
                if not declares and j > i+1:
                    out.append((t.start, toks[j].end, None, 'block', f'{line(i)}: bare block'))
            if 'empty' in rules and t.kind == 'op' and t.text == ';' and prev.kind == 'op' and prev.text in (';', '{', '}'):
                add(t.start, t.end, '', 'empty', i)
        if 'return' in rules and hi >= 3 and toks[hi-1].text == ';' and toks[hi-2].text == 'return' and toks[hi-3].text in (';', '}', '{'):
            add(toks[hi-2].start, toks[hi-1].end, '', 'return', hi-2)
    fixed = []
    for a, b, new, rule, note in out:
        if new is None:                                                 # a bare block: drop only the two braces
            fixed.append((a, b, text[a+1:b-1], rule, note))
        else:
            fixed.append((a, b, new, rule, note))
    return fixed


def tidy_ws(text, a, b, new):
    """Apply one edit; keep the number of lines and do not leave doubled blanks behind."""
    old = text[a:b]
    missing = old.count('\n')-new.count('\n')
    if missing > 0:
        new += '\n'*missing                                             # line numbers reach the code through __LINE__
    if new == '' and a and b < len(text) and text[a-1] == ' ' and text[b] == ' ':
        b += 1
    return text[:a]+new+text[b:]


def apply(text, edits):
    """Apply edits that do not overlap (the caller chose them), last first."""
    for a, b, new, *_ in sorted(edits, key=lambda e: -e[0]):
        text = tidy_ws(text, a, b, new)
    return text


def disjoint(edits):
    """Outermost first: a later round takes what was nested inside."""
    chosen, end = [], -1
    for e in sorted(edits, key=lambda e: (e[0], -e[1])):
        if e[0] >= end:
            chosen.append(e)
            end = e[1]
    return chosen


# ---- project part: compile one unit, and ask the port's compiler for warnings -----------------------------------

class Project:
    def __init__(self, tu, work):
        root = Path(__file__).resolve().parents[1]
        sys.path.insert(0, str(root/'tools'))
        import cc
        import compare
        import keep
        import symbols
        self.cc, self.compare, self.keep = cc, compare, keep
        self.root, self.tu, self.work = root, tu, Path(work)
        entry = symbols.ledger()['tus'][tu]
        self.prof = cc.profile(entry['profile'])
        if self.prof['tool'] != 'wcc386':
            raise SystemExit('tidy.py handles the Watcom C units')
        cc.install(self.prof['install'])
        self.home = (root/tu).parent
        self.gcc = None

    def build(self, text, tag):
        """Object identity of the unit with this text, or None when it does not compile."""
        d = self.work/tag
        d.mkdir(parents=True, exist_ok=True)
        src = d/Path(self.tu).name
        src.write_bytes(text.encode('latin-1'))
        obj = d/'unit.obj'
        rc, _ = self.cc.compile_one(src, obj, self.prof['flags'], self.prof['install'], self.prof['tool'],
                                    extra_include=[self.home], as_name=self.tu.removeprefix('src/'))
        if rc:
            shutil.rmtree(d, ignore_errors=True)
            return None
        sig = self.keep.signature(self.compare.object_module(obj))
        shutil.rmtree(d, ignore_errors=True)
        return hashlib.sha256(json.dumps(sig, sort_keys=True).encode()).hexdigest()

    def gcc_setup(self):
        db = self.root/'build/port/mingw/compile_commands.json'
        if not db.is_file():
            raise SystemExit('--gcc needs the port configured in build/port/mingw (compile_commands.json)')
        want = (self.root/self.tu).resolve()
        for row in json.loads(db.read_text()):
            if Path(row['file']).resolve() == want:
                import shlex
                args = shlex.split(row['command'].replace('\\', '/'))
                keep_args, skip = [], False
                for a in args[1:]:
                    if skip:
                        skip = False
                        continue
                    if a in ('-o', '-MF', '-MT'):
                        skip = True
                        continue
                    if a in ('-c', '-MD', '-Werror') or Path(a).resolve() == want:
                        continue
                    keep_args.append(a)
                self.gcc = (args[0], keep_args, row['directory'])
                return
        raise SystemExit(f'{self.tu} is not a unit of the native port: run without --gcc')

    def gcc_warnings(self, text, tag):
        """Sorted (line, message) of the native compiler with conversion warnings on; None when it does not compile."""
        if self.gcc is None:
            self.gcc_setup()
        exe, args, cwd = self.gcc
        d = self.work/('g'+tag)
        d.mkdir(parents=True, exist_ok=True)
        src = d/Path(self.tu).name
        src.write_bytes(text.encode('latin-1'))
        env = dict(os.environ, PATH=str(Path(exe).parent)+os.pathsep+os.environ.get('PATH', ''))
        r = subprocess.run([exe, *args, f'-I{self.home}', '-fsyntax-only', '-Wconversion', '-Wfloat-conversion',
                            '-Wno-sign-conversion', '-fdiagnostics-plain-output', str(src)],
                           cwd=cwd, env=env, capture_output=True, text=True, errors='replace')
        shutil.rmtree(d, ignore_errors=True)
        if r.returncode:
            return None
        rows = re.findall(r'^[^\n]*?:(\d+):\d+: warning: ([^\n]*)', r.stderr, re.M)
        return sorted((int(n), m) for n, m in rows)


def run(project, text, rules, jobs, gcc, rounds=6, log=print):
    base = project.build(text, 'base')
    if base is None:
        raise SystemExit('the starting text does not compile')
    gbase = project.gcc_warnings(text, 'base') if gcc else None
    if gcc and gbase is None:
        raise SystemExit('the starting text does not compile natively')
    counter = [0]

    def ok(candidate):
        counter[0] += 1
        tag = f't{counter[0]}_{os.getpid()}_{hashlib.md5(candidate.encode("latin-1")).hexdigest()[:8]}'
        if project.build(candidate, tag) != base:
            return False
        if gcc:
            w = project.gcc_warnings(candidate, tag)
            if w is None or [x for x in w if x not in gbase]:
                return False
        return True
    types = typedef_names(text, *(p.read_text('latin-1') for p in (project.root/'src/include').glob('*.h')),
                          *(p.read_text('latin-1') for p in project.home.glob('*.h')))
    types |= {'byte', 'word', 'dword', 'BYTE', 'WORD', 'DWORD', 'BOOL', 'HWND', 'HANDLE', 'LPVOID', 'UINT', 'LONG', 'ULONG',
              'size_t', 'FILE', 'uchar', 'ushort', 'uint', 'ulong'}
    report = {r: dict(tried=0, kept=0, needed=[]) for r in rules}
    kept_notes = []
    for rnd in range(1, rounds+1):
        edits = disjoint(proposals(text, types, rules))
        if rnd > 1:
            edits = [e for e in edits if e[4] not in seen_bad]
        else:
            seen_bad = set()
        if not edits:
            break
        with ThreadPoolExecutor(jobs) as pool:
            single = list(pool.map(lambda e: ok(apply(text, [e])), edits))
        good = [e for e, s in zip(edits, single) if s]
        for e, s in zip(edits, single):
            report[e[3]]['tried'] += 1
            if not s:
                seen_bad.add(e[4])
                report[e[3]]['needed'].append(e[4])

        def largest(batch, have):
            """Largest subset of batch that keeps the object together with `have`."""
            if not batch:
                return []
            if ok(apply(text, have+batch)):
                return batch
            if len(batch) == 1:
                seen_bad.add(batch[0][4])
                report[batch[0][3]]['needed'].append(batch[0][4]+'  (only together with others)')
                return []
            half = len(batch)//2
            left = largest(batch[:half], have)
            return left+largest(batch[half:], have+left)
        good = largest(good, [])
        if not good:
            break
        for e in good:
            report[e[3]]['kept'] += 1
            kept_notes.append(f'{e[3]} {e[4]}')
        text = apply(text, good)
        log(f'round {rnd}: {len(edits)} places, {len(good)} kept')
    return text, report, kept_notes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('tu')
    ap.add_argument('--file', help='start from this full copy instead of the unit in src/')
    ap.add_argument('--rules', default=','.join(RULES))
    ap.add_argument('--out')
    ap.add_argument('--report')
    ap.add_argument('--gcc', action='store_true', help='also require no new native warning (needs build/port/mingw)')
    ap.add_argument('--jobs', type=int, default=12)
    ap.add_argument('--list', action='store_true', help='only list the places, compile nothing')
    a = ap.parse_args()
    rules = [r for r in a.rules.split(',') if r]
    if set(rules)-set(RULES):
        ap.error(f'rules are {RULES}')
    root = Path(__file__).resolve().parents[1]
    start = Path(a.file) if a.file else root/a.tu
    text = start.read_bytes().decode('latin-1')
    work = Path(tempfile.mkdtemp(prefix='t', dir=str((root/'build'/'tidy').resolve()) if (root/'build'/'tidy').is_dir() or not (root/'build'/'tidy').mkdir(parents=True) else None))
    try:
        project = Project(a.tu, work)
        if a.list:
            types = typedef_names(text, *(p.read_text('latin-1') for p in (root/'src/include').glob('*.h')))
            for e in disjoint(proposals(text, types, rules)):
                print(e[3], e[4])
            return 0
        new, report, notes = run(project, text, rules, a.jobs, a.gcc)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    out = Path(a.out) if a.out else root/'build'/'tidy'/Path(a.tu).name
    if out.resolve().is_relative_to((root/'src').resolve()):
        raise SystemExit('never write into src/: integrate by hand after reading the diff')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(new.encode('latin-1'))
    for rule, r in report.items():
        print(f'{rule:9s} tried {r["tried"]:4d} kept {r["kept"]:4d} needed by the compiler {len(r["needed"]):4d}')
    print(f'{out.as_posix()}: {sum(r["kept"] for r in report.values())} edits kept'
          f'{", lines unchanged" if new.count(chr(10)) == text.count(chr(10)) else ", LINE COUNT CHANGED"}')
    if a.report:
        Path(a.report).write_text(json.dumps(dict(tu=a.tu, rules=report, kept=notes), indent=1), encoding='utf-8')
    return 0


if __name__ == '__main__':
    sys.exit(main())
