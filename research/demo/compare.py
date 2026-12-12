from images import *
import capstone as cs,csv,bisect
from collections import Counter,defaultdict
md=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_32);md.skipdata=True
def table(name,cols,rows):
 with open(root/name,'w',newline='') as f:
  w=csv.writer(f);w.writerow(cols.split());w.writerows(rows)
def analyze(p,end):
 c,code,d,data,fx=load(p)
 f=[c+m.start() for m in re.finditer(rb'\x55\x89\xe5',code[:end-c])]
 ss=sorted(fx);db={};lines=[];stat=Counter();sites=[]
 for x,y in zip(f,f[1:]+[end]):
  b=code[x-c:y-c];pr=re.match(rb'\x55\x89\xe5[\x50-\x53\x56\x57]*',b).end()
  long=b[pr:pr+2]==b'\x81\xec';short=b[pr:pr+2]==b'\x83\xec'
  n=u(b,pr+2) if long else (b[pr+2] if short else None)
  stat['frames']+=1;stat['long']+=long;stat['short']+=short;stat['long_small']+=long and n<128;stat['zero']+=n==0
  i=list(md.disasm_lite(b,x));refs={};calls=[];nums=set();strings_at={};text=[];spill=[];loads=0
  for a in ss[bisect.bisect_left(ss,x):bisect.bisect_left(ss,y)]:
   t=fx[a]
   if d<=t<d+len(data):
    v=re.match(rb'[\r\n\t -~]{3,}\0',data[t-d:t-d+400])
    if v and re.search(rb'[a-zA-Z]{2}',v[0]):
     s=v[0][:-1].decode();refs[a]=s
  for j,(a,l,m,v) in enumerate(i):
   if m=='call' and v.startswith('0x'):calls.append(int(v,16))
   if m=='mov' and re.match(r'e\w+, \w+ ptr \[ebp -',v):loads+=1
   if a-x<36 and m=='mov' and re.match(r'dword ptr \[ebp - .*\], e(ax|dx|bx|cx)$',v):spill.append(v[-3:])
   if m.startswith('f') or m=='wait':stat[m]+=1
   rr=[k for k in range(a,a+l) if k in refs]
   text.append('%08x  %-7s %s%s'%(a,m,v,('  ; '+repr(refs[rr[0]])) if rr else ''))
   if m in ('mov','cmp','and','or','push','add','sub','imul','test') and not rr and not any(k in fx for k in range(a,a+l)) and 'esp' not in v:
    val=re.search(r'(?:^|, )(0x[0-9a-f]+)$',v)
    if val and 16<=int(val[1],16)<0xfffffff0:nums.add(val[1])
   for k in rr:
    s=refs[k];src=s.lower().endswith('.c');key=s.split('\\')[-1] if src else s
    strings_at.setdefault(key,[]).append(hex(k))
    call=next(((r,op) for r,_,mn,op in i[j+1:j+14] if mn=='call'),(0,''))
    reg=''
    if src and v.startswith(('edx,','ebx,')) and call[0]:
     reg='ebx' if v.startswith('edx,') else 'ecx'
     near=[(abs(h-j),r,op) for h,(r,_,mn,op) in enumerate(i[max(0,j-6):j+14],max(0,j-6)) if r<call[0] and mn=='mov' and op.startswith(reg+', ') and re.fullmatch('(?:0x[0-9a-f]+|[0-9]+)',op[5:])]
     if near:
      _,r,op=min(near);reg=op+' @ '+hex(r)
     else:reg=''
    sites.append([hex(x),hex(k),hex(fx[k]),s,hex(call[0]) if call[0] else '',call[1],reg])
  stat['all4']+=spill[:4]==['eax','edx','ebx','ecx'];stat['entry_spill']+=bool(spill);stat['frame_loads']+=loads;stat['instructions']+=len(i)
  db[x]=dict(span=y-x,long=long,frame=n,spill=spill,loads=loads,refs=strings_at,calls=calls,constants=sorted(nums))
  lines.extend(['',*text])
 table(p.stem+'.xref.csv','frame operand target string next_call callee possible_line_setup',sites)
 (root/(p.stem+'.asm.txt')).write_text('\n'.join(lines)+'\n')
 save(p.stem+'.frames.json',dict(stats=stat,frames={hex(k):v for k,v in db.items()}))
 print(p.stem,[(k,stat[k]) for k in 'frames long short long_small zero all4 entry_spill frame_loads instructions fld fmul fistp wait'.split()])
 return db
D=analyze(demo,0x50600);R=analyze(retail,0x4793c0)
def index(db,field):
 out=defaultdict(set)
 for x,row in db.items():
  for v in row[field]:out[v].add(x)
 return out
ds,rs,dc,rc,di,ri=[index(db,f) for f in ('refs','constants','calls') for db in (D,R)]
shared={s for s in ds if ds[s] and rs.get(s)}
table('shared.csv','literal_or_basename demo_starts retail_starts',[(s,' '.join(map(hex,sorted(ds[s]))),' '.join(map(hex,sorted(rs[s])))) for s in sorted(shared)])
matches={};reasons={};certainty={}
def note(x,y,e,level):
 assert x not in matches and y not in matches.values()
 matches[x]=y;reasons[x]=e;certainty[x]=level
