"""python research/f1_stream/probes/p.py FILE.c [function_] [--pat]  compile a probe with the gate profile, list the code.
--pat prints only the register letter that holds the scaled index of each LUT call (C = ECX, A = EAX)."""
import os, sys, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'tools'))
os.environ.setdefault('MDK_SCRATCH', 'build/f1_stream')
import cc, omf
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

def build(path, extra=()):
    out = ROOT/'build/f1_stream/probe'/(Path(path).stem+'.obj')
    out.parent.mkdir(parents=True, exist_ok=True)
    prof = cc.profile(cc.default_profile(''))
    rc, text = cc.compile_one(path, out, flags=list(prof['flags'])+list(extra))
    if rc:
        raise SystemExit(text)
    return out.read_bytes()

def code(objbytes, fn=None):
    mod, _ = omf.parse_module(objbytes)
    pubs = sorted((i, o, n) for n, i, o, l in mod.publics)
    res = {}
    for k, (i, o, n) in enumerate(pubs):
        if mod.segments[i].size == 0:
            continue
        end = min([p for j, p, _ in pubs if j == i and p > o], default=mod.segments[i].size)
        res[n] = (o, bytes(mod.segments[i].data[o:end]))
    return res

def dis(b, base=0):
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    return [(x.address, x.mnemonic, x.op_str) for x in md.disasm(b, base)]

def pattern(lines):
    """One letter per `shl REG, 8`."""
    return ''.join({'ecx': 'C', 'eax': 'A', 'edx': 'D', 'ebx': 'B'}.get(o.split(',')[0], '?')
                   for a, m, o in lines if m == 'shl' and o.endswith(', 8'))

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    obj = build(args[0])
    fns = code(obj)
    for n, (o, b) in fns.items():
        if len(args) > 1 and n != args[1]:
            continue
        L = dis(b)
        if '--pat' in sys.argv:
            print(n, pattern(L))
        else:
            print(n)
            for a, m, o in L:
                print(f'  {a:04x} {m} {o}')
