import csv, json, capstone, hashlib
from pathlib import Path
d=json.load(open('research/mac/pef.json'))['update']
f=next(x for x in csv.DictReader(open('research/mac/functions.csv')) if x['name']=='DAMP_ControlSnowBoard')
b=Path(d['file']).read_bytes()
assert hashlib.sha256(b).hexdigest()==d['sha256']
off=d['sections'][0]['offset']+int(f['addr'],16)
md=capstone.Cs(capstone.CS_ARCH_PPC, capstone.CS_MODE_BIG_ENDIAN|capstone.CS_MODE_32)
md.skipdata=True
a=['%04x %s %s'%(i.address,i.mnemonic,i.op_str) for i in md.disasm(b[off:off+int(f['size'])],0)]
Path('build/f1_damp3/mac.txt').write_text('\n'.join(a))
