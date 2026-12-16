"""unres.py TU FILE PUBLIC VA: names in a byte-exact function that the symbol database does not prove yet."""
import sys,json,tempfile,collections,struct; sys.path.insert(0,'tools')
from pathlib import Path
import bsearch as B, pe
tu,f,name,va=sys.argv[1:5]; va=int(va,16)
B.start((tu,f,name,va)); u=B.UNIT; omf=B.omf; CC=B.CC
S=json.load(open('config/symbols.json',encoding='utf-8')); S=S.get('symbols',S)
by=collections.defaultdict(list)
for k,v in S.items(): by[int(v['va'],16)].append((k,v['status']))
E={}
for k,v in S.items():
    for n in [k,*v['aliases'],v.get('external','')]: E.setdefault(n,(k,v))
A=pe.load()
with tempfile.TemporaryDirectory(prefix='b',dir=B.INFRA/'cc') as td:
    class L: pass
    L.tu,L.path,L.input=u.tu,u.path,u.path.parent
    obj,_=CC.compile(L,Path(td),Path(f).read_text('latin1').replace('\r\n','\n').encode('latin1')); mod,_=omf.parse_module(obj.read_bytes())
i,o=next((i,o) for n,i,o,l in mod.publics if n==u.target)
out=collections.defaultdict(list)
for x in mod.fixups:
    if x.seg==i and o<=x.off<o+u.size and x.target[0]&3==2:
        n=mod.externs[x.target[1]]; at=va+x.off-o; raw=struct.unpack('<I',A.read_va(at,4))[0]
        t=(raw+at+4&0xffffffff) if x.self_rel else raw
        add=(x.disp or 0)+int.from_bytes(mod.segments[i].data[x.off:x.off+4],'little')
        out[n].append((at,t-add&0xffffffff))
for n,r in sorted(out.items()):
    c=n.strip('_'); base={t for _,t in r}
    q=[E[y] for y in (n,c,n[1:],n[:-1]) if y in E]
    if any(v['status'] in('matched','confirmed','lib','import') and {int(v['va'],16)}==base for k,v in q): continue
    print(n,len(r),[hex(t) for t in base],'at that address:',[by[t] for t in base],'| name in DB:',[(k,v['va'],v['status']) for k,v in q])
