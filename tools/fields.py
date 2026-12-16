"""Write loose globals as the fields of the original structures they belong to.

  python tools/fields.py TU func_=VA CAND.c OUT.c

A global at an address inside the game state, the player (damp_loc), the view, the keys, the mouse or the timer becomes GAME_STATE.x, damp_loc.x, VIEW.x, keys.x, mouse.x or g_timing.x (D47).
The address comes from the symbol database or, for our own working names, from the original's relocation at the same place when the candidate has the same size there. Prints what it changed and what it could not.
"""
import collections, json, re, struct, sys, tempfile
from pathlib import Path
import bsearch as B
import pe

SIZE = {'int': 4, 'float': 4, 'unsigned': 4, 'long': 4, 'short': 2, 'char': 1, 'byte': 1, 'double': 8, 'Point3D': 12, 'BoundBox': 24, 'enum modetype': 1, 'enum submodetype': 1}
KEEP = {'damp_loc', 'quit_game', 'camera', 'keys', 'pointer_x', 'keyinput', 'g_timing', 'player'}

def layout(text, at=0, union=False):
    """[(offset, name, array)] of a structure body."""
    out, end, i = [], at, 0
    text = re.sub(r'(?s)/\*.*?\*/', '', text)
    while True:
        m = re.compile(r'\s*').match(text, i); i = m.end()
        if i >= len(text):
            return out, end
        here = at if union else end
        m = re.match(r'(struct|union)\s*\{', text[i:])
        if m:
            j, d = i+m.end(), 1
            while d:
                d += {'{': 1, '}': -1}.get(text[j], 0); j += 1
            sub, e = layout(text[i+m.end():j-1], here, m[1] == 'union')
            out += sub; i = text.index(';', j)+1
        else:
            j = text.index(';', i); d = text[i:j].strip(); i = j+1
            d = re.sub(r'^unsigned (?!long|int|char|short)', 'unsigned int ', d)
            m = re.match(r'(enum \w+|(?:const |unsigned |signed |struct )*\w+)\s*(.*)', d, re.S)
            ty, e = m[1].replace('struct ', '').replace('signed ', '') if 'un' not in m[1] else m[1].split()[-1], here
            for x in re.split(r',(?![^\[]*\])', m[2]):
                q = re.match(r'\s*(\**)\s*(\w+)\s*((?:\[[^\]]*\])*)', x)
                n = 1
                for k in re.findall(r'\[([^\]]*)\]', q[3]):
                    n *= eval(k, {'KEY_COUNT': 57})
                size = 4 if q[1] else SIZE.get(ty, 4)
                out.append((e, q[2], q[3])); e += size*n
        end = max(end, e) if union else e
    return out, end

def table():
    inc = Path('src/include')
    def body(h, name):
        t = (inc/h).read_text('latin1').replace('\r\n', '\n'); k = re.search(r'\}\s*'+name+r'\s*;', t).start(); d, i = 1, k
        while d:
            i -= 1; d += {'}': 1, '{': -1}.get(t[i], 0)
        return t[i+1:k]
    S = json.loads(Path('config/symbols.json').read_text('utf-8')); S = S.get('symbols', S)
    va = lambda n: int(S[n]['va'], 16)
    rows = [('GAME_STATE', va('quit_game'), body('state.h', 'StateStruct'), 'state.h'), ('damp_loc', va('damp_loc'), body('traverse.h', 'Damp'), 'world.h'),
            ('VIEW', va('camera'), body('camera.h', 'CameraView'), 'camera.h'), ('mouse', va('pointer_x'), body('mouse.h', 'MouseStruct'), 'mouse.h')]
    T = {}
    for s, base, text, h in rows:
        for o, n, arr in layout(text)[0]:
            if n not in ('motion', 'view', 'cursor', 'camera', 'movement', 'angles', 'state', 'palettes', 'collision', 'inventory', 'delta'):
                T.setdefault(base+o, (f'{s}.{n}', arr, h))
    t = body('keys.h', 'KeyInfo'); t = t[t.index('struct'):]
    for o, n, arr in layout(t)[0]:
        T.setdefault(va('keys')+o, (f'keys.{n}', arr, 'keys.h'))
    T[va('damp_loc')+0x18] = ('(*(Point3D2D *)damp_loc.unknown_18)', '', 'world.h')         # the projected position, 24 bytes
    for o, n in ((0, 'scale'), (4, 'g_frame_ticks'), (8, 'rate'), (12, 'g_frame_dt_ticks'), (16, 'g_frame_dt')):
        T.setdefault(va('g_timing')+o, (f'g_timing.{n}', '', 'mdktime.h'))
    return T

