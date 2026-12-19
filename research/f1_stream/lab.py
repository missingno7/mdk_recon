"""Compile STREAM_init variants in today's src/main/stream.c and report the two tie families of the inner loop.

  python research/f1_stream/lab.py BODY.c [BODY.c ...]      (a body `{...}` or a full TU copy)

Second observation: the same body in MDK95's form (to95) against MDK95.EXE's code. sig3() gives per build: head/tail
differing lines, the three interpolation channels, the LUT pattern. Wanted: h0 t0 111 CACACA | h0 t0 111 CAAAAA.
The listings in data/ come from tools/show.py 00433b50 and builds.py (MDK95). Relocated operands are masked: only
tools/try.py proves a match.

Prints per file: size, LUT pattern (which register scales the index in the six calls: original CACACA),
interpolation (the 27 instructions 004341d5..00434227 equal to the original or not), and with --score the
count of differing instruction lines over the function against the original listing (relocations masked).
"""
import os, sys, re, difflib, hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
os.environ.setdefault('MDK_SCRATCH', 'build/f1_stream')
import cc, omf
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
MD = Cs(CS_ARCH_X86, CS_MODE_32)
OUT = ROOT/'build/f1_stream/lab'
OUT.mkdir(parents=True, exist_ok=True)
SRC = (ROOT/'src/main/stream.c').read_text()

def splice(body, src=SRC):
    if 'void STREAM_init(void)' in body:
        return body
    L = src.split('\n')
    s = next(i for i, l in enumerate(L) if 'void STREAM_init(void)' in l)
    e = next(i for i in range(s, len(L)) if L[i] == '}')
    body = body.strip('\n')
    assert body.startswith('{') and body.endswith('}'), body[:40]
    return '\n'.join(L[:s+1] + body.split('\n') + L[e+1:])

def norm(m, o, relocated):
    if m == 'call' or m.startswith('j'):
        o = 'T'
    elif relocated:
        o = re.sub(r'0x[0-9a-f]+|\b\d+\b', 'R', o)
        if 'R' not in o:
            o = o.replace(']', ' + R]')
    return f'{m} {o}'

import threading
def compile_text(text, tag=None):
    tag = (tag or hashlib.sha1(text.encode()).hexdigest()[:12])+f'_{os.getpid()}_{threading.get_ident()}'
    c = OUT/f'{tag}.c'
    c.write_text(text)
    o = OUT/f'{tag}.obj'
    rc, msg = cc.compile_one(c, o, as_name='main/stream.c')
    if rc:
        return None, msg[-400:]
    mod, _ = omf.parse_module(o.read_bytes())
    c.unlink(); o.unlink()
    i, off = next((i, o_) for n, i, o_, l in mod.publics if n == 'STREAM_init_')
    end = min([p for n, j, p, l in mod.publics if j == i and p > off], default=mod.segments[i].size)
    data = bytes(mod.segments[i].data[off:end])
    fix = sorted(f.off-off for f in mod.fixups if f.seg == i and off <= f.off < end)
    ins = []
    for x in MD.disasm(data, 0):
        rel = any(x.address <= f < x.address+x.size for f in fix)
        ins.append(norm(x.mnemonic, x.op_str, rel))
    while ins and ins[-1].split()[0] in ('nop', 'lea', 'mov') and ins[-2].startswith(('ret', 'jmp')):
        ins.pop()
    return ins, len(data)

def original():
    ins = []
    for line in (ROOT/'research/f1_stream/data/mdkd3d_00433b50.lst').read_text().split('\n'):
        m = re.match(r'^([0-9a-f]{8}) ([0-9a-f]+)\s+(\S+)\s*(.*?)\s*(HIGHLOW@\w+|REL32@\w+)?\s*$', line)
        if not m:
            continue
        op = m.group(4).strip()
        rel = bool(m.group(5))
        mn = m.group(3)
        ins.append(norm(mn, op, rel))
    return ins
