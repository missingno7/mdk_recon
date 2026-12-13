"""Run from repository root with python -B research/inline1/census.py."""
import json,collections,csv,hashlib
from pathlib import Path
out=Path(__file__).parent
def get(f):return json.load(open('research/ps1/'+f+'.json'))
l=get('lines'); F=get('functions'); h=lambda p:p.endswith('.H')
from pathlib import Path
bins={0:Path('extracted/ps1/SCPS_100.52').read_bytes(),7:Path('extracted/ps1/wad/overlay.bin').read_bytes(),8:Path('extracted/ps1/wad/movies.bin').read_bytes()}
def off(f):return f['address']-(0x800e5930 if f['overlay'] else 0x8000f800)
def ret(f,d):
 a=off(f)+f['size']+d-8
 return bins[f['overlay']][a:a+4]==bytes.fromhex('0800e003')
F.sort(key=lambda f:(f['overlay'],f['address']))
H=[f for f in F if h(f['source_file'])]
def shifts(i):return collections.Counter({d:sum(ret(g,d) for g in F[max(0,i-6):i+7] if not g['overlay']) for d in range(-256,257,4) if ret(F[i],d)}).most_common(3)
import capstone,struct
md=capstone.Cs(capstone.CS_ARCH_MIPS,capstone.CS_MODE_MIPS32+capstone.CS_MODE_LITTLE_ENDIAN)
def delta(f):return 0 if f['overlay'] else shifts(F.index(f))[0][0]
def addr(f):return f['address']+delta(f)+(8 if f['overlay'] else 0)
def body(f):
 a=off(f)+delta(f)
 return bins[f['overlay']][a:a+f['size']]
def calls(f):
 for ov,b in bins.items():
  if f['overlay'] and ov!=f['overlay']:continue
  for i in range(0,len(b)-3,4):
   if struct.unpack_from('<I',b,i)[0]==0xc000000|(addr_cache[f['address']]>>2&0x3ffffff):yield ov,i+(0x800e5938 if ov else 0x8000f800)
addr_cache={f['address']:addr(f) for f in H}
def rows(path):return list(csv.DictReader(open('research/'+path+'.csv',encoding='utf-8-sig')))
cw=rows('crosswalk/names');mx=rows('evidence1/matrix')
def owners(f,o,a):
 return [g for g in F if g['overlay']==o and g['address']<=a-(8 if o else delta(f))<g['end']]

def save(name,data):
 with (out/(name+'.csv')).open('w',newline='',encoding='utf8') as fp:
  w=csv.DictWriter(fp,fieldnames=data[0]);w.writeheader();w.writerows(data)
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(Path('extracted/ps1/MAIN.SYM').read_bytes())==get('summary')['sha256']
assert sha(bins[0])==next(x['sha256'] for x in get('files') if x['path']=='SCPS_100.52')
for o,n in [(7,'overlay.bin'),(8,'movies.bin')]:
 assert sha(bins[o])==next(x['sha256'] for x in get('wad') if x['name'].lower()==n)
events=[];units={u['unit']:u for u in get('units')}
for s in get('sourcefiles'):
 if h(s['path']):
  assert s['line_count']==sum(x['file']==s['path'] for x in l)
  assert sorted(x['address'] for x in s['functions'])==sorted(f['address'] for f in H if f['source_file']==s['path'])
for i,x in enumerate(l):
 if not h(x['file']):continue
 u=units[x['unit']];a=x['address']
 assert x['file'] in u['files'] and x['overlay']==u['overlay']
 b=l[i+1]['address'] if i+1<len(l) and l[i+1]['unit']==x['unit'] else u['end']
 assert a<=b<=u['end']
 matches=[f for f in F if f['overlay']==x['overlay'] and f['unit']==x['unit'] and max(a,f['address'])<min(b,f['end'])]
 if matches:
  f,=matches
  assert f['source_file']==x['file'] and f['address']<=a<b<=f['end']
 else:assert a==b==u['end']
 events.append(dict(unit=x['unit'],overlay=x['overlay'],sym_offset=x['offset'],header=x['file'],line=x['line'],start=f'{a:08x}',end_exclusive=f'{b:08x}',bytes=b-a,owner=f['name'] if matches else 'unit end',classification='header definition' if matches else 'empty'))
save('inlines',events)
mac=rows('mac/tracebacks')+rows('mac/cd_tracebacks')
groups=[];sites=[];asm=[]
for f in H:
 name=f['name'];va=addr(f);code=body(f)
 assert ret(f,delta(f))
 ins=list(md.disasm(code,va));assert len(ins)*4==len(code)
 asm.extend([f"{f['unit']} {name}"]+[f"{i.address:08x} {i.mnemonic} {i.op_str}" for i in ins])
 ev=[x for x in events if x['unit']==f['unit'] and x['owner']==name]
 assert sum(x['bytes'] for x in ev)==len(code)
 hits=list(calls(f))
 groups.append(dict(header=f['source_file'],definition_line=f['start_line'],name=name,unit=f['unit'],overlay=f['overlay'],sym=f"{f['address']:08x}",disc=f'{va:08x}',shift=va-f['address'],lines=' '.join(str(x['line']) for x in ev),result=f['return_type'],params=', '.join(p['type']+p['name'] for p in f['params']),size=len(code),stores=sum(i.mnemonic in ('sw','sb','sh') for i in ins),direct_sites=len(hits),mac_exact=sum(r['name'].lstrip('.')==name for r in mac),pc_exact=sum(r['ps1_name_mangled']==name for r in cw)+sum(r['ps1_name']==name for r in mx),sha256=sha(code)))
 for o,a in hits:
  g,=owners(f,o,a)
  assert g['unit']==f['unit'] and addr(g)<=a<addr(g)+g['size']
  c=g['name']
  sites.append(dict(overlay=o,disc_jal=f'{a:08x}',target=f'{va:08x}',callee=name,caller=c,caller_shift=addr(g)-g['address'],crosswalk=' '.join(r['pc_va']+' '+r['c_name']+' '+r['confidence'] for r in cw if r['ps1_name_mangled']==c),matrix=' '.join(r['va']+' '+r['name']+' '+r['ps1_grade'] for r in mx if r['ps1_name']==c)))
save('definitions',groups);save('calls',sites)
(out/'mips.txt').write_text('\n'.join(asm)+'\n')
block=[r for r in rows('blockers1/blockers') if r['family']=='shared helper or macro']
for r in block:
 m=[x for x in mx if x['va']==r['va']]
 r['ps1_matrix']=' '.join(x['ps1_name'] for x in m)
 r['direct_sites']=sum(r['va'] in x['crosswalk']+x['matrix'] for x in sites)
save('blockers',block)
print(len(events),sum(bool(x['bytes']) for x in events),sum(x['bytes'] for x in events),len(groups),len(set(x['name'] for x in groups)),len(sites),len(block),sum(int(r['size']) for r in block))


summary=[]
for name in sorted(set(r['name'] for r in groups)):
 copies=[r for r in groups if r['name']==name]
 r=copies[0]
 assert len({(x['header'],x['definition_line'],x['sha256']) for x in copies})==1
 summary.append(dict(header=r['header'],definition_line=r['definition_line'],symbol=name,definition_count=len(copies),jal_sites=sum(x['direct_sites'] for x in copies),inline_sites=0,caller_names=' | '.join(sorted(set(x['caller'] for x in sites if x['callee']==name)))))
save('groups',summary)
assert not any(r['direct_sites'] for r in block)
