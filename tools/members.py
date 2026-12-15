"""Does reading a global as a structure member instead of a separate variable (or the reverse view) help a function?

  python tools/members.py TU func_=VA CAND.c [--rounds 4] [--out FILE]

Watcom orders and reuses loads differently for `g_timing.seconds` and for a separate variable at the same address. The spelling
search only edits bodies, so it never finds this. For every global scalar or pointer the body names, the probe tries a view as member
of its own structure, as part of damp_loc when the address lies inside that object, and neighbours together in one structure. For
every member of a global object it tries the reverse, a separate variable ('sep'). It keeps
the best change and repeats. The output is a lead: write the winner with the real parent structure and its real field.
"""
import argparse
import re
from pathlib import Path

import bsearch as B

DAMP, DAMP_END = 0x5739c0, 0x574000
DECL = re.compile(r'(?m)^[ \t]*extern\s+((?:(?:const|unsigned|signed|struct|volatile)\s+)*[A-Za-z_]\w*)\s+([^;(){}]+);')


def declarations(u):
    """{name: (type, stars)} of the plain externs visible to the file. Arrays and functions are left out."""
    texts, seen, todo = [], set(), [u.src]
    root = Path('src/include')
    while todo:
        t = todo.pop()
        texts.append(t)
        for h in re.findall(r'#\s*include\s+"([^"]+)"', t):
            for p in (root/h, Path(u.tu).parent/h):
                if h not in seen and p.exists():
                    seen.add(h)
                    todo.append(p.read_text('latin1').replace('\r\n', '\n'))
    out = {}
    for t in texts:
        for m in DECL.finditer(re.sub(r'(?s)/\*.*?\*/', ' ', t)):
            for d in m[2].split(','):
                n = re.fullmatch(r'\s*(\**)\s*(\w+)\s*', d)
                if n:
                    out[n[2]] = (m[1], n[1])
    return out


def closure(u):
    texts, seen, todo, root = [], set(), [u.src], Path('src/include')
    while todo:
        t = todo.pop()
        texts.append(re.sub(r'(?s)/\*.*?\*/', ' ', t))
        for h in re.findall(r'#\s*include\s+"([^"]+)"', t):
            for p in (root/h, Path(u.tu).parent/h):
                if h not in seen and p.exists():
                    seen.add(h)
                    todo.append(p.read_text('latin1').replace('\r\n', '\n'))
    return '\n'.join(texts)


def fields(u, body):
    """{'object.field': (type, stars, dimensions)} for the members of global objects that body names."""
    text, out = closure(u), {}
    for g, f in sorted(set(re.findall(r'(?<![\w.>])([A-Za-z_]\w*)\.([A-Za-z_]\w*)', body))):
        if '_'+g not in u.names:
            continue
        m = re.search(r'extern\s+(?:struct\s+)?(\w+)\s+(?:[^;]*,\s*)?'+g+r'\s*[;,]', text)
        if not m:
            continue
        ends = [x.start() for x in re.finditer(r'\}\s*'+m[1]+r'\s*;', text)]
        if not ends:
            continue
        depth, i = 1, ends[-1]-1
        while depth and i > 0:
            depth += (text[i] == '}')-(text[i] == '{')
            i -= 1
        for d in re.finditer(r'([A-Za-z_][\w ]*?)\s+([^;{}()]*);', text[i:ends[-1]]):
            for x in d[2].split(','):
                n = re.fullmatch(r'\s*(\**)\s*'+f+r'\s*((?:\[[^\]]*\])*)\s*', x)
                if n:
                    out[g+'.'+f] = (d[1], n[1], n[2])
    return out


