"""prep(body) -> (Model, want{key: loc}, info). Compiles+traces a body in a TU copy; maps compiled homes to original homes."""
import sys, os, re, subprocess, json, hashlib
os.environ.setdefault('MDK_SCRATCH', 'build/f1_cam')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools')
import sim, capstone
import bsearch as B
_started = False
rx = re.compile(r'ebp - (0x[0-9a-f]+)')
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
def norm(code):
    L = list(md.disasm(code, 0)); idx = {i.address: k for k, i in enumerate(L)}; out = []
    for i in L:
        t = i.mnemonic+' '+i.op_str
        if i.mnemonic == 'call' and i.op_str.startswith('0x'): t = 'call X'
        if i.mnemonic.startswith('j') and i.op_str.startswith('0x'): t = i.mnemonic+' @%d' % idx.get(int(i.op_str, 16), -1)
        if i.mnemonic == 'sub' and i.op_str.startswith('esp, 0x') and len(out) < 12: out.append(('sub esp, F', i.op_str[5:])); continue
        m = rx.search(t); out.append((rx.sub('E', t), m.group(1) if m else None))
    while out and out[-1][0].split()[0] != 'ret': out.pop()
    return out
def start():
    global _started, W
    if _started: return
    B.start(('src/main/traverse.c', 'src/main/traverse.c', 'calc_camera_', 0x4174d0))
    B.unset = lambda b, known=None: set(); B.UNIT.unset = set(); B.UNIT.known = set()
    W = norm(B.UNIT.want); _started = True
SRC = open('src/main/traverse.c', encoding='latin-1').read().split('\n')
I0 = next(k for k, l in enumerate(SRC) if l.startswith('void calc_camera(void)')); J0 = next(k for k in range(I0, len(SRC)) if SRC[k] == '}')
def tu_text(body):
    return '\n'.join(SRC[:I0+1] + body.strip('\n').split('\n') + SRC[J0+1:])
def prep(body, tag=None):
    start()
    body = body[body.index('{'):]
    tag = tag or hashlib.sha1(body.encode()).hexdigest()[:10]
    d = f'build/f1_cam/p/{tag}'; os.makedirs(d, exist_ok=True)
    r = B.compile_batch([body], code=True)
    if 0 not in r: raise ValueError('no compile')
    got = B.CODE[r[0][0]]; G = norm(got)
    if [x[0] for x in G] != [x[0] for x in W]: raise ValueError('code differs')
    mp = {}
    for (t, a_), (t2, b_) in zip(W, G):
        if a_ is not None and t != 'sub esp, F': mp.setdefault(int(b_, 16), set()).add(int(a_, 16))
    if not os.path.exists(f'{d}/t/trace.json'):
        open(f'{d}/a.c', 'w', encoding='latin-1', newline='\n').write(tu_text(body))
        import shutil; shutil.rmtree(f'{d}/t', ignore_errors=True)
        subprocess.run([sys.executable, '-B', 'research/stackslots/trace.py', f'{d}/a.c', '--as-name', 'main/traverse.c', '--out', f'{d}/t'], capture_output=True, text=True, check=True)
    m = sim.Model(sim.load_trace(f'{d}/t/trace.json'))
    want = {}
    for k, loc in m.loc.items():
        disp = 0x14 - loc
        if disp in mp and len(mp[disp]) == 1: want[k] = 0x14 - next(iter(mp[disp]))
    return m, want, dict(score=r[0][2], dir=d)
def wrong(alloc, want):
    return {k: (hex(0x14 - alloc[k]) if k in alloc else None, hex(0x14 - v)) for k, v in want.items() if alloc.get(k) != v}
if __name__ == '__main__':
    t = open(sys.argv[1], encoding='latin-1').read()
    m, want, info = prep(t)
    ok = m.check(); o, f, a = m.run()
    print(info, 'model ok', ok[0], 'frame', hex(f), 'wrong', wrong(a, want))
