"""Slot table of one body of DAMP_ControlSnowBoard: allocator walk (compiler trace) joined with the original's homes.

  python research/f1_damp/homes.py BODY_OR_TU [--context TU.c] [--all] [--quiet]

BODY is a `{ ... }` body (spliced into src/main/tr_damp.c or --context) or a full TU (when it has #include lines).
Compiles with research/stackslots/trace.py (Watcom 11.0, observed and control object), aligns the function's code with
the original and prints, in the allocator's walk order, each home with the original home the same instructions use.
Writes only under build/f1_damp/w.
"""
import argparse, difflib, json, re, subprocess, sys, hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
sys.path.insert(0, str(ROOT/'research/stackslots'))
import capstone, omf, pe
import predict as P
VA, SIZE, PUB, NAME = 0x46ac4c, 4684, 'DAMP_ControlSnowBoard_', 'DAMP_ControlSnowBoard'
MD = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
ROLE = {}
for line in '''-18 t|-1c d|-20 fine_d|-24 lastd|-28 tvpnz|-2c onfloor|-30 hitflags|-34 ucontrol|-38 oldy|-3c oldx|-40 target_vup|-44 dotty|-48 speed|-4c diff|-50 sfx3|-54 sfx|-58 S58(conv,fwdY,fine_lastd,recY)|-5c rate|-60 negrate|-64 newvpn|-68 step|-6c sine|-70 sfx2|-74 S74(recX,fwdX)|-78 sinta|-7c costa|-80 wall|-98 q_wrap|-a0 q_neutral|-a8 q_tvnorm|-b0 q_uphill|-b8 q_coast|-c0 q_pitch|-c8 q_auto|-d0 q_downhill|-d8 q_side|-e0 q_vpnorm|-e8 q_clamp1|-f0 q_clamp2|-fc frnt|-108 inter|-114 rear|-120 pos2|-12c offs|-138 dvel|-144 pos|-154 pl'''.split('|'):
    k, v = line.split(' ', 1)
    ROLE[-int(k[1:], 16)] = v
BASES = sorted(ROLE)

def base_of(d):
    """Original home that contains displacement d."""
    c = [b for b in BASES if b <= d]
    return c[-1] if c else None

def norm(i):
    s = f'{i.mnemonic} {i.op_str}'
    m = re.search(r'\[ebp ([-+]) (0x[0-9a-f]+|\d+)\]', s)
    d = None
    if m:
        d = int(m[2], 0)*(-1 if m[1] == '-' else 1)
        s = s.replace(m[0], '[ebp H]')
    s = re.sub(r'0x[0-9a-f]{5,}', 'ADDR', s)
    if i.mnemonic.startswith('j') or i.mnemonic == 'call':
        s = i.mnemonic
    if i.mnemonic == 'sub' and 'esp' in i.op_str:
        s = 'sub esp'
    return s, d

def dis(code):
    return [(i.address-VA,)+norm(i) for i in MD.disasm(code, VA)]

_RN = None
def ported(body):
    """Bodies written before the player-record rename (2026-12-19) use the old access paths; rewrite them once."""
    global _RN
    if not any(x in body for x in ('damp_loc.mount', 'DAMP_AIR', 'BOARD_HEADING', 'FLOOR_FACE', 'DAMP_AXES')):
        return body
    if _RN is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location('rename_damp', ROOT/'research/final1/damp/rename.py')
        _RN = importlib.util.module_from_spec(spec); spec.loader.exec_module(_RN)
    return _RN.rewrite(body, False)[0]

def splice(src, body):
    body = ported(body)
    m = re.search(r'^void\s+'+NAME+r'\s*\(void\)\s*\n?\{', src, re.M)
    a = m.end()-1
    depth, k = 0, a
    while True:
        c = src[k]
        if c == '{': depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0: break
        k += 1
    return src[:a]+body.strip()+src[k+1:]

def function_code(objpath):
    mod, _ = omf.parse_module(Path(objpath).read_bytes())
    i, o = next((i, o) for n, i, o, l in mod.publics if n == PUB)
    end = min([p for n, j, p, l in mod.publics if j == i and p > o], default=mod.segments[i].size)
    data = bytearray(mod.segments[i].data)
    for f in mod.fixups:
        if f.seg == i and o <= f.off < end:
            data[f.off:f.off+4] = b'\0\0\0\0'
    return bytes(data[o:end])

