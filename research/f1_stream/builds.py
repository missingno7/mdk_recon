"""python research/f1_stream/builds.py : STREAM_init in the three Windows builds (read-only oracles).

Finds the function by its prologue (sub esp,0x430 ... mov ebx,0x6630/memset), prints size, the register pattern of
the six LUT calls and where each build's instruction stream differs from the primary (relocated operands masked)."""
import sys, re, difflib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
import pe
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
MD = Cs(CS_ARCH_X86, CS_MODE_32)

def relocs(img):
    rva, size = img.dirs[5]
    off = img.rva_to_off(rva)
    out = set()
    end = off+size
    import struct
    while off < end:
        page, n = struct.unpack_from('<II', img.data, off)
        if n == 0:
            break
        for k in range((n-8)//2):
            e = struct.unpack_from('<H', img.data, off+8+2*k)[0]
            if e >> 12 == 3:
                out.add(img.image_base+page+(e & 0xfff))
        off += n
    return out

def find(img):
    d = img.data
    sig = bytes.fromhex('5589e553515256578 1ec30040000'.replace(' ', ''))
    hits = []
    i = d.find(sig)
    while i >= 0:
        hits.append(i)
        i = d.find(sig, i+1)
    return hits

def norm(m, o, rel):
    if m == 'call' or m.startswith('j'):
        return m+' T'
    if rel:
        o = re.sub(r'0x[0-9a-f]+|\b\d+\b', 'R', o)
        if 'R' not in o:
            o = o.replace(']', ' + R]')
    return f'{m} {o}'

def listing(name):
    img = pe.load(name)
    rel = relocs(img)
    res = []
    for off in find(img):
        sec = next(s for s in img.sections if s.rawoff <= off < s.rawoff+s.rawsize)
        va = img.image_base+sec.rva+off-sec.rawoff
        ins = []
        n = 0
        for x in MD.disasm(img.data[off:off+3400], va):
            r = any(x.address <= f < x.address+x.size for f in rel)
            ins.append((x.address, norm(x.mnemonic, x.op_str, r)))
            n += 1
            if n > 800:
                break
        res.append((va, ins))
    return res

def cut(ins):
    """to the last jmp back after the three out-of-line pieces: stop at the first ret following the 6th `shl`, then
    continue to the instruction before the next `push ebp`/`mov ebp, esp` pair"""
    out = []
    for k, (a, t) in enumerate(ins):
        if t == 'push ebp' and k and ins[k+1][1] == 'mov ebp, esp':
            break
        out.append((a, t))
    while out and out[-1][1].split()[0] in ('nop', 'lea', 'mov', 'add') and not out[-1][1].startswith('jmp'):
        if out[-2][1].startswith(('jmp', 'ret')) or out[-1][1] in ('mov eax, eax', 'nop'):
            out.pop()
        else:
            break
    return out

if __name__ == '__main__':
    base = None
    for name in ('mdkd3d', 'mdk95', 'mdk3dfx'):
        for va, ins in listing(name):
            ins = cut(ins)
            txt = [t for a, t in ins]
            pat = ''.join({'ecx': 'C', 'eax': 'A'}.get(t.split()[1].rstrip(','), '?') for t in txt if re.match(r'shl e.x, 8$', t))
            print(f'{name} {va:08x} instructions {len(ins)} end {ins[-1][0]:08x} lut {pat}')
            if base is None:
                base = txt
            else:
                sm = difflib.SequenceMatcher(None, base, txt, autojunk=False)
                for t, i1, i2, j1, j2 in sm.get_opcodes():
                    if t != 'equal':
                        print('   ', i1, base[i1:i2], '|', f'{ins[j1][0]:08x}' if j1 < len(ins) else '', txt[j1:j2])
