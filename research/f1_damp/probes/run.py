"""Compile probes/conv.c with the pinned Watcom 11.0 profile and print each function's code and trace summary."""
import sys, json, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'tools')); sys.path.insert(0, str(ROOT/'research/stackslots'))
import capstone, omf
import time
out = ROOT/'build/f1_damp'/('probe_' + str(time.time_ns()))
r = subprocess.run([sys.executable, '-B', str(ROOT/'research/stackslots/trace.py'), str(ROOT/'research/f1_damp/probes/conv.c'),
                    '--as-name', 'main/conv.c', '--out', str(out)], cwd=ROOT, capture_output=True, text=True)
print(r.stdout[-200:], r.stderr[-400:])
t = json.loads((out/'trace.json').read_text())
mod, _ = omf.parse_module((out/'plain.obj').read_bytes())
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
pubs = sorted((o, n, i) for n, i, o, l in mod.publics if mod.segments[i].cls.upper()=='CODE')
for idx, (o, n, i) in enumerate(pubs):
    end = min([p for p, _, j in pubs if j == i and p > o], default=mod.segments[i].size)
    code = bytes(mod.segments[i].data[o:end])
    print('==', n)
    for ins in md.disasm(code, 0):
        if 'ebp -' in ins.op_str or ins.mnemonic in ('fistp', 'sub'):
            print('   %04x %s %s' % (ins.address, ins.mnemonic, ins.op_str))
    p = t['passes'][idx]
    late = len(p['before'])-len(p['rough_sorted'][-1])
    homes = [(n2['id'], n2['size'], n2['loc']) for n2 in p['after'] if n2['loc'] < 0 and not n2['flags'] & 2]
    print('   first rough',len(p['rough'][0]),'names', len(p['before']), 'late', late, 'homes (id, size, loc):', homes)

for n, i, o, local in mod.publics:
    if 'multiplier' in n:
        print(n, bytes(mod.segments[i].data[o:o+8]).hex())
for s in mod.segments:
    if s and s.name == 'CONST':
        print('CONST', bytes(s.data).hex(' ', 8))
