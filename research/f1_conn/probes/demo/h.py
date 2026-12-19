"""Compile demo-era check_connect with Watcom 10.6 -d2 and compare with the Aug-1996 demo code (unoptimised)."""
import sys, os, re, subprocess, tempfile, difflib, shutil
from pathlib import Path
sys.path.insert(0, 'tools')
import omf, capstone
wc = Path('C:/tools/watcom-10.6'); cc = wc/'binnt/wcc386.exe'
BASE = 0x444d0
def demo_lines():
    """The demo's check_connect: the function of research/demo/MDKDEMO.asm.txt that starts at 000413d8."""
    out = []
    for f in open('research/demo/MDKDEMO.asm.txt').read().split('\n\n'):
        if f.lstrip().startswith('000444d0'):
            for l in f.strip().split('\n'):
                m = re.match(r'([0-9a-f]{8})\s+(\S+)\s*(.*)', l.strip())
                if m: out.append((int(m[1], 16), (m[2]+' '+m[3]).strip()))
    return out
def normtext(t, idx=None):
    t = re.sub(r'\s+', ' ', t)
    def addr(m):
        v = int(m[0], 16)
        if 0x88000 <= v < 0x89000: return 'K'
        return m[0]
    t = re.sub(r'0x[0-9a-f]{5,}', addr, t)
    return t
def compile_(src, flags='-bt=dos -s -5r -d2 -of -fpi87'):
    td = Path('build/f1_conn/demo/t'); shutil.rmtree(td, ignore_errors=True); td.mkdir(parents=True)
    (td/'a.c').write_text(src)
    env = dict(SYSTEMROOT=os.environ['SYSTEMROOT'], WATCOM=str(wc), PATH=str(cc.parent), TMP=str(td.resolve()), TEMP=str(td.resolve()), INCLUDE=str(wc/'H'))
    r = subprocess.run([str(cc), *flags.split(), 'a.c', '-fo=a.obj'], cwd=td, capture_output=True, env=env, timeout=20)
    if r.returncode or not (td/'a.obj').exists(): raise ValueError(r.stdout.decode('latin1')+r.stderr.decode('latin1'))
    m, = omf.parse_object((td/'a.obj').read_bytes())
    return m
def lines(m, name='check_connect_'):
    pub = {n: (s, o) for n, s, o, l in m.publics}
    seg, start = pub[name]
    ends = sorted(o for n, (s, o) in pub.items() if s == seg and o > start)
    data = bytearray(m.segments[seg].data); end = ends[0] if ends else len(data)
    for f in m.fixups:
        if f.seg != seg or not start <= f.off < end: continue
        t = m.target_name(f)
        add = int.from_bytes(data[f.off:f.off+4], 'little')
        mm = re.match(r'_?[gf]_([0-9a-f]+)_?$', str(t))
        if mm:
            v = int(mm[1], 16) + add
            if f.self_rel: v = (v - (BASE + f.off - start + 4)) & 0xffffffff
        else:
            v = 0x88800 if not f.self_rel else (0x50000 - (BASE + f.off - start + 4)) & 0xffffffff   # constant segment or runtime helper
        data[f.off:f.off+4] = (v & 0xffffffff).to_bytes(4, 'little')
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    return [(i.address, (i.mnemonic+' '+i.op_str).strip()) for i in md.disasm(bytes(data[start:end]), BASE)]
def compare(src, show=40):
    m = compile_(src)
    got = lines(m); want = demo_lines()
    a = [normtext(re.sub(r'\b(call|j\w+) 0x[0-9a-f]+', r'\1 T', t)) for _, t in want]
    b = [normtext(re.sub(r'\b(call|j\w+) 0x[0-9a-f]+', r'\1 T', t)) for _, t in got]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    nd = 0
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal': continue
        nd += max(i2-i1, j2-j1)
        if show > 0:
            show -= 1
            print(f'-- demo {want[i1][0] if i1 < len(want) else 0:x} [{i2-i1}] vs ours [{j2-j1}]')
            for k in range(max(i2-i1, j2-j1)):
                print('   %-44s | %s' % (a[i1+k] if i1+k < i2 else '', b[j1+k] if j1+k < j2 else ''))
    print('demo instr', len(a), 'ours', len(b), 'differing', nd)
    return nd
if __name__ == '__main__':
    compare(open(sys.argv[1]).read())
