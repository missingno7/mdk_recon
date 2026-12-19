import local
local.route()
from base import *
import json,difflib,collections
import wcctrace
def observe(name,src,tag='tr',fulltu=True):
 folder=D/(tag+name)
 f=D/(tag+name+'.c')
 if not f.exists() or f.read_bytes()!=src: f.write_bytes(src)
 p=folder/'info.json'
 if p.exists() and json.loads(p.read_text())['sha256']==trace.digest(f):
  data=json.loads(p.read_text())
 else:
  data=trace.observe(f,folder,'main/tr_damp.c' if fulltu else 'main/probe.c')
  if fulltu:
   index=next(i for i,(_,n) in enumerate(data['publics']) if n==slots.PUB)
   data['passes']=[data['passes'][index]]
  p.write_text(json.dumps(data))
 return data['passes'],folder
def info(r):
 rough=r['rough'][0]
 nl=len(r['before'])-len(r['rough_sorted'][-1])
 return rough,r['before'][:nl]
def summary(r):
 a,l=info(r)
 return len(a),len(l),len(r['before']),r['frame']
def key(n):return (n['size'],n['type'],n['savings'],n['flags']&256)
def diff(r1,r2):
 out=[]
 for p,q in zip(info(r1),info(r2)):
  a,b=[list(map(key,x)) for x in (p,q)]
  s=difflib.SequenceMatcher(None,a,b,autojunk=False)
  out.append(' '.join(f'{i}:{a[i:j]}>{b[k:l]}' for op,i,j,k,l in s.get_opcodes() if op!='equal'))
 return out
def dump(r):
 loc={(k['id'],k['offset']):k['loc'] for k in r['after'] if k['loc']<0 and not k['flags']&2}
 for i,n in enumerate(info(r)[0]):
  print(i,n['id'],n['size'], n['type'], n['savings'], '%04x'%n['flags'], '%04x'%n['usage'],n['block'],loc.get((n['id'],n['offset']),''))
if __name__=='__main__':
 for name in sys.argv[1:]:
  test=name=='probe'
  src=(R/'probe.c').read_bytes() if test else (D/(name+'.c')).read_bytes()
  (r,),folder=observe(name,src,fulltu=not test)
  print(name,summary(r))
  dump(r)
