"""Export Watcom's actual three sort inputs to the diagnostic replay. Full TUs use today's headers."""
from survey import *
def export(n):
    body=next(b for k,b in cases() if k==n)
    p=Problem(prepare(body,n))
    m=p.m
    w=whatif
    def read(lst):return [w.K(k) for k in lst]
    old=read(p.r['rough_sorted'][0])
    new=read(p.r['rough'][1])
    add=[k for k in new if k not in old]
    removed=set(old)-set(new)
    assert new==add+[k for k in old if k not in removed]
    assert len(p.role)==51, len(p.role)
    assert len(m.sav)==3
    with open(D/(n+'.in'),'w') as f:
        print(len(m.in0),len(add),len(p.late),file=f)
        for k in m.in0+add+p.late:
            iv=m.intervals.get(k[0],(0,0)) if k in m.after else (0,0)
            h=p.role.get(k,'x'+str(k[0]))
            z=w.HOME.get(h,0)
            print(k[0],k[1],k[2],*[x.get(k) or 0 for x in m.sav],int(k in removed),
                  int(k in m.after),*iv,int(bool(m.rflags[0].get(k,0)&256)), -z,
                  20-m.after[k] if k in m.after else 0,h,file=f)
if __name__=='__main__':
    for n in sys.argv[1:]: export(n)