def original():
    img = pe.load()
    raw = bytearray(img.read_va(VA, SIZE))
    sites = img.reloc_sites()
    for k in range(SIZE):
        if VA+k in sites: raw[k:k+4] = b'\0\0\0\0'
    for i in MD.disasm(bytes(raw), VA):
        if raw[i.address-VA] in (0xe8, 0xe9) and i.size == 5:
            t = int(i.op_str, 16)
            if not VA <= t < VA+SIZE: raw[i.address-VA+1:i.address-VA+5] = b'\0\0\0\0'
    return bytes(raw)

def run(path, context=None, tag=None):
    text = Path(path).read_bytes().decode('latin1').replace('\r\n', '\n')
    if '#include' not in text:
        src = Path(context or ROOT/'src/main/tr_damp.c').read_bytes().decode('latin1').replace('\r\n', '\n')
        text = splice(src, text)
    tag = tag or hashlib.sha1(text.encode('latin1')).hexdigest()[:8]
    work = ROOT/'build/f1_damp/w'/tag
    if not (work/'trace.json').exists():
        work.parent.mkdir(parents=True, exist_ok=True)
        tu = work.parent/(tag+'.c')
        tu.write_bytes(text.encode('latin1'))
        r = subprocess.run([sys.executable, '-B', str(ROOT/'research/f1_damp/local.py'), str(ROOT/'research/stackslots/trace.py'), str(tu), '--as-name', 'main/tr_damp.c',
                            '--out', str(work)], cwd=ROOT, capture_output=True, text=True)
        if not (work/'trace.json').exists():
            raise SystemExit('compile/trace failed:\n'+r.stdout[-3000:]+r.stderr[-3000:])
    t = json.loads((work/'trace.json').read_text())
    idx = next(i for i, p in enumerate(t['publics']) if p[1] == PUB)
    r = t['passes'][idx]
    got = function_code(work/'plain.obj')
    return r, got, work

def quick(text, tag):
    """Plain compile of a full TU text; returns the function's code (relocation fields zeroed) or None."""
    import cc
    work = ROOT/'build/f1_damp/w'
    work.mkdir(parents=True, exist_ok=True)
    tu, obj = work/(tag+'.c'), work/(tag+'.obj')
    tu.write_bytes(text.encode('latin1'))
    rc, log = cc.compile_one(tu, obj, cc.profile('base')['flags'], 'wc110', 'wcc386', as_name='main/tr_damp.c')
    if rc or not obj.exists():
        return None, log
    got = function_code(obj)
    obj.unlink(); tu.unlink()
    return got, ''

_WANT = None
def metrics(got):
    """size, instruction regions off, EBP operands off, differing bytes, right 4-byte homes of the leading run."""
    global _WANT
    if _WANT is None: _WANT = original()
    want = _WANT
    a, b = dis(want), dis(got)
    forms = wrong = 0
    bad = set()
    for op, l, h, u, v in difflib.SequenceMatcher(None, [x[1] for x in a], [x[1] for x in b], autojunk=False).get_opcodes():
        if op != 'equal':
            forms += max(h-l, v-u)
            continue
        for p, q in zip(a[l:h], b[u:v]):
            if p[2] is not None and p[2] != q[2]:
                wrong += 1
                bad.add(base_of(p[2]))
    nbytes = sum(x != y for x, y in zip(want, got))+abs(len(got)-len(want))
    seq, lcs = order(a, b)
    return dict(size=len(got), regions=forms, ebp=wrong, bytes=nbytes, badhomes=len(bad), lcs=lcs, seq=seq)

ORIG_SEQ = [ROLE[b] for b in sorted(ROLE, reverse=True)]

