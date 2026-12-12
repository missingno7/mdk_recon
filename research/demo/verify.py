from images import *
import csv
get=lambda s:json.loads((root/s).read_text())
locked={x['path']:x['sha256'] for x in json.load(open('config/asset_hashes.json'))}
inv=get('files.json');ds=[Disc(i) for i in (0,1)]
summary={}
for d in ds:
 v=inv['volumes'][d.name];d.f.seek(0)
 assert hashlib.file_digest(d.f,'sha256').hexdigest()==v['sha256']==locked[d.path.as_posix()]
 sets=[collections.Counter((v['lba'] if v['size'] else 0,v['size']) for v in tree.values()) for tree in d.trees.values()]
 assert sets[0]==sets[-1]
 vol=u(d.read(16,2048),80)
 summary[d.name]=dict(blocks=vol,files=len(d.files),trees=list(d.trees))
 if d.stride==2352:
  d.f.seek(0);count=0;last=0;other=0;tail_hits=[]
  while buf:=d.f.read(2352*2048):
   for j in range(0,len(buf),2352):
    if buf[j:j+12]==b'\0'+b'\xff'*10+b'\0' and buf[j+15]==1:last=count
    else:
     if not other:summary[d.name]['first_other_sector']=count
     other+=1
    count+=1
   if count>vol:
    tail_hits.extend(m[0].decode('ascii') for m in re.finditer(rb'MDKDEMO|MDK\.EXE|Shiny Entertainment|mdksrc',buf[max(0,(vol-count)*2352+len(buf)):],re.I))
  summary[d.name].update(sectors=count,other=other,last_mode1=last,tail_hits=tail_hits)
for a in inv['files']:
 p=Path(a['path']);d=next(t for t in ds if t.name==p.parts[1]);k='/'.join(p.parts[2:])
 raw=zipfile.ZipFile(io.BytesIO(d.get(a['archive']))).read(p.name) if 'archive' in a else d.get(k)
 assert len(raw)==a['size'] and raw==p.read_bytes() and sha(raw)==a['sha256']
assert {a['path'] for a in inv['files']}=={p.as_posix() for d in ds for p in (Path('extracted')/d.name).rglob('*') if p.is_file()}
summary['verified_files']=len(inv['files'])
b=ds[0].get('GAME/MAIN.EXE')
summary['excluded_MAIN']=dict(sha256=sha(b),**ds[0].files['GAME/MAIN.EXE'],evidence=[s for s in strings(b).values() if 'synwars' in s or 'Bullfrog' in s],readme=ds[0].get('GAME/README.TXT')[:75].decode())
b=ds[0].get('MDK/MDK.MOV');a=int.from_bytes(b[:4],'big')
assert b[4:8]==b'mdat' and b[a+4:a+8]==b'moov'
summary['movie']=dict(moov=a,stsd_codes=[b[a+m.start()+16:a+m.start()+20].decode() for m in re.finditer(b'stsd',b[a:])])
for k,m in get('executables.json').items():
 if k.startswith('assets/'):assert locked[k]==m['sha256']==sha(Path(k).read_bytes())
 if m['format']=='MZ/LE':
  assert not any(m[t] for t in ['overlay','debug_offset','debug_size','import_modules','nonresident_size'])
  assert max(m['markers'].values())==-1 and m['watcom_trailer']!='8683'
rows=list(csv.DictReader(open(root/'correspondence.csv')));names=['demo_address','retail_MDKD3D_address']
for k in names:
 a=[r[k] for r in rows if r[k]];assert len(set(a))==len(a)
summary['pairs']=collections.Counter(r['confidence'] for r in rows)
lines=[]
for p,helpers in [(demo,['0x2bd7c','0x2be30','0x2bbe8']),(retail,['0x424de0','0x424e90','0x424af0'])]:
 f=list(csv.DictReader(open(root/(p.stem+'.xref.csv'))));sel=[r for r in f if r['string'].endswith('.c')]
 summary[p.name]=dict(file_xrefs=len(sel),unique=len(set(r['string'] for r in sel)),calls=collections.Counter(r['callee'] for r in sel))
 for r in sel:
  if r['callee'] in helpers and r['possible_line_setup']:
   reg,val,_,x=r['possible_line_setup'].split()
   lines.append([p.name,r['frame'],r['string'],r['operand'],r['next_call'],r['callee'],reg.rstrip(','),x,int(val,0)])
with open(root/'lines.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('image frame source operand call helper register setup possible_line'.split());w.writerows(lines)
summary['probes']=len(get('probes.json')['results'])
save('checks.json',summary)
print(summary)
