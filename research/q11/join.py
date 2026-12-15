"""Connect allocation, alias initialization and CheckMul in the same process."""
from observe import *
class Join(Heap):
    def __init__(self):
        super().__init__()
        self.points=(0x45aec,0x47ff7,0x7db1c,0x7db24)
        self.init={}
        self.calls=[]
    def hit(self,c):
        pc=c.Eip-self.base
        if pc==0x45aec:
            super().hit(c)
        elif pc==0x47ff7:
            self.init[c.Eax]=len(self.rows)
        elif pc==0x7db1c:
            c.Dr0=0
            a=c.Ebx
            op=self.u(c.Edx+0x4c)
            self.calls.append(dict(temp=hex(a),cls=self.u(a+4)&255,alias=hex(self.u(a+28)),low=self.u(a+28)&255,
                op=hex(op),real_type=self.u(op+28)&255,factor=self.u(op+16),check=False,
                allocs_at_init=self.init.get(a),allocation=[(i,r) for i,r in enumerate(self.rows) if r['a']==a]))
        else:
            self.calls[-1]['check']=True
def run():
    out=[]
    for n in (37,40,41,42,43,77,78,83,84,100):
        z=observe(Join,n)
        t=z.calls[2]
        assert t['temp']==t['alias'] and t['factor']==12 and t['check']==(t['low']==0)
        assert t['allocs_at_init']>t['allocation'][-1][0]
        grow=[(i,r) for i,r in enumerate(z.rows[:24]) if r['caller']=='0x4bca1']
        path=[(i,r) for i,r in enumerate(z.rows) if r.get('path')==str(cwd(n)/setup) and r['caller']=='0x3abb5']
        print(n,len(z.rows),[(i,r['size']) for i,r in grow],t,flush=True)
        out.append(dict(n=n,count=len(z.rows),grow=grow,path=path,vertex=t,text=z.meta['text'],control=z.meta['omf_control']))
    save(R/'join.json',out)

class Early(Heap):
    def hit(self,c):
        if c.Eip-self.base==0x46cce:
            c.Dr0=c.Dr1=c.Dr2=c.Dr3=0
        else:super().hit(c)
def alheap(fresh):
    out=[]
    for n in (42,47,52,53):
        if fresh:save(B/f'alheap{n}.json',observe(Early,n,'alcmd').rows)
        a=json.loads((B/f'alheap{n}.json').read_text())
        if n==42:base=a
        sig=lambda rows:sha(json.dumps([(r['caller'],r['size'],r['a']-a[0]['a']) for r in rows]).encode())
        def changes(l,r):return (l['size'],l['caller'])!=(r['size'],r['caller'])
        changed=[i for i,(l,r) in enumerate(zip(base,a)) if changes(l,r)]
        path=[(i,r) for i,r in enumerate(a) if r.get('path')==str(cwd(n)/alcmd) and r['caller'] in ('0x5bc73','0x3abb5')]
        buf=[(i,r) for i,r in enumerate(a) if r['caller']=='0x43a57']
        print(n,len(a),changed[:4],flush=True)
        out.append(dict(n=n,count=len(a),prefix_n=137,prefix_hash=sig(a[:137]),path=path,streams=buf,changed_vs_42=changed))
    save(R/'alheap.json',out)
if __name__=='__main__':
    run()
    alheap(True)

