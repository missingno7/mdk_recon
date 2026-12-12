from pathlib import Path
import struct,hashlib,collections,re,json,io,zipfile
root=Path('research/demo')
def save(n,x):
 (root/n).write_text(json.dumps(x,indent=2,ensure_ascii=True)+'\n')
def sha(b):return hashlib.sha256(b).hexdigest()
def u(b,x):return struct.unpack_from('<I',b,x)[0]
class Disc:
 def __init__(self,n):
  self.name=['pcgames','cdzone47'][n];self.path=Path('assets')/['PC_GAMES.ISO','CDZone47.img'][n]
  self.f=self.path.open('rb');self.stride=[2048,2352][n]
  self.trees={}
  for i in range(16,25):
   b=self.read(i,2048)
   assert b[1:6]==b'CD001'
   if b[0]==255:break
   if b[0] in [1,2]:
    enc='ascii' if b[0]==1 else 'utf-16be'
    tree=self.trees[enc]={}
    def walk(l,s,d):
     z=self.read(l,s);p=0
     while p<len(z):
      if not z[p]:p=(p//2048+1)*2048;continue
      a=z[p:p+z[p]];p+=len(a);k=a[33:33+a[32]]
      if k in (b'\0',b'\1'):continue
      path=d+k.decode(enc,errors='replace').split(';')[0].rstrip('.')
      lba,size=u(a,2),u(a,10);date='%04d-%02d-%02dT%02d:%02d:%02d'%(1900+a[18],*a[19:24])
      if a[25]&2:walk(lba,size,path+'/')
      else:
       assert path not in tree
       tree[path]=dict(lba=lba,size=size,date=date,utc_offset_minutes=15*int.from_bytes(a[24:25],'little',signed=True))
    walk(u(b,158),u(b,166),'')
  self.files=list(self.trees.values())[-1]
 def read(self,l,s):
  self.f.seek(l*self.stride)
  if self.stride==2048:return self.f.read(s)
  buf=self.f.read((s+2047)//2048*2352)
  assert all(m==1 for m in buf[15::2352])
  return b''.join(buf[i+16:i+2064] for i in range(0,len(buf),2352))[:s]
 def get(self,k):
  a=self.files[k];b=self.read(a['lba'],a['size']);assert len(b)==a['size'];return b
if __name__=='__main__':
 for i in (0,1):
  d=Disc(i);save(d.name+'.json',d.trees)
  for t,v in d.trees.items():
   print(t,len(v),collections.Counter(k.split('/')[0] for k in v).most_common(50),collections.Counter(Path(k).suffix.lower() for k in v).most_common(45))
   print([k for k in v if re.search('mdk|shiny|main.exe',k,re.I)][:70])
