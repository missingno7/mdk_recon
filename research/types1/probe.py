from pathlib import Path
import re,sys,os,json,struct,csv
sys.path.insert(0,'tools')
B=Path('build/types1').resolve()
B.mkdir(exist_ok=True,parents=True)
os.environ['MDK_SCRATCH']=str(B)
import cc,compare
R=Path('research/types1')
ts=json.load(open('recovery.json'))['tus']
def clean(p):
 s=p.read_text(encoding='latin1').replace('\\\n',' ')
 return re.sub(r'/\*.*?\*/|//[^\n]*',' ',s,flags=re.S)
def includes(p,seen):
 if p in seen:return
 seen.add(p)
 for h in re.findall(r'#include\s*"([^"]+)"',clean(p)):
  q=Path('src/include')/h
  if q.is_file():includes(q,seen)
def split(s,sep):
 d=i=0
 for j,c in enumerate(s):
  d+=(c in '({[')-(c in ')}]')
  if not d and c==sep:
   yield s[i:j].strip()
   i=j+1
 if s[i:].strip():yield s[i:].strip()
def fields(s,prefix=''):
 for v in split(s,';'):
  if '{' in v:
   name=v.rsplit('}',1)[1].strip()
   if name:
    yield prefix+name.lstrip('*'),v.split('{')[0]+(' *' if '*' in name else '')
    if '*' in name:continue
   yield from fields(v[v.index('{')+1:v.rindex('}')],prefix+(name+'.' if name else ''))
   continue
  for i,q in enumerate(split(v,',')):
   fn=re.search(r'\(\s*(?:\w+\s*)?\*\s*(\w+)(?:\[\d+\])?\s*\)',q)
   if fn:
    yield prefix+fn[1],q.replace(fn[1],'',1)
    continue
   a=re.fullmatch(r'(.*?)(\**)\s*(\w+)\s*((?:\[.*\])*)',q)
   if not a:raise ValueError(v)
   if not i:t=a[1].strip()
   yield prefix+a[3],(t+' '+a[2]+a[4]).strip()
def defs(p):
 s=clean(p)
 for m in re.finditer(r'^(typedef\s+)?(struct|union)\s*(\w*)\s*\{',s,re.M):
  v=next(split(s[m.start():],';'))
  name=v.rsplit('}',1)[1].strip() if m[1] else m[3]
  if not name or not name.isidentifier():continue
  typ=name if m[1] else m[2]+' '+name
  pack=re.findall(r'#pragma\s+pack\((.*?)\)',s[:m.start()])
  yield name,typ,(pack or [''])[-1] or 'default',list(fields(v[v.index('{')+1:v.rindex('}')]))
def main():
 seen=set()
 rows=[]
 for tu,t in sorted(ts.items(),key=lambda x:not x[1].get('peers')):
  if not tu.endswith('.c'):continue
  files=set()
  includes(Path(tu),files)
  files={p for p in files-seen if p.suffix=='.h' or t.get('peers')}
  args=[];items=[]
  for p in sorted(files):
   for name,typ,pack,fs in defs(p):
    for f,ft in [('@size',typ)]+fs:
     items.append([p.as_posix(),name,pack,f,ft,tu])
     args.extend(['0','sizeof('+typ+')'] if f=='@size' else [f'offsetof({typ},{f})',f'sizeof((({typ}*)0)->{f})'])
  if not args:continue
  src=B/'a.c'
  src.write_bytes(Path(tu).read_bytes()+('\n#include <stddef.h>\nunsigned long auditTable[]={\n'+',\n'.join(args)+'};\n').encode())
  o=t['options']
  rc,log=cc.compile_one(src,B/'a.obj',o['flags'],o['install'],o['tool'],extra_include=[Path(tu).parent],as_name=tu[4:])
  if rc:
   print(tu,log[:400]);continue
  mod=compare.object_module(B/'a.obj')
  _,si,off,_=next(x for x in mod.publics if 'auditTable' in x[0])
  for i,item in enumerate(items):
   rows.append(item+list(struct.unpack_from('<II',mod.segments[si].data,off+i*8)))
  seen.update(files)
 print(len(rows),'missing',[(p.name,len(list(defs(p)))) for p in Path('src/include').glob('*.h') if p not in seen and list(defs(p))])
 with open(R/'layout.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow('source struct pack field type probe offset size'.split());w.writerows(rows)
if __name__=='__main__':main()

