from census import *
import os
os.environ['MDK_SCRATCH']=str(tmp.resolve())
import cc,gate,objcert,symbols,compare
cc.INFRA=(tmp/'x').resolve()  # same 42-char cwd enforced inside cc.compile_one
samples=['main/strmatch','main/picture_frame','main/fade','share/blit_scale','share/findhit','share/derivs','main/gfx_fade','main/draw_tri']
def compile_tu(unit):
    t='src/'+unit+'.c'
    obj={}
    mod,stamp=gate.compile_checked(Path(t),t,T[t]['profile'],objects=obj)
    for k in ('options','source_sha256','preprocessed_sha256'):assert stamp[k]==T[t][k],(t,k)
    (tmp/(Path(t).stem+'.obj')).write_bytes(obj[t][1])
    return t,mod

def run():
    primary=symbols.bindings(d,D)
    records=[]
    bindings=[]
    for u in samples:
        t='src/'+u+'.c'
        funcs=sorted(v for v in game if unit(v)==u)
        assert all(tags(v)[0]=='IDENTICAL' for v in funcs)
        assert all(E[v]==w for v,w in zip(funcs,funcs[1:]))
        begin,stop=funcs[0],E[funcs[-1]]
        known={**M,**gv}
        const=None
        if u in ('share/derivs','main/gfx_fade'):
            rec=T[t]['data']['CONST']
            sig=d.read_va(num(rec['va'])-16,16+rec['size'])
            assert f.section_bytes('DGROUP').count(sig)==1
            const=0x48b000+f.section_bytes('DGROUP').index(sig)+16
        t,m=compile_tu(u)
        assert {n:begin+k for n,i,k,_ in m.publics if i==1}=={src[Z[v]][1]:v for v in funcs}
        assert m.segments[1].size==stop-begin
        text=bytes(m.segments[1].data)
        rel=[q for q in m.fixups if q.seg==1]
        assert all(q.size()==4 for q in rel)
        assert sorted(q.off for q in rel if not q.self_rel)==absfields(f,begin,stop)
        fixed=bytearray(text)
        for q in rel:fixed[q.off:q.off+4]=bytes(4)
        assert fixed==masked(f,begin,stop,[q.off for q in rel])
        status='RELOC_NORMALIZED'
        notes={'share/blit_scale':'palette_remap base not independently bound',
               'share/findhit':'private _verts BSS unbound',
               'main/draw_tri':'private BSS, duplicate CONST pattern'}
        if u not in notes:
            bases={1:begin}
            if const:bases[2]=const
            db=symbols.Bindings()
            for q in rel:
                name=m.target_name(q)
                if name in primary and primary[name] in known:
                    assert primary.status[name] in ('matched','confirmed','lib')
                    db[name]=known[primary[name]]
                    db.status[name]=primary.status[name]
            contents,sites=objcert.relocate(m,bases,db,f,t)
            for i,b in bases.items():
                objcert.extent(f,b,b+len(contents[i]),contents[i],sites[i])
            for v in funcs:
                objcert.extent(f,v,E[v],contents[1][v-begin:E[v]-begin],[s for s in sites[1] if v<=s<E[v]])
            for q in rel:
                k=q.off
                y=int.from_bytes(contents[1][k:k+4],'little')
                if q.self_rel:y=(begin+k+4+y)&0xffffffff
                bindings.append(dict(tu=t,site=hx(begin+k),symbol=m.target_name(q),target=hx(y),kind='rel32' if q.self_rel else 'HIGHLOW'))
            if rel:
                broken=bytearray(contents[1])
                broken[rel[0].off]^=1
                try:objcert.extent(f,begin,stop,broken,sites[1])
                except objcert.Unresolved:pass
                else:raise AssertionError('wrong relocation survived')
            status='STRICT'
        records.append(dict(tu=t,profile=T[t]['profile'],start=hx(begin),end=hx(stop),functions=len(funcs),
            bytes=stop-begin,fixups=len(rel),highlow=sum(not q.self_rel for q in rel),status=status,limit=notes.get(u,'')))
        print(records[-1])
    write('sample.csv',records)
    write('sample_targets.csv',bindings)
if __name__=='__main__':run()