def order(a, b):
    """Roles of the candidate's homes in allocation order (nearest EBP first) and the LCS with the original's order."""
    votes = {}
    for op, l, h, u, v in difflib.SequenceMatcher(None, [x[1] for x in a], [x[1] for x in b], autojunk=False).get_opcodes():
        if op != 'equal': continue
        for p, q in zip(a[l:h], b[u:v]):
            if p[2] is None or p[2] > -0x18: continue
            ob = base_of(p[2])
            votes.setdefault(q[2]-(p[2]-ob), {}).setdefault(ob, 0)
            votes[q[2]-(p[2]-ob)][ob] += 1
    seq = [ROLE[max(votes[c], key=votes[c].get)] for c in sorted(votes, reverse=True)]
    # LCS
    n, m = len(seq), len(ORIG_SEQ)
    t = [[0]*(m+1) for _ in range(n+1)]
    for i in range(n):
        for j in range(m):
            t[i+1][j+1] = t[i][j]+1 if seq[i] == ORIG_SEQ[j] else max(t[i][j+1], t[i+1][j])
    return seq, t[n][m]

def full_text(body, context=None):
    src = Path(context or ROOT/'src/main/tr_damp.c').read_bytes().decode('latin1').replace('\r\n', '\n')
    return splice(src, body)

def table(r, got, want):
    a, b = dis(want), dis(got)
    # candidate home base -> {original home base: count}
    order, frame, alloc = P.predict(r)
    after = {P.key(n): n['loc'] for n in r['after'] if n['loc'] < 0 and not n['flags'] & 2}
    cbases = sorted(set(after.values()))
    def cbase(d):
        c = [x-20 for x in cbases if x-20 <= d]      # loc is below the five saved registers
        return c[-1] if c else None
    pair, forms = {}, 0
    sm = difflib.SequenceMatcher(None, [x[1] for x in a], [x[1] for x in b], autojunk=False)
    wrong = 0
    for op, l, h, u, v in sm.get_opcodes():
        if op != 'equal':
            forms += max(h-l, v-u)
            continue
        for p, q in zip(a[l:h], b[u:v]):
            if p[2] is None: continue
            ob, cb = base_of(p[2]), cbase(q[2])
            pair.setdefault(cb, {}).setdefault(ob, []).append(p[0])
            if p[2] != q[2]: wrong += 1
    return order, alloc, after, pair, forms, wrong, cbases

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('body')
    ap.add_argument('--context')
    ap.add_argument('--all', action='store_true', help='also names without a home')
    ap.add_argument('--quiet', action='store_true')
    a = ap.parse_args()
    r, got, work = run(a.body, a.context)
    want = original()
    order, alloc, after, pair, forms, wrong, cbases = table(r, got, want)
    sav = {}
    for k, (lst, srt) in enumerate(zip(r['rough'], r['rough_sorted'])):
        pre = {(n['id'], n['offset']): i for i, n in enumerate(lst)}
        for i, n in enumerate(srt):
            sav.setdefault((n['id'], n['offset']), []).append(f"{pre.get((n['id'], n['offset']), '?')}>{i}:{n['savings'] if n['savings'] is not None else 'nc'}")
    pre = {P.key(n): i for i, n in enumerate(r['before'])}
    nbytes = sum(x != y for x, y in zip(want, got))+abs(len(got)-len(want))
    print(f'{work.name}: size {len(got)}/{SIZE} frame {r["frame"]:#x} names {len(r["before"])} bytes differing {nbytes} '
          f'instruction regions off {forms} ebp operands off {wrong}')
    if a.quiet: return
    seen = set()
    for post, n in enumerate(order):
        k = P.key(n)
        if k not in after:
            continue
        loc = after[k]-20
        first = loc not in seen
        seen.add(loc)
        o = pair.get(loc, {})
        os_ = ' '.join(f"{'-%x' % -ob if ob is not None else '?'}:{ROLE.get(ob, '?')}[{min(v):x}..{max(v):x} n{len(v)}]" for ob, v in sorted(o.items(), key=lambda kv: -len(kv[1])))
        iv = r['intervals'].get(str(n['id']))
        ok = '' if not o else ('ok ' if set(o) == {loc} else 'XX ')
        print(f"{post:4d} pre{pre[k]:4d} {k:>10} u{n['usage']:02x} b{n['block']:5d} {'-%x' % -loc:>5}{'*' if first else ' '} {ok}"
              f"{'/'.join(sav.get((n['id'], n['offset']), [])):34} {iv if iv else ''} {os_}")

if __name__ == '__main__':
    main()
