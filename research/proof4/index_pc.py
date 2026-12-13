from rank import *
import pe,funcmap
ix={k:{int(v):r for v,r in z.items()} for k,z in read(b/'index.json').items()}
globals().update(ix)
img=pe.load()
f=funcmap.inventory(img)
def nm(v):return names.get(v,'%08x'%v)
def hx(v):return '%08x'%v
def show(i):return (hx(i[0])+' '+i[1]+' '+i[2]).strip()
refs=collections.defaultdict(list)
for p,x in targets.items():refs[x].append(p)
def field(p):
    if p not in fields:return hx(p)+' data/undecoded'
    a,j=fields[p]
    return nm(a)+' '+show(records[a][j])
if __name__=='__main__':
    for x,n in sorted(s.items()):
        r=db[n]
        if r['kind']=='func':
            print(n,hx(x),'in',','.join(dict.fromkeys(nm(a) for a,v in calls.get(x,[])))[:130],'out',' '.join(dict.fromkeys(i[2] for i in records[x] if i[2] and (i[3] or "'" in i[2] or '!' in i[2])))[:230])
        elif not n.startswith('anim_'):
            a=list(dict.fromkeys(nm(fields[p][0]) for p in refs[x] if p in fields))
            print(n,hx(x),len(refs[x]),','.join(a[:5]))
