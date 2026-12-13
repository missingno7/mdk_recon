"""Group experiments by raw _TEXT, check name-dependent fixups and source line locations."""
from validate import *
from small import dw
from isolate import cases,locality,prefix,narrow,singles,styles,quartet,wider
data={}
for f in [cases,locality,prefix,narrow,singles,styles,quartet,wider]:
 for name,s,opts in f():
  assert s==(out/(name+'.c')).read_bytes(),name
for f in ['controls','isolate','locality','prefix','narrow','singles','styles','quartet','wider']:
 for r in csv.DictReader(open(lane/(f+'.csv'))):
  if int(r['source_size'])<100000:continue
  name=r['name']
  assert sha(code(out/(name+'.obj')))==r['code_sha256']
  assert sha((out/(name+'.c')).read_bytes())==r['sha256']
  data.setdefault(r['code_sha256'],[]).append(name)
rows=[]
for digest,names in data.items():
 g=obj(out/(names[0]+'.obj'))
 d=bd.summary(oracle,g)
 err=[r for r in d['blocks'] if r['result'] not in ('matched','unknown-reference')]
 shifts=[]
 last=0
 for r in d['blocks']:
  delta=r['candidate']-g.image.start-(r['oracle']-va)
  if last!=delta:shifts.append(hex(r['oracle'])+'='+str(delta))
  last=delta
 row=dict(code_sha256=digest,count=len(names),extent=g.image.end-g.image.start,placed=d['summary']['matched'],
          shifts=' '.join(shifts),
          issues=' '.join(hex(r['oracle'])+'/'+'/'.join(map(str,r['cases'])) for r in err),
          candidate_bytes=' '.join(g.image.read(r['candidate'],4).hex() for r in err),experiments=' '.join(names))
 print(row)
 rows.append(row)
save('groups.csv',rows)
changes=[]
for name,control in [('realshort','realfixed'),('reallong','realfixed'),('shortlf','reallf'),('longlf','reallf')]:
 old,new=[compare.object_module(out/(x+'.obj')) for x in (control,name)]
 left,right=[bytes(x.segments[1].data) for x in (old,new)]
 cutoff=next(z for k,y,z,_ in new.publics if k=='alien_cyl_bsp_coll_')
 assert left[:cutoff]==right[:cutoff] and len(left)==len(right)
 cons=bytes(new.segments[2].data)
 delta=len(cons)-len(old.segments[2].data)
 altered={o for o,(x,y) in enumerate(zip(left,right)) if x!=y}
 fixups=[]
 for f in new.fixups:
  if f.seg!=1:continue
  i=f.off
  if left[i:i+4]==right[i:i+4]:continue
  assert f.target==(4,2) and f.size()==4 and i>=cutoff
  assert int.from_bytes(right[i:i+4],'little')-int.from_bytes(left[i:i+4],'little')==delta
  altered.difference_update(range(i,i+4))
  fixups.append(hex(i))
 assert not altered and len(fixups)==7
 changes.append(dict(name=name,control=control,same_through=hex(cutoff-1),
          string=re.search(rb'\.\.\\mdksrc\\[^\0]+',cons)[0].decode(),CONST_bytes=len(cons),
          delta=delta,changed_fixup_offsets=' '.join(fixups)))
save('paths.csv',changes)
rows=[]
for n in ['realfixed','reallf','four_except_0','wide_explicit','form_explicit','wide_split']:
 for addr,num in dw(n).items():
  if 0xe4bb<=addr<0xf110:
   rows.append(dict(name=n,pc=hex(addr),line=num,source=(out/(n+'.c')).read_text().splitlines()[num-1].strip()))
save('lines.csv',rows)
print('real probes',sum(map(len,data.values())))
