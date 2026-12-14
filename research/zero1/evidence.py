from pathlib import Path
import sys,os,struct,json,csv
from collections import Counter
sys.path.insert(0,'tools')
os.environ['MDK_SCRATCH']='build/z1'
import gate,compare,symbols,common
out=Path('research/zero1')
p=Path('build/z1')
read=common.load_json
img,fs,db=gate.context(symbols.ledger())
sites=img.reloc_sites()
def hx(v):return f'{v:08x}'
def pointers(a,b):return {hx(i):hx(img.u32_va(i)) for i in sorted(sites) if a<=img.u32_va(i)<b}
def hit(b):
 pool=img.section_bytes(img.section_at_rva(0x1000).name)
 i=-1
 while True:
  i=pool.find(b,i+1)
  if i<0:return
  yield hx(i+img.image_base+img.section(img.section_at_rva(0x1000).name).rva)
prefix={}
spans=read(Path('config/functions.json'))['spans']
for t,va,end,reader in [('optd3d',0x475fd0,0x475fe8,0x476afc),('fall_3d',0x40fec0,0x40ff78,0x412f94)]:
 tu=read(p/(t+'_tu.json'))['tu']
 m,stamp=gate.compile_checked(Path(tu),tu,None)
 assert stamp==read(out/'stamps.json')[tu]
 c=gate.GateComparison(m,img,fs,db,{},tu,find=True)
 n,i,lo,hi=next(x for x in c.extents if c.placed[x[0]]==reader)
 data=img.read_va(va,end-va)
 refs=pointers(va,end)
 rec=prefix[t]=dict(start=hx(va),end=hx(end),sha256=common.sha256_bytes(data),code_hits=list(hit(data)),inbound=refs,spans=[s for s in spans if int(s['va'],16)<end and int(s['end'],16)>va],reader=n,reader_size=hi-lo,fixups=[])
 for f in c.fx[i]:
  if not lo<=f.off<hi or hx(reader+f.off-lo) not in refs:continue
  rec['fixups'].append(dict(site=hx(reader+f.off-lo),target=m.target_name(f),addend=int.from_bytes(m.segments[i].data[f.off:f.off+4],'little'),disp=f.disp,method=f.target))
 if t=='optd3d':
  assert bytes(m.segments[i].data[:24])==data
  rec['triples']=list(struct.iter_unpack('<fff',data))
  assert len(rec['fixups'])==2
 else:
  faces=list(struct.iter_unpack('4B',data))
  rec['vertices']=len(set(q for v in faces for q in v[:3]))
  rec['bands']=dict(Counter(v[3] for v in faces))
  assert len(rec['fixups'])==1
 print(t,rec['fixups'],rec.get('triples'),rec.get('bands'),rec['code_hits'])
common.dump_json(out/'prefixes.json',prefix)
identities={}
for x in read(out/'amend.json'):
 va=int(x['va'],16)
 if x['kind']=='func':
  assert img.read_va(va,6).hex()=='ff2534f44800'
  assert all((img.u32_va(a)+a+4)&0xffffffff==va for a in (0x473df1,0x473f39))
  identities[x['name']]=dict(iat=[v for v in img.imports() if v[2]==0x48f434],rel32=['00473df1','00473f39'])
 else:
  addresses=sorted(pointers(va,va+1))
  assert len(addresses)>1 or 'D40 A' in x['evidence']
  identities[x['name']]=dict(va=hx(va),direct_highlow=addresses)
common.dump_json(out/'identity_sites.json',identities)
for name in ['airstrike_available','locked_object','cursor_buttons','reverse_bsp_order','DirectDrawCreate_thunk']:print(name,identities[name])
print('constants',struct.unpack('<d',img.read_va(0x493510,8)),img.read_va(0x49525c,23),img.read_va(0x496164,23))
for pos in [0x490c68,0x49227c,0x492310,0x582a90]:
 s=next(e for e in csv.DictReader(open(out/'segments.csv')) if e['base']==hx(pos))
 print(s['tu'],len(pointers(pos,pos+int(s['size']))))