def apply(u, body, views):
    """views: {name: ('own'|'damp'|group number)}"""
    head, groups = '', {}
    for n, v in sorted(views.items()):
        if v == 'sep':
            ty, st, dim = u.fields[n]
            z = 'zs_'+n.replace('.', '_')
            head += f'\n    extern {ty} {st}{z}{dim};'
            body = re.sub(r'(?<![\w.>])'+re.escape(n)+r'\b', z, body)
            continue
        ty, st = u.decl[n]
        if v == 'damp':
            new = f'(*({ty} {st}*)((char *)&damp_loc + {u.names["_"+n]-DAMP}))'
        elif v == 'own':
            head += f'\n    extern struct {{ {ty} {st}v; }} zm_{n};'
            new = f'zm_{n}.v'
        else:
            groups.setdefault(v, []).append(n)
            new = f'zg_{v}.{n}'
        body = re.sub(r'(?<![\w.])(?<!->)'+n+r'\b', lambda m: new, body)
    for g, names in groups.items():
        at, fields = None, ''
        for k, n in enumerate(sorted(names, key=lambda n: u.names['_'+n])):
            va = u.names['_'+n]
            if at is not None and va > at:
                fields += f' char pad{k}[{va-at}];'
            fields += f' {u.decl[n][0]} {u.decl[n][1]}{n};'
            at = va+(1 if re.search(r'\b(byte|char)$', u.decl[n][0]) and not u.decl[n][1] else 2 if re.search(r'\bshort$', u.decl[n][0])
                     and not u.decl[n][1] else 4)
        head += f'\n    extern struct {{{fields} }} zg_{g};'
    i = body.index('{')+1
    return body[:i]+head+body[i:]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('tu')
    ap.add_argument('target')
    ap.add_argument('file')
    ap.add_argument('--rounds', type=int, default=4)
    ap.add_argument('--out')
    a = ap.parse_args()
    name, va = a.target.rsplit('=', 1)
    B.start((a.tu, a.file, name, int(va, 16)))
    u = B.UNIT
    u.known = set(re.findall(r'\w+', u.src))          # the views add no locals
    root = u.src[u.h+len(u.head):u.b]
    u.unset = B.unset(root, u.known)
    u.decl = declarations(u)
    plain = re.sub(r'(?s)/\*.*?\*/|"(?:\\.|[^"\\])*"', ' ', root)
    used = sorted(n for n in u.decl if '_'+n in u.names and re.search(r'(?<![\w.])(?<!->)'+n+r'\b', plain)
                  and not re.search(r'(?<![\w.>])'+n+r'\s*(\.|\()', plain))
    used.sort(key=lambda n: u.names['_'+n])
    groups, last = [], None
    for n in used:
        v = u.names['_'+n]
        if last is None or v-last > 64:
            groups.append([])
        groups[-1].append(n)
        last = v
    moves = []
    for n in used:
        moves.append({n: 'own'})
        if DAMP < u.names['_'+n] < DAMP_END and re.search(r'\bdamp_loc\b', u.src):
            moves.append({n: 'damp'})
    for k, g in enumerate(groups):
        if len(g) > 1:
            moves.append({n: k for n in g})
            moves += [{g[i]: k, g[i+1]: k} for i in range(len(g)-1) if len(g) > 2]
    inside = [n for n in used if DAMP < u.names['_'+n] < DAMP_END]
    if len(inside) > 1 and re.search(r'\bdamp_loc\b', u.src):
        moves.append({n: 'damp' for n in inside})
    moves.append({n: 'own' for n in used})
    u.fields = fields(u, plain)
    moves += [{n: 'sep'} for n in u.fields]
    for g in {n.split('.')[0] for n in u.fields}:
        moves.append({n: 'sep' for n in u.fields if n.startswith(g+'.')})
    moves.append({n: 'sep' for n in u.fields})
    moves = [m for m in moves if m]

    def scores(views):
        bodies, out = [apply(u, root, v) for v in views], {}
        for i in range(0, len(bodies), B.BATCH):
            for j, r in B.compile_batch(bodies[i:i+B.BATCH]).items():
                out[i+j] = r[2]
        return out
    best, state = scores([{}]).get(0, 10**9), {}
    first = best
    for _ in range(a.rounds):
        tries = [dict(state, **m) for m in moves if any(state.get(n) != v for n, v in m.items())]
        res = scores(tries)
        if not res or min(res.values()) >= best:
            break
        k = min(res, key=res.get)
        best, state = res[k], tries[k]
        if not best:
            break
    print(f'{name} {first} -> {best} ({len(used)} globals, {len(u.fields)} fields) {state}', flush=True)
    if a.out and state:
        Path(a.out).write_bytes(u.full(apply(u, root, state)).encode('latin1'))


if __name__ == '__main__':
    main()