ORIG = original()

def pat(ins):
    return ''.join({'ecx': 'C', 'eax': 'A'}.get(i.split()[1].rstrip(','), '?') for i in ins if re.match(r'shl e.x, 8$', i))

def interp(ins):
    """instructions from the first imul of the inner loop to the third idiv"""
    idx = [k for k, i in enumerate(ins) if i.startswith('idiv')]
    if len(idx) < 3:
        return None
    a = idx[-3]
    while not ins[a].startswith('xor eax, eax') or not ins[a+1].startswith('mov al'):
        a -= 1
        if a < 0:
            return None
    return ins[a:idx[-1]+1]
OI = interp(ORIG)

def score(ins):
    sm = difflib.SequenceMatcher(None, ORIG, ins, autojunk=False)
    return sum(max(i2-i1, j2-j1) for t, i1, i2, j1, j2 in sm.get_opcodes() if t != 'equal')

def report(text):
    ins, size = compile_text(splice(text))
    if ins is None:
        return 'COMPILE ERROR '+size
    it = interp(ins)
    return f'size {size} lut {pat(ins)} interp {"ok" if it == OI else "DIFF"} lines {score(ins)}'

def many(texts, jobs=4):
    with ThreadPoolExecutor(jobs) as ex:
        return list(ex.map(report, texts))

def _main():
    files = [a for a in sys.argv[1:] if not a.startswith('--')]
    for f, r in zip(files, many3([Path(f).read_text() for f in files])):
        print(f, r)


# ---- second observation: the same function in MDK95.EXE (software build) ----
def to95(body):
    """MDK95's source of the function, as far as its code shows: no setup_material_textures(0), no palette/texture
    set-up between the animation loads and game_state = 5, no RGBA table stores in the ramp loop."""
    L = body.split('\n')
    drop = ('setup_material_textures(0);', 'set_palette(stream.lut, 3);', 'setup_material_textures(3);',
            'STREAM_CreateBackground();', 'stream_light.xsize = 64;', 'stream_light.ysize = 64;',
            'stream_light.opts = 1;', 'stream_light.bitmap = stream.lightbmp;', 'stream_light.texture = NULL;',
            'create_texture(&stream_light);')
    out = [l for l in L if l.strip() not in drop]
    assert len(L)-len(out) == len(drop), len(L)-len(out)
    n = len(out)
    out = [l for l in out if not l.strip().startswith(('STORE_STREAM_CHANNEL(', 'glass_rgba_or_stream_alpha.'))]
    assert n-len(out) == 9, n-len(out)
    return '\n'.join(out)

_O95 = None
def orig95():
    global _O95
    if _O95 is None:
        _O95 = [l.split(' ', 1)[1] for l in (ROOT/'research/f1_stream/data/mdk95_0042b270.lst').read_text().split('\n') if l]
    return _O95

def report2(text):
    """D3D result and MDK95 result of one body"""
    a = report(text)
    full = splice(text)
    L = full.split('\n')
    s = next(i for i, l in enumerate(L) if 'void STREAM_init(void)' in l)
    e = next(i for i in range(s, len(L)) if L[i] == '}')
    t95 = '\n'.join(L[:s+1])+'\n'+to95('\n'.join(L[s+1:e+1]))+'\n'+'\n'.join(L[e+1:])
    ins, size = compile_text(t95)
    if ins is None:
        return a+' | 95 COMPILE ERROR'
    sm = difflib.SequenceMatcher(None, orig95(), ins, autojunk=False)
    n = sum(max(i2-i1, j2-j1) for t, i1, i2, j1, j2 in sm.get_opcodes() if t != 'equal')
    return a+f' | 95: size {size} lut {pat(ins)} lines {n}'

def many2(texts, jobs=4):
    with ThreadPoolExecutor(jobs) as ex:
        return list(ex.map(report2, texts))


