"""Compare intact intervals adjacent to the ordinary C call controls. No replacement or binding."""
from probes import *
def gaps():
    result=[]
    actual=[x for x in table(R/'sites.csv') if x['image']=='mdkd3d']
    for stem in list(jobs)[:-2]:
        d,src,tu,_=paths(stem)
        src=dest(stem,'call')
        if stem=='tr_bull':
            for h in src.parent.glob('*.h'):shutil.copyfile(h,B/h.name)
            shutil.copyfile(src,B/src.name)
            src=B/src.name
        obj=src.with_suffix('.obj')
        rc,log=cc.compile_one(src,obj,as_name=tu[4:])
        if rc:raise RuntimeError(log)
        m=compare.object_module(obj)
        r=load_json(B/f'call/{stem}.json')
        si,= [i for i,t in enumerate(m.segments) if t and compare.code(t)]
        buf=bytes(m.segments[si].data)
        assert buf.hex()==next(t['hex'] for t in r['segments'] if t['name']=='_TEXT')
        for row in r['rows']:
            a=row['va']
            if a not in targets(stem):continue
            sites=sorted((int(x['site'],16)-a,x['kernel']) for x in actual if x['owner']==va(a))
            if not sites:continue
            raw=img.read_va(a,inventory[a]['size'])
            o=row['offset'];e=o+row['size']
            candidate=buf[o:e]
            fix=[f for f in m.fixups if f.seg==si and o<=f.off<e]
            calls=sorted((f.off-o-1,m.externs[f.target[1]][4:-1].replace('normal_dot','dot').replace('plane_dot','dot')) for f in fix
                if f.self_rel and f.target[0]&3==2 and m.externs[f.target[1]].startswith('MAT_'))
            assert [k for _,k in sites]==[k for _,k in calls],(stem,a,sites,calls)
            # Ignore only corresponding complete operand bytes. Require identical positions within each gap.
            primary={(p-a,'abs') for p in img.reloc_sites() if a<=p<a+len(raw)}
            primary.update((v+1-a,'rel')for v,l,i,op in decode(raw,a) if i=='call' and l==5 and raw[v-a]==0xe8)
            fields={(f.off-o,'rel' if f.self_rel else 'abs')for f in fix if f.size()==4}
            left=right=0
            for ix,((stop,k),(finish,_)) in enumerate(zip(sites+[(len(raw),'end')],calls+[(len(candidate),'end')])):
                f1={(t-left,n) for t,n in primary if left<=t<stop}
                f2={(t-right,n) for t,n in fields if right<=t<finish}
                masked={t+j for t,n in f1&f2 for j in range(4)}
                gap1=raw[left:stop];gap2=candidate[right:finish]
                mismatch=[j for j,(x,y) in enumerate(zip(gap1,gap2)) if j not in masked and x!=y]
                result.append(dict(stem=stem,owner=va(a),function=row['name'],index=ix,next=k,
                    start=va(a+left),end=va(a+stop),bytes=len(gap1),candidate_offset=right,candidate_bytes=len(gap2),
                    same_fields=f1==f2,masked_bytes=len(masked),unequal_shared_offsets=len(mismatch),
                    first=va(a+left+mismatch[0]) if mismatch else '',
                    equal_gap=len(gap1)==len(gap2) and f1==f2 and not mismatch,
                    pc_before=ins(decode(gap1,a+left)[-6:]),c_before=ins(decode(gap2,right)[-6:])))
                if k!='end':
                    assert candidate[finish]==0xe8 and raw[stop:stop+seeds[k][1]]==img.read_va(*seeds[k])
                    left=stop+seeds[k][1];right=finish+5
            print(row['name'],[(x['bytes'],x['candidate_bytes'],x['unequal_shared_offsets'],x['equal_gap']) for x in result if x['owner']==va(a)])
    csvwrite(R/'call_gaps.csv',result)
if __name__=='__main__':gaps()
