"""Read locked images, derive comparison fields and placement anchors."""
from collections import defaultdict, Counter
from pathlib import Path
import csv, json, re, sys, bisect, struct
sys.path.insert(0,'tools')
import pe, xref, funcmap
from funcmap import hx
out=Path('research/fx1')
tmp=Path('build/fx1')
def rows(p):
    with open(p,encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))
def write(name,data):
    with (out/name).open('w',encoding='utf8',newline='') as h:
        w=csv.DictWriter(h,data[0],lineterminator='\n')
        w.writeheader()
        w.writerows(data)
def num(x):return int(x,16)
ix=xref.Index()
D=ix.funcs
d=ix.img
f=pe.load('mdk3dfx')
T=json.load(open('recovery.json'))['tus']
tum={num(r['va']):r for r in rows('research/tumap/functions.csv')}
src={num(r['va']):(t,n) for t,e in T.items() for n,r in e['functions'].items()}
def tu(a):return src[a][0] if a in src else tum.get(a,{}).get('tu_name','mve_setup')
lo=0x401000
for img in (d,f):
    img.text=img.section_bytes('AUTO')
    img.sites=sorted(img.reloc_sites())
    img.iat={v:dll.lower()+'!'+n for dll,n,v in img.imports()}
    img.thunk={v-2:img.iat[img.u32_va(v)] for v in img.sites if lo<=v<lo+len(img.text)
               and img.text[v-lo-2:v-lo]==b'\xff\x25' and img.u32_va(v) in img.iat}
def sub(z,a,b):return z[bisect.bisect_left(z,a):bisect.bisect_left(z,b)]
def absfields(img,a,b):return [v-a for v in sub(img.sites,a,b)]
def relfields(img,a,b):
    rel=[]
    for l,h in ix.spans[a] if img==d else [(a,b)]:
        for v,n,m,op in ix.md.disasm_lite(img.text[l-lo:h-lo],l):
            if n==5 and m in ('jmp','call') and op.startswith('0x') and not a<=num(op)<b:
                rel.append(v+1-a)
    return rel
def masked(img,a,b,offs):
    z=bytearray(img.text[a-lo:b-lo])
    for j in offs:z[j:j+4]=bytes(4)
    return bytes(z)
def dest(img,v,relative):
    return img.u32_va(v) if not relative else (v+4+img.u32_va(v))&0xffffffff
def modules(img):
    h=json.load(open(tmp/(img.name+'.json')))
    end=0
    z={}
    for r in sorted(h,key=lambda r:(r['va'],-r['size'])):
        v=r['va']
        if v>=end:z[v]=r
        end=max(end,v+r['size'])
    return z
def runtime():
    # Project offsets only within a matching archive interval.
    x,y=modules(d),modules(f)
    def key(r):return r['module'],r['size']
    m={}
    for a,r in x.items():
        vs=[v for v,s in y.items() if key(s)==key(r)]
        if len(vs)>1:
            # Distinguish the two pairs of wrappers by their callee module.
            def callees(img,t,v):
                return [img.iat.get(img.u32_va(j)) for j in sub(img.sites,v,v+r['size'])]+[key(s) for j in range(v,v+r['size']-4)
                    if img.text[j-lo]==232 for w,s in t.items() if w<=dest(img,j+1,True)<w+s['size']]
            if callees(d,x,a):
                vs=[v for v in vs if callees(d,x,a)==callees(f,y,v)]
        if len(vs)!=1:print('ambiguous',hx(a),vs);continue
        for b in D:
            if a<=b<a+r['size'] and D[b]['kind']=='runtime-library':m[b]=vs[0]+b-a
    m[0x48420e]=0x47f5be
    return m
games=[a for a,r in D.items() if r['kind'] in ('asm','function')]
fields={}
patterns={}
for a in games:
    b=num(D[a]['end'])
    ab,rel=absfields(d,a,b),relfields(d,a,b)
    fields[a]=ab,rel
    patterns[a]=masked(d,a,b,ab+rel)
def exact(a,v):
    b=v+D[a]['size']
    ab,rel=fields[a]
    return absfields(f,v,b)==ab and patterns[a]==masked(f,v,b,ab+rel)
def anchors():
    m={a:num(tum[a]['mdk3dfx']) for a in games if a<0x4793c0 and tum[a]['mdk3dfx']}
    assert all(exact(a,v) for a,v in m.items())
    for a in games:
        if a>=0x485b80:
            assert exact(a,a-0x4c50),hx(a)
            m[a]=a-0x4c50
    # Propagate within short gaps where the new extent agrees in full.
    for _ in range(10):
        for it in (games,reversed(games)):
            prev=None
            for a in it:
                if a in m:prev=a
                elif prev and abs(a-prev)<20000 and exact(a,v:=m[prev]+a-prev) and all(
                    v+D[a]['size']<=w or w+D[k]['size']<=v for k,w in m.items()):
                    m[a]=v
                else:prev=None
    return m
if __name__=='__main__':
    m=anchors()
    print(len(m),len(runtime()),len(f.thunk))
    for a in games:
        if a not in m:print(hx(a),tu(a),D[a]['size'],src.get(a,('',''))[1])