def channels(ins):
    """the three interpolation sequences (up to each idiv) of the inner loop"""
    it = interp(ins)
    if not it:
        return None
    out, cur = [], []
    for i in it:
        cur.append(i)
        if i.startswith('idiv'):
            out.append(tuple(x for x in cur if 'ebp - 0x1' not in x and 'ebp - 0x2' not in x and not x.startswith('idiv')))
            cur = []
    return out

def loopsig(ins, ref):
    ch, rc = channels(ins), channels(ref)
    if not ch or len(ch) != 3:
        return '???'
    return ''.join('1' if a == b else '0' for a, b in zip(ch, rc))+' '+pat(ins)

def body95(text):
    full = splice(text)
    L = full.split('\n')
    s = next(i for i, l in enumerate(L) if 'void STREAM_init(void)' in l)
    e = next(i for i in range(s, len(L)) if L[i] == '}')
    return '\n'.join(L[:s+1])+'\n'+to95('\n'.join(L[s+1:e+1]))+'\n'+'\n'.join(L[e+1:])

def sig2(text):
    """loop signature in both builds: 'ch0ch1ch2 LUT' (111 CACACA wanted) | (111 CAAAAA wanted), and line counts"""
    ins, size = compile_text(splice(text))
    if ins is None:
        return 'ERR '+size
    a = f'{loopsig(ins, ORIG)} n{score(ins)}'
    ins5, size5 = compile_text(body95(text))
    if ins5 is None:
        return a+' | ERR'
    sm = difflib.SequenceMatcher(None, orig95(), ins5, autojunk=False)
    n = sum(max(i2-i1, j2-j1) for t, i1, i2, j1, j2 in sm.get_opcodes() if t != 'equal')
    return a+f' | {loopsig(ins5, orig95())} n{n}'

def many_sig2(texts, jobs=4):
    with ThreadPoolExecutor(jobs) as ex:
        return list(ex.map(sig2, texts))


def split3(ins):
    """head (to the first interpolation instruction), loop, tail (after the sixth LUT call)"""
    it = interp(ins)
    k6 = [k for k, i in enumerate(ins) if re.match(r'shl e.x, 8$', i)]
    if not it or len(k6) < 6:
        return ins, [], []
    a = next(k for k in range(len(ins)) if ins[k:k+len(it)] == it)
    b = next(k for k in range(k6[-1], len(ins)) if ins[k].startswith('call'))+1
    return ins[:a], ins[a:b], ins[b:]

def nd(a, b):
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return sum(max(i2-i1, j2-j1) for t, i1, i2, j1, j2 in sm.get_opcodes() if t != 'equal')

def sig3(text):
    """per build: head/tail differing lines, interpolation channels, LUT pattern.  Wanted: h0 t0 111 CACACA | h0 t0 111 CAAAAA"""
    out = []
    for src, ref in ((splice(text), ORIG), (body95(text), orig95())):
        ins, size = compile_text(src)
        if ins is None:
            out.append('ERR')
            continue
        h, l, t = split3(ins)
        rh, rl, rt = split3(ref)
        out.append(f'h{nd(rh, h)} t{nd(rt, t)} {loopsig(ins, ref)}')
    return ' | '.join(out)

def many3(texts, jobs=4):
    with ThreadPoolExecutor(jobs) as ex:
        return list(ex.map(sig3, texts))


def sigd(text):
    """D3D only: head/tail differing lines, channels, LUT"""
    ins, size = compile_text(splice(text))
    if ins is None:
        return 'ERR'
    h, l, t = split3(ins)
    rh, rl, rt = split3(ORIG)
    return f'h{nd(rh, h)} t{nd(rt, t)} {loopsig(ins, ORIG)}'

def manyd(texts, jobs=4):
    with ThreadPoolExecutor(jobs) as ex:
        return list(ex.map(sigd, texts))


if __name__ == '__main__':
    _main()
