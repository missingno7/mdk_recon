import sys,json,csv
from pathlib import Path
sys.path.insert(0,'tools')
import gate,cc
cc.install(cc.profile()['install'])
dest=Path("research/bind2")
def probe(src):
    m=gate.compile_checked(src,'src/main/gamevars.c',None)[0]
    return next((s.size,s.align) for s in m.segments if s and s.name=='_BSS'),sorted((x,n[1:]) for n,i,x,l in m.publics if m.segments[i].name=='_BSS')

if __name__=='__main__':
    import pe,collections
    rows=list(csv.DictReader(open('research/data1/gamevars.csv')))
    refs={}
    for n in ('mdkd3d','mdk95','mdk3dfx'):
        img=pe.load(n)
        d=refs[n]=collections.defaultdict(list)
        for a in sorted(img.reloc_sites()): d[img.u32_va(a)].append(a)
    seg,layout=probe(dest/'gamevars.c')
    assert seg==(0x574413-0x501474,5)
    assert [n for x,n in layout]==[r['name'] for r in rows]
    out=[]
    for i,((x,n),r) in enumerate(zip(layout,rows)):
        end=layout[i+1][0] if i+1<len(rows) else seg[0]
        width=end-x
        assert width==int(r['typed_bytes'])
        assert x+0x501474==int(r['mdkd3d'],16)
        obj=dict(name=n,offset=hex(x),width=width)
        for tag,d in refs.items():
            va=int(r[tag],16)
            assert va==int(rows[0][tag],16)+x-(12 if tag!='mdkd3d' and n in ('quit_game','player') else 0)
            obj[tag]=dict(va=hex(va),direct=len(d[va]),first=[hex(a) for a in d[va][:4]])
        out.append(obj)
        print('%06x %8d %-21s'%(x+0x501474,width,n),*(obj[k]['direct'] for k in refs))
    (dest/'pools.json').write_text(json.dumps(out,indent=1))
    # A full-block control without the early tun declaration.
    path=Path('build/bind2/control.c')
    path.write_text((dest/'gamevars.c').read_text().replace('extern struct tun stream;', ''))
    control,order=probe(path)
    assert control==seg and order!=layout
    print('Without forward declaration:',order[:4])
