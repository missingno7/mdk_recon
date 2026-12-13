from sites import *
import hashlib
rows=read('types1/diffs')
layouts=read('types1/layout')
changed=set(x['tu'] for x in read('types1/checks'))
with open(R/'coverage.csv','w',newline='') as g:
 w=csv.writer(g);w.writerow(['tu','peer','va','affected','Mac parameters by name','visible definitions (upper bound)'])
 for tu,t in ts.items():
  if not t.get('peers'):continue
  files=set();includes(Path(tu),files)
  names=[x['struct'] for x in layouts if x['field']=='@size' and Path(x['source']) in files]
  for n,a in t['peers'].items():w.writerow([tu,n,a,tu in changed,mac.get(n.strip('_'),''),' '.join(names)])
print(len(read('types1/coverage')),len(set(x['tu'] for x in read('types1/coverage'))))
print(collections.Counter('no PS' if x['PS1'].startswith('no') else 'PS' for x in rows if x['field']=='@size'))
print(collections.Counter('header' if x['source'].endswith('.h') else 'local' for x in rows if x['field']=='@size'))
print(sum(x['Mac'].endswith('parameter only') for x in rows if x['field']=='@size'))
with open(R/'inputs.csv','w',newline='') as g:
 w=csv.writer(g);w.writerow(['file','sha256'])
 for p in [Path('recovery.json'),Path('config/functions.json'),Path('config/toolchain.json'),*sorted(Path('src/include').glob('*.h')),*sorted(Path('candidates/types1').glob('*'))]:
  w.writerow([p.as_posix(),hashlib.sha256(p.read_bytes()).hexdigest()])
for x in read('types1/checks'):
 assert x['expected']==x['strict']
assert all(x['same']=='True' for x in read('types1/peers'))
