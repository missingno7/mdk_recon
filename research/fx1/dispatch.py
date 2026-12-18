"""Cross-image branch/table control on tcmd_alien, ignoring alignment only for this test."""
from census import *
def decode(img,a,b):
    tables={}
    targets=[]
    for p in sub(img.sites,a,b):
        if p-4 not in img.reloc_sites() and p+4 in img.reloc_sites() and a<=img.u32_va(p)<b:
            q=p
            while q in img.reloc_sites() and a<=img.u32_va(q)<b:
                targets.append(img.u32_va(q))
                q+=4
            tables[p]=q
    assert len(tables)==6
    edges=[]
    index={}
    ops=[]
    pad=0
    z=masked(img,a,b,absfields(img,a,b))
    for l,h in zip([a]+list(tables.values()),list(tables)+[b]):
        for p,n,m,o in ix.md.disasm_lite(img.text[l-lo:h-lo],l):
            index[p]=len(ops)
            op=z[p-a:p-a+n]
            if op.hex() in ('90','8bc0','8d4000'):
                pad+=n
                continue
            if (m.startswith('j') or m=='call') and o.startswith('0x'):
                edges.append((len(ops),m,num(o)))
                op=m
            ops.append(op)
        assert p+n==h
    return ops,[(i,m,index[k] if k in index else M[k] if img==d else k) for i,m,k in edges], [index[k] for k in targets],pad
def run():
    a=0x440bc8
    v=M[a]
    x,c,s,p=decode(d,a,num(D[a]['end']))
    y,t,r,q=decode(f,v,E[v])
    print('ops',len(x),len(y),x==y,'edges',len(c),len(t),c==t,'switch',len(s),s==r,'padding',p,q)
    assert x==y and c==t and s==r
    rr=[]
    for i,(l,h) in enumerate(zip(sub(d.sites,a,num(D[a]['end'])),sub(f.sites,v,E[v]),strict=True)):
        k=d.u32_va(l)
        w=f.u32_va(h)
        if k<0x490000:continue
        status='corroborated' if w in pairs.get(k,{}) else 'conflict' if k in pairs or w in inv else 'new'
        rr.append(dict(site=hx(h),d3d_site=hx(l),mdkd3d=hx(k),mdk3dfx=hx(w),status=status))
    print(Counter(r['status'] for r in rr))
    print([r for r in rr if r['status']=='conflict'][:5])
    write('dispatch.csv',rr)
if __name__=='__main__':run()
