from pathlib import Path
import json,re,capstone
from collections import defaultdict
f=next(x for x in json.load(open('research/ps1/functions.json')) if 'DAMP_ControlSnowBoard' in x['name'])
code=Path('extracted/ps1/SCPS_100.52').read_bytes()
a=0x80027aec
offset=a-0x8000f800
sym=f['address']
md=capstone.Cs(capstone.CS_ARCH_MIPS,capstone.CS_MODE_MIPS32+capstone.CS_MODE_LITTLE_ENDIAN)
md.skipdata=True
locs={x['stack_offset']+408:x['name'] for x in f['locals'] if 'stack_offset' in x and not x['block']}
for x in f['locals']:
    if x.get('block') in [594,921,1057,1591,1768,1778,2063] and 'stack_offset' in x:
        k=x['stack_offset']+408
        locs[k]=locs.get(k,'')+'|'+x['name']
print(locs)
lines={x['address']-sym:x['line']-5415 for x in json.load(open('research/ps1/lines.json')) if x['unit']==5 and f['address']<=x['address']<f['end']}
line=0
for i in md.disasm(code[offset:offset+10000],a):
    k=i.address-a
    if k in lines:line=lines[k]
    s=i.op_str
    m=re.search(r'(0x[0-9a-f]+)\(\$sp\)',s)
    tag=''
    if m: tag=locs.get(int(m[1],16),'')
    print(f'{k:04x} {line:3d} {i.mnemonic} {s} {tag}')