def addresses(tu, f, name, va):
    """{external name: address} of a candidate, as far as the database or the original's own operands tell."""
    u, out = B.UNIT, collections.defaultdict(collections.Counter)
    A = pe.load()
    with tempfile.TemporaryDirectory(prefix='b', dir=B.INFRA/'cc') as td:
        class L: pass
        L.tu, L.path, L.input = u.tu, u.path, u.path.parent
        obj, _ = B.CC.compile(L, Path(td), Path(f).read_text('latin1').replace('\r\n', '\n').encode('latin1'))
        mod, _ = B.omf.parse_module(obj.read_bytes())
    ix, o = next((ix, o) for n, ix, o, l in mod.publics if n == u.target)
    for x in mod.fixups:
        if x.seg == ix and o <= x.off < o+u.size and x.target[0] & 3 == 2:
            raw = struct.unpack('<I', A.read_va(va+x.off-o, 4))[0]
            add = (x.disp or 0)+int.from_bytes(mod.segments[ix].data[x.off:x.off+4], 'little')
            out[mod.externs[x.target[1]]][raw-add & 0xffffffff] += 1
    return {n: u.names.get(n) or c.most_common(1)[0][0] for n, c in out.items()}

def convert(tu, f, name, va, out):
    B.start((tu, f, name, va)); u, T = B.UNIT, table()
    N = addresses(tu, f, name, va); body = u.src[u.h+len(u.head):u.b]; src = u.src
    done, left, inc = [], [], set()
    for n, a in sorted(N.items()):
        c = n[1:] if n[:1] == '_' else n
        if c in KEEP or a not in T:
            continue
        new, arr, h = T[a]
        if c.startswith('zm_'):                                        # left over from a search: a one-member structure
            body = re.sub(r'\n[^\n]*\}\s*'+c+r'\s*;', '', body); body = re.sub(r'\b'+c+r'\.v\b', new, body)
            done.append((c, new)); inc.add(h); continue
        pat = r'(?<![\w.])(?<!->)'+c+r'\b'
        if re.search(r'#define\s+\w+[^\n]*\b'+c+r'\b', src) or (re.search(pat+r'\s*\[', body) and not arr) or (arr and re.search(pat+r'(?!\s*\[)', body) and '[' in arr and '*' in arr):
            left.append((c, new)); continue
        if arr.count('[') == 2 and not re.search(pat+r'\s*\[[^\]]*\]\s*\[', body):
            new += '[0]'                                              # used as a flat array
        body = re.sub(pat, new, body); done.append((c, new)); inc.add(h)
    full = u.src[:u.h+len(u.head)]+body+u.src[u.b:]
    before, seen, todo = full[:u.h], set(), re.findall(r'(?m)^\s*#\s*include\s+"([^"]+)"', full[:u.h])
    while todo:                                                        # every header that is already visible at the function
        h = todo.pop(); q = next((q for q in (Path('src/include')/h, Path(tu).parent/h) if q.exists()), None)
        if h not in seen and q:
            seen.add(h); t = q.read_text('latin1'); before += t; todo += re.findall(r'(?m)^\s*#\s*include\s+"([^"]+)"', t)
    word = {'state.h': 'GAME_STATE', 'world.h': 'damp_loc', 'camera.h': 'VIEW', 'mouse.h': 'MouseStruct', 'keys.h': 'KeyInfo', 'mdktime.h': 'g_timing'}
    need = [h for h in sorted(inc) if h not in seen and not re.search(r'\b'+word[h]+r'\b', before)]
    # includes go in front of the function, on the line of the last include, so that line numbers stay
    if need:
        k = [m.end() for m in re.finditer(r'(?m)^#\s*include[^\n]*', full[:u.h])][-1]
        full = full[:k]+'\n'+'\n'.join(f'#include "{h}"' for h in need)+'\n#line %d' % (full[:k].count('\n')+2)+full[k:]
    Path(out).write_bytes(full.encode('latin1'))
    return done, left

if __name__ == '__main__':
    tu, t, f, out = sys.argv[1:5]; name, va = t.rsplit('=', 1)
    done, left = convert(tu, f, name, int(va, 16), out)
    print('changed', ', '.join(f'{a} -> {b}' for a, b in done)); print('left', left)
