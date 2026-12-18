"""Cross-check census, tables, samples and local Glide provider. No loading the DLL."""
from census import *
def contributions():
    for t,e in T.items():
        for k,r in e.get('data',{}).items():
            a,n=num(r['va']),r['size']
            shifts=Counter(y-x for x,ys in pairs.items() if a<=x<a+n for y in ys)
            base=status=''
            if len(shifts)>1:status='split'
            elif not shifts:status='no anchor'
            else:
                v=a+next(iter(shifts))
                base=hx(v)
                if k=='_BSS':status='projected only'
                else:
                    ab=absfields(d,a,a+n)
                    fb=absfields(f,v,v+n)
                    x,y=bytearray(d.read_va(a,n)),bytearray(f.read_va(v,n))
                    for j in ab:x[j:j+4]=y[j:j+4]=bytes(4)
                    status='masked equal' if ab==fb and x==y else 'changed'
            yield dict(tu=t,segment=k,mdkd3d=hx(a),bytes=n,mdk3dfx=base,distinct_anchors=sum(shifts.values()),result=status)
def run():
    data=list(contributions())
    write('contributions.csv',data)
    for k in ('_DATA','CONST','_BSS'):
        s=[r for r in data if r['segment']==k]
        print(k,totals(s),{x:totals([r for r in s if r['result']==x]) for x in set(r['result'] for r in s)})
    rec=next(r for r in json.load(open('config/asset_hashes.json')) if r['path']=='assets/gog/glide2x.dll')
    blob=Path(rec['path']).read_bytes()
    assert hashlib.sha256(blob).hexdigest()==rec['sha256']
    exports={n for n,_,_ in pe.PE(blob).exports()}
    glide={n for dll,n,v in f.imports() if dll.lower()=='glide2x.dll'}
    assert len(glide)==34 and glide<=exports
    assert len(f.thunk)==len(f.imports())==138
    assert f.read_va(0x4028bd,1)==b'\xb8' and dest(f,0x4028be,True)==0x474500
    assert set(gh)-Z.keys()=={0x479a38}
    rr=rows(out/'functions.csv')
    s=json.load(open(out/'summary.json'))
    assert [num(r['va']) for r in rr]==sorted(Z)
    gaps=[]
    prev=lo
    for r in rr:
        v=num(r['va'])
        assert prev<=v and num(r['end'])==E[v]==v+int(r['bytes'])
        if v>prev:gaps.append((prev,v))
        prev=E[v]
    gaps.append((prev,lo+len(f.text)))
    assert sum(h-l for l,h in gaps)==s['auto_unassigned']
    g=[r for r in rr if r['class']]
    for r in g:r['bytes']=int(r['bytes'])
    assert summary(g)==s['game']
    for r in rows(out/'fields.csv'):
        if r['status']!='AUTO prefix':continue
        x,y,v=map(num,(r['mdkd3d'],r['mdk3dfx'],r['va']))
        assert (x in d.reloc_sites())==(y in f.reloc_sites())
        if x in d.reloc_sites():assert d.u32_va(x)-Z[v]==f.u32_va(y)-v
        else:assert d.u32_va(x)==f.u32_va(y)
    assert all(r['fx_only_role'] for r in g if r['class']=='3DFX-ONLY')
    for v in frames:
        last=list(ix.md.disasm_lite(raw(v,E[v]),v))[-1]
        assert last[0]+last[1]==E[v] and last[2] in ('ret','jmp','lea','nop','mov')
        assert v not in gh or max(h for l,h in gh[v])<E[v]
    write('gaps.csv',[dict(va=hx(a),end=hx(b),bytes=b-a,all_zero=int(not any(raw(a,b))),
                          highlow=len(absfields(f,a,b))) for a,b in gaps])
    assert set(n for r in g for n in r['glide'].split())==glide
    assert len({r['mdkd3d'] for r in g if r['mdkd3d']})+len(rows(out/'d3d_absent.csv'))==len(games)
    assert all(r['class']=='IDENTICAL' for r in g if r['kind']=='asm')
    for t in rows(out/'tus.csv'):
        subg=[r for r in g if r['tu']==t['tu']]
        for k,values in summary(subg).items():
            assert [int(t[k+'_count']),int(t[k+'_bytes'])]==values
    for v,a in sorted(Z.items()):
        if group(v)=='runtime':
            ab=absfields(d,a,num(D[a]['end']))
            off=ab+relfields(d,a,num(D[a]['end']))
            if a==0x47d646:off.append(4) # external JNE rel32 in fflush
            assert ab==absfields(f,v,E[v])
            assert masked(f,v,E[v],off)==masked(d,a,num(D[a]['end']),off)
    for k in ['STRICT','RELOC_NORMALIZED']:
        sample=[r for r in rows(out/'sample.csv') if r['status']==k]
        print(k,len(sample),*[sum(int(r[col]) for r in sample) for col in ['functions','bytes','fixups']])
    print('validated',len(rr),'entries',len(glide),'imports against nGlide exports')
if __name__=='__main__':run()

