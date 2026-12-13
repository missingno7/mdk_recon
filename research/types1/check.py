from probe import *
import gate,shutil,difflib,hashlib
C=Path('candidates/types1')
H=Path('src/include')
O=B/'xxxxx'
shutil.copytree(H,O,dirs_exist_ok=True)
edits={'traverse.h':[('signed char lost_part, hitType, hitPart;', 'byte lost_part;\n            signed char hitType, hitPart;'),('byte timers[10], gluePart, glueRef;', 'unsigned short timers[5];\n    byte gluePart, glueRef;')],'chunks.h':[('byte basecol;\n            signed char ncols;', 'signed char basecol, ncols;')],'tr_alcmd.h':[('((short *)(a)->timers)','((a)->timers)')]}
patch=''
for h,changes in edits.items():
 a=b=(H/h).read_text()
 for x,y in changes:
  assert b.count(x)==1
  b=b.replace(x,y)

 (C/h).write_bytes((b.replace('\n','\r\n') if b'\r\n' in (H/h).read_bytes() else b).encode())
 patch+=''.join(difflib.unified_diff((H/h).read_bytes().decode().splitlines(True),(C/h).read_bytes().decode().splitlines(True),'a/src/include/'+h,'b/src/include/'+h))
 shutil.copyfile(C/h,O/h)
(C/'types.patch').write_bytes(patch.encode())
state=json.load(open('recovery.json'))
ctx=gate.context(state)
orig=cc.compile_one
overlay=type('Overlay',(),{'__truediv__':lambda self,p:O})()
with open(R/'checks.csv','w',newline='') as f,open(R/'peers.csv','w',newline='') as g:
 w=csv.writer(f);w.writerow('tu headers strict expected preprocessing_changed failures'.split())
 v=csv.writer(g);v.writerow('tu peer va status before after same'.split())
 for tu,t in ts.items():
  if not tu.endswith('.c'):continue
  files=set();includes(Path(tu),files)
  hs=sorted(p.name for p in files if p.name in edits)
  if not hs:continue
  def run(fn):
   cc.SRC=fn if fn is overlay else Path('src').resolve()
   return gate.rebuild(Path(tu),tu,t['profile'],ctx,{},data_map={n:int(x,16) for n,x in t.get('data_map',{}).items()},legacy='data_version' not in t)
  rows,stamp=run(overlay)
  assert stamp['preprocessed_sha256']!=t['preprocessed_sha256'],tu
  acc=gate.accepted(rows)
  bad=[n for n,i in t['functions'].items() if acc.get(n)!=i]
  w.writerow([tu,' '.join(hs),len(t['functions'])-len(bad),len(t['functions']),True,' '.join(bad)]);f.flush()
  if t.get('peers'):
   old={r['name']:r for r in run(orig)[0]}
   def score(r):return str(len(r['got']))+'/'+str(sum(a!=b for a,b in zip(r['got'],r['want']))+abs(len(r['got'])-len(r['want']))) if 'want' in r else '?'
   for r in rows:
    n=r['name']
    if n in t['peers']:v.writerow([tu,n,t['peers'][n],r['status'],score(old[n]),score(r),old[n].get('got')==r.get('got')]);g.flush()

