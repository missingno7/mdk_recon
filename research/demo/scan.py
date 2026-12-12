from discs import *
from containers import members
extra={}
rows=[];hits={};archives={};vols={};errors={}
def inspect(k,b):
 try:
  m=members(k,b)
  if m:extra[k]=m
 except Exception as e:errors[k]='member listing '+repr(e)
 low=b.lower()
 for t in (b'mdk',b'm.d.k',b'm d k',b'shiny',b'murder death',b'm\x00d\x00k\x00',b'm\x00.\x00d\x00.\x00k'):
  j=low.find(t)
  while j>=0:
   ctx=b[max(0,j-40):j+60]
   if len(re.findall(rb'[ -~]',ctx))>=min(20,len(ctx)//2) or len(t)>4:
    hits.setdefault(k,[]).append([j,''.join(chr(v) if 32<=v<127 else '.' for v in ctx)])
   j=low.find(t,j+1)
 if b'PK\x05\x06' in b or k.lower().endswith('.zip'):
  try:
   with zipfile.ZipFile(io.BytesIO(b)) as z:
    archives[k]=[m.filename for m in z.infolist()]
    for m in z.infolist():
     try:inspect(k+'!'+m.filename,z.read(m))
     except Exception as e:errors[k+'!'+m.filename]=str(e)
   return
  except Exception as e:errors[k]=str(e)
 sig={s.decode('latin1'):b.find(s) for s in (b'MSCF',b'Rar!\x1a',b'ISc(',b'\x13\x5d\x65\x8c',b'PK\x03\x04',b'**ACE**',b'InstallShield',b'WSetup',b'Wise Installation') if s in b}
 if sig or Path(k).suffix.lower() in ['.z','.cab','.pak','.arj','.rar','.lzh','.pkg','.ins','.msi','.arc'] or (b[:2]==b'MZ' and len(b)>350000):archives[k]=[len(b),b[:10].hex(),sig]
for i in (0,1):
 d=Disc(i);vols[d.name]=dict(path=str(d.path),size=d.path.stat().st_size,sha256=hashlib.file_digest(d.f.seek(0) or d.f,'sha256').hexdigest(),stride=d.stride,files=len(d.files))
 for k,v in sorted(d.files.items(),key=lambda x:x[1]['lba']):
  b=d.get(k);inspect(d.name+'/'+k,b)
  if k.startswith(('MDK/','Dosdemos/Mdk/')) or k in ('PCGAMES/PCGAMES.TXT','PCGAMES/CONTENTS.RTF','Zone/11.BAT'):
   def extract(path,b,v):
    p=Path('extracted')/d.name/path;p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(b)
    rows.append(dict(path=p.as_posix(),sha256=sha(b),**v))
   extract(k,b,v)
   if k.endswith('.ZIP'):
    with zipfile.ZipFile(io.BytesIO(b)) as z:
     m,=z.infolist();assert m.filename=='MDKDEMO.EXE'
     extract(k+'.contents/'+m.filename,z.read(m),dict(size=m.file_size,date='%04d-%02d-%02dT%02d:%02d:%02d'%m.date_time,archive=k))
save('containers.json',extra)
save('scan.json',dict(volumes=vols,hits=hits,archives=archives,errors=errors))
b=d.get('PCZONE.EXE')
action=next(v for v in b.splitlines() if b'11.bat' in v.lower())
ref=dict(disc=d.name,path='PCZONE.EXE',sha256=sha(b),**d.files['PCZONE.EXE'],offset=b.index(action),action=action.decode())
save('files.json',dict(volumes=vols,files=rows,mixed_disc_references_only=[ref]))


