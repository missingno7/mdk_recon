from observe import *
class Arena(wt.watch('reg',None)):
    def __init__(self):
        super().__init__()
        self.points=(0x5f309,0x43a57,0x46cce,0x73491)
        self.pages=[];self.stream=[];self.nr=self.nw=0
    def hit(self,c):
        pc=c.Eip-self.base
        if pc==0x5f309:self.pages.append((hex(c.Eax),c.Ebx,self.nr))
        elif pc==0x43a57:self.stream.append(hex(c.Eax))
        elif pc==0x46cce:
            self.nr+=1
            if self.nr in (494,501,503,504,505,596,598,2559,2751):
                self.rows.append(['a',self.nr,hex(c.Eax),hex(self.u(c.Eax+0xb8))])
            if self.nr==600:c.Dr2=c.Dr3=0
        elif pc==0x73491:
            self.nw+=1
            if self.nw in (494,596):self.rows.append(['w',self.nw,hex(c.Eax)])
def go(n,count):
    rows=[]
    for i in range(count):
        z=observe(Arena,n,'alcmd',require_equal=False)
        r=dict(meta=z.meta,pages=z.pages,stream=z.stream,blocks=z.rows)
        print(n,z.meta['text'][:7],z.pages[:3],z.rows[-1],flush=True)
        rows.append(r)
        save(B/f'pages{n}.json',rows)
def summary(n):
    rows=json.loads((B/f'pages{n}.json').read_text())
    compact=[]
    for i,r in enumerate(rows):
        p,q,t=r['pages'][:3]
        w,a=r['blocks'][-2:]
        assert (w[:2],a[:2])==(['w',596],['a',598])
        m=r['meta']
        compact.append(dict(run=i,first=p[0],second=q[0],lower=int(q[0],16)<int(p[0],16),
            third=t[0],request=t[1],after_block=t[2],w596=w[2],a598=a[2],old=a[3],
            text=m['text'],plain=m.get('control_text',m['text']),equal=m['omf_control']))
    with (R/f'arena{n}.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,compact[0]);w.writeheader();w.writerows(compact)
if __name__=='__main__':
    n=int(sys.argv[1])
    go(n,int(sys.argv[2]))
    summary(n)
