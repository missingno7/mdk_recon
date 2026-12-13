from probe import *
import gate,shutil
ctx=gate.context(json.load(open('recovery.json')))
tu='src/main/tr_alcmd.c'
t=ts[tu]
for i in range(1,25):
 h=B/('x'*i)
 shutil.copytree('src/include',h,dirs_exist_ok=True)
 cc.SRC=type('Overlay',(),{'__truediv__':lambda self,p:h})()
 for phase in ('control','candidate'):
  if phase=='candidate':
   for p in Path('candidates/types1').glob('*.h'):shutil.copyfile(p,h/p.name)
  rows,s=gate.rebuild(Path(tu),tu,t['profile'],ctx,{},data_map={n:int(x,16) for n,x in t.get('data_map',{}).items()},legacy='data_version' not in t)
  acc=gate.accepted(rows)
  print(i,phase,len(acc),flush=True)
  if acc!=t['functions']:break
 else:break
