from probe import *
import gate,shutil
ctx=gate.context(json.load(open('recovery.json')))
O=B/'xxxxx'
cc.SRC=type('Overlay',(),{'__truediv__':lambda self,p:O})()
with open(R/'isolated.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('variant tu strict expected failures'.split())
 for phase in ('control','basecol','lost_part','timers'):
  shutil.copytree('src/include',O,dirs_exist_ok=True)
  header='chunks.h' if phase=='basecol' else 'traverse.h'
  if phase=='basecol':shutil.copyfile('candidates/types1/chunks.h',O/header)
  if phase=='timers':shutil.copyfile('candidates/types1/tr_alcmd.h',O/'tr_alcmd.h')
  if phase in ('timers','lost_part'):
   p=O/header
   a=p.read_bytes()
   b=Path('candidates/types1/traverse.h').read_bytes()
   pos=b'    byte *pauseloc;'
   p.write_bytes(b.split(pos)[0]+pos+a.split(pos)[1] if phase=='lost_part' else a.split(pos)[0]+pos+b.split(pos)[1])
  for tu,t in ts.items():
   if not tu.endswith('.c'):continue
   files=set();includes(Path(tu),files)
   if Path('src/include')/header not in files:continue
   rows,s=gate.rebuild(Path(tu),tu,t['profile'],ctx,{},data_map={n:int(x,16) for n,x in t.get('data_map',{}).items()},legacy='data_version' not in t)
   acc=gate.accepted(rows)
   bad=[n for n,i in t['functions'].items() if acc.get(n)!=i]
   w.writerow([phase,tu,len(t['functions'])-len(bad),len(t['functions']),' '.join(bad)]);f.flush()
