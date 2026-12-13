"""Diagnostic correspondence only. No bytes or bindings awarded from masks."""
from index_pc import *
from bisect import bisect_left
import re
siblings={n:pe.load(n) for n in ('mdk95','mdk3dfx')}
active={int(r['va'],16):n for n,r in db.items() if r['kind']=='data' and r['status']=='confirmed'}
watched=set(s)|set(active)
maps={}
evidence=[]
for key,p in siblings.items():
    text=p.section_bytes('AUTO')
    base=p.image_base+p.section('AUTO').rva
    rel=sorted(p.reloc_sites())
    maps[key]=m=collections.defaultdict(list)
    for a,z in records.items():
        if f[a]['kind'] not in ('asm','function'):continue
        size=f[a]['size']
        sites=[q for i in z for q in i[4] if q+4<=a+size]
        if not any(targets[q] in watched for q in sites) and a not in s:continue
        raw=img.read_va(a,size)
        mask=bytearray(size)
        for q in sites:mask[q-a:q-a+4]=b'1111'
        for v,op,notes,dst,hl in z:
            j=v-a
            if dst and raw[j] in (232,233) and j+5<=size:mask[j+1:j+5]=b'1111'
        chunks=[(k.start(),raw[k.start():k.end()]) for k in re.finditer(b'\x00+',mask)]
        off,sig=max(chunks,key=lambda t:len(t[1]))
        if len(sig)<6 or size-mask.count(49)<20:continue
        k=text.find(sig)
        if k<off or text.find(sig,k+1)>=0:continue
        start=k-off
        if not all(text[start+j:start+j+len(c)]==c for j,c in chunks):continue
        dest=base+start
        delta=dest-a
        if rel[bisect_left(rel,dest):bisect_left(rel,dest+size)]!=[q+delta for q in sites]:continue
        if a in s:evidence.append(dict(symbol=s[a],primary=hx(a),reader=hx(a),site='',image=key,other_reader=hx(dest),other_site='',other_target=hx(dest),size=size,sig=len(sig)))
        for q in sites:
            x=targets[q]
            if x not in watched:continue
            y=p.u32_va(q+delta)
            m[x].append((y,a,q))
            evidence.append(dict(symbol=nm(x),primary=hx(x),reader=hx(a),site=hx(q),image=key,other_reader=hx(dest),other_site=hx(q+delta),other_target=hx(y),size=size,sig=len(sig)))
write('siblings.csv',evidence)
def unique(x):
    return all(len({y for y,a,q in m[x]})==1 for m in maps.values())
anchors=[]
for x,n in sorted(s.items()):
    if db[n]['kind']!='data' or not unique(x):continue
    def good(v):
        return abs(v-x)<=256 and unique(v) and all(m[x][0][0]-m[v][0][0]==x-v for m in maps.values())
    prev=max((v for v in active if v<x and good(v)),default=None)
    post=min((v for v in active if v>x and good(v)),default=None)
    def fmt(v):return (active[v]+' '+hx(v)+'%+d'%(x-v)) if v else ''
    anchors.append(dict(symbol=n,va=hx(x),left=fmt(prev),right=fmt(post),**{k:hx(m[x][0][0]) for k,m in maps.items()}))
write('anchors.csv',anchors)
print(len(evidence),len(anchors),sum(bool(r['left'] and r['right']) for r in anchors))
print(' '.join(r['symbol'] for r in anchors if r['left'] and r['right']))