def details(x,y):
 s=sorted(D[x]['refs'].keys()&R[y]['refs'].keys())
 vals=sorted(set(D[x]['constants'])&set(R[y]['constants']),key=lambda z:(len(dc[z])*len(rc[z]),z))
 return ['%r @ %s/%s'%(k,D[x]['refs'][k][0],R[y]['refs'][k][0]) for k in s]+(['immediates '+' '.join(vals[:6])] if vals else [])
for x in D:
 anchors={next(iter(rs[s])) for s in D[x]['refs'] if len(ds[s])==len(rs[s])==1 and len(s)>=6 and not s.endswith('.c')}
 if len(anchors)==1:
  y=anchors.pop()
  if y not in matches.values():note(x,y,details(x,y),'high' if any(len(s)>11 and not s.endswith('.c') for s in D[x]['refs'].keys()&R[y]['refs'].keys()) else 'medium')
for x,y,e in [(0x154a0,0x4081a4,'Between colour nodes and Illegal tree. RGB interpolation +28/+29/+2a, 256 weights, >>8'),(0x15690,0x40a2d0,'Error receiver from colour node exhaustion, illegal tree and MemInit'),(0x2bd7c,0x424de0,'File/line release helper from allocenm and chunks, EDX filename and EBX line')]:
 if x not in matches:note(x,y,[e]+details(x,y),'high')
for x,y,e in [(0x4ebb4,0x45c510,'BLOWOFF allocation, both counts scaled by 0x24, base 0x30 vs 0x5c, lines 1748 vs 6033'),(0x27118,0x41f8a8,'gifread.c calls at 128/129/130/299 vs 124/125/126/295'),(0x2bbe8,0x424af0,'four line-tagged calls from gifread.c; memory initialization guard'),(0x2be30,0x424e90,'BLOWOFF allocation target and no-memory format'),(0x50600,0x4793c0,'memset-like target, node call 0x15469/0x408179, EDX=0 EBX=40'),(0x5068f,0x479511,'formatting call in sound mode and Gosub errors, stack arguments'),(0x50618,0x4797c0,'x87 truncation helper; fnstcw/fldcw/frndint/restore before fistp')]:
 if x not in matches:note(x,y,[e]+(details(x,y) if x in D else []),'high')
 else:
  assert matches[x]==y
  reasons[x].insert(0,e);certainty[x]='high'
for step in range(4):
 valid={v:t for v,t in matches.items() if certainty[v]!='low' and v in D}
 proposals=defaultdict(list);back=defaultdict(list)
 for x in D.keys()-matches.keys():
  a=D[x];pool=set()
  for s in a['refs']:pool.update(rs[s])
  for k in a['constants']:
   if len(dc[k])<=8 and len(rc[k])<=10:pool.update(rc[k])
  for v in di[x]&valid.keys():pool.update(R[matches[v]]['calls'])
  for v in set(a['calls'])&valid.keys():
   if len(ri[matches[v]])<15:pool.update(ri[matches[v]])
  for y in (pool&R.keys())-set(matches.values()):
   b=R[y];s=a['refs'].keys()&b['refs'].keys()
   rare=[t for t in set(a['constants'])&set(b['constants']) if len(dc[t])<=8 and len(rc[t])<=10]
   inc=[v for v in di[x]&valid.keys() if matches[v] in ri[y]]
   out=[v for v in set(a['calls'])&valid.keys() if matches[v] in b['calls'] and len(ri[matches[v]])<15]
   if not (s or len(rare)>=2 or len(inc)+len(out)>=2 or (rare and (inc or out))):continue
   score=sum(3 if len(t)>=6 else 1 for t in s)+2*len(rare)+2*len(inc)+2*len(out)
   if score<4 or (not s and not inc and not out and len(rare)<3):continue
   e=details(x,y)
   for label,vs in [('caller',inc),('callee',out)]:
    if vs:e.append(label+' '+' '.join(hex(v)+'/'+hex(matches[v]) for v in sorted(vs)[:4]))
   proposals[x].append((score,y,e));back[y].append((score,x))
 def clear(a):return len(a)==1 or sorted(a)[-1][0]-sorted(a)[-2][0]>=2
 for x in sorted(proposals):
  sc,y,e=max(proposals[x])
  if clear(proposals[x]) and clear(back[y]) and max(back[y])[1]==x:note(x,y,e,'medium' if sc>=6 else 'low')
table('correspondence.csv','demo_address retail_MDKD3D_address evidence confidence',[(hex(x),hex(matches[x]),' | '.join(reasons[x]),certainty[x]) if x in matches else (hex(x),'',' '.join(repr(k) for k in D[x]['refs']),'unresolved') for x in sorted(D.keys()|matches.keys())])
print(len(matches),Counter(certainty.values()),len(shared))



