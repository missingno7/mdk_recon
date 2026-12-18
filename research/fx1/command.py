"""Test the large dispatch TU unchanged against both compiler profiles."""
from sample import *
def run():
    t='src/main/tr_alcmd.c'
    vs=sorted(v for v in game if unit(v)=='main/tr_alcmd')
    assert all(E[v]==w for v,w in zip(vs,vs[1:]))
    start,stop=vs[0],E[vs[-1]]
    rr=[]
    for profile in ('base-d2','base'):
        objs={}
        m,stamp=gate.compile_checked(Path(t),t,profile,objects=objs)
        (tmp/('cmd-'+profile+'.obj')).write_bytes(objs[t][1])
        i,= [i for i,s in enumerate(m.segments) if s and s.name=='_TEXT']
        text=m.segments[i]
        pubs={n:o for n,s,o,_ in m.publics if s==i}
        print(profile,text.size,stop-start,len(pubs),len(vs))
        for v in vs:
            name=src[Z[v]][1]
            a=pubs[name]
            b=min([j for j in pubs.values() if j>a]+[text.size])
            rel=[q for q in m.fixups if q.seg==i and a<=q.off<b]
            assert all(q.size()==4 for q in rel)
            fixed=bytearray(text.data[a:b])
            for q in rel:fixed[q.off-a:q.off-a+4]=bytes(4)
            expected=masked(f,v,E[v],[q.off-a for q in rel if q.off-a+4<=E[v]-v])
            match=fixed==expected and sorted(q.off-a for q in rel if not q.self_rel)==absfields(f,v,E[v])
            rr.append(dict(profile=profile,va=hx(v),name=name,bytes=E[v]-v,compiled=b-a,fixups=len(rel),
                           result='RELOC_NORMALIZED' if match else 'UNRESOLVED'))
            if not match:print(name,b-a,E[v]-v,sum(x!=y for x,y in zip(fixed,expected)))
    write('command.csv',rr)
if __name__=='__main__':run()
