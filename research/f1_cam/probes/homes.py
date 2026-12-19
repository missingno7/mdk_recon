"""ev.py VARIANTS.txt [--ctx TU.c] : score bodies, summarise displaced homes."""
import sys, os, re, argparse
sys.path.insert(0, 'tools')
os.environ.setdefault('MDK_SCRATCH', 'build/f1_cam')
import bsearch as B, capstone
ap = argparse.ArgumentParser(); ap.add_argument('files', nargs='+'); ap.add_argument('--ctx', default='src/main/traverse.c'); ap.add_argument('-q', action='store_true')
a = ap.parse_args()
B.start(('src/main/traverse.c', a.ctx, 'calc_camera_', 0x4174d0))
u = B.UNIT
B.unset = lambda b, known=None: set()
u.unset=set(); u.known=set()
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
def ins(code):
    return [(i.address, i.mnemonic+' '+i.op_str) for i in md.disasm(code, 0)]
want = ins(u.want)
bodies, labels = [], []
for f in a.files:
    for t in re.split(r'(?m)^=====.*\n', open(f, encoding='latin-1').read()):
        t = t.strip('\n')
        if not t.strip(): continue
        t = t[t.index('{'):]
        m = re.search(r'/\*(.*?)\*/', t)
        labels.append(m.group(1).strip() if m else '?')
        n = t.count('\n')
        if n != 119: labels[-1] += f' [LINES {n}]'
        bodies.append(t)
res = {}
for i in range(0, len(bodies), B.BATCH):
    for j, r in B.compile_batch(bodies[i:i+B.BATCH], code=True).items():
        res[i+j] = r
rx = re.compile(r'ebp - (0x[0-9a-f]+)')
def norm(code):
    """instruction list with jump targets as instruction indices and ebp displacements split off"""
    L = list(md.disasm(code, 0))
    idx = {i.address: k for k, i in enumerate(L)}
    out = []
    for i in L:
        t = i.mnemonic+' '+i.op_str
        if i.mnemonic == 'call' and i.op_str.startswith('0x'): t = 'call X'
        if i.mnemonic.startswith('j') and i.op_str.startswith('0x'):
            t = i.mnemonic+' @%d' % idx.get(int(i.op_str, 16), -1)
        if i.mnemonic == 'sub' and i.op_str.startswith('esp, 0x') and len(out) < 12:
            out.append(('sub esp, F', i.op_str[5:])); continue
        m = rx.search(t)
        out.append((rx.sub('E', t), m.group(1) if m else None))
    while out and out[-1][0].split()[0] != 'ret': out.pop()
    return out
W = norm(u.want)
for i, lab in enumerate(labels):
    if i not in res:
        print(f'{i:3} NOCOMPILE {lab}'); continue
    r = res[i]
    got = B.CODE[r[0]]
    G = norm(got)
    if [x[0] for x in G] != [x[0] for x in W]:
        k = next((k for k, (x, y) in enumerate(zip(G, W)) if x[0] != y[0]), -1)
        nd = sum(x[0] != y[0] for x, y in zip(G, W)) if len(G) == len(W) else -1
        print(f'{i:3} score {r[2]:6} bytes {r[3]:5} size {r[1]} CODE DIFFERS n={len(G)}/{len(W)} nd={nd} first@{k}: {W[k][0] if k>=0 else ""} || {G[k][0] if k>=0 else ""} | {lab}'); continue
    mp = {}
    for (t, a_), (t2, b_) in zip(W, G):
        if a_ is not None and t != 'sub esp, F': mp.setdefault(a_, set()).add(b_)
    frame = [b_ for (t, a_), (t2, b_) in zip(W, G) if t == 'sub esp, F'][0]
    bad = sorted((int(k, 16), k, sorted(v)) for k, v in mp.items() if v != {k})
    hs = ' '.join(f'{k[2:]}>{",".join(x[2:] for x in v)}' for _, k, v in bad)
    # order metric: homes sorted by compiled offset; how many are outside the longest increasing run of original offsets
    one = sorted((int(sorted(v)[0], 16), int(k, 16)) for k, v in mp.items() if int(k, 16) % 4 == 0 and int(k, 16) not in (0x98, 0x9c, 0xa4, 0xa8, 0xb0, 0xb4, 0xbc, 0xc0))
    seq = [o for _, o in one]
    import bisect
    tails = []
    for x in seq:
        k = bisect.bisect_left(tails, x)
        if k == len(tails): tails.append(x)
        else: tails[k] = x
    lis = len(seq) - len(tails)
    cseq = ' '.join(f'{x:x}' for x in seq)
    print(f'{i:3} score {r[2]:6} bytes {r[3]:5} frame {frame} wrong {len(bad):2}/{len(mp)} lis {lis:2} | {lab} | order {cseq}')
