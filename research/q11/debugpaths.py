from observe import *
class D2(wt.watch('reg',None)):
    def __init__(self):
        super().__init__()
        self.points=(0x43a57,0x3abb5,0x5bc73,0x7db1c)
        self.buf=[]
    def hit(self,c):
        pc=c.Eip-self.base
        if pc==0x43a57:
            self.buf.append(c.Eax)
            if len(self.buf)==2:self.raw=self.read(self.buf[0],8192)
        elif pc==0x7db1c:
            c.Dr0=c.Dr1=c.Dr2=c.Dr3=0
        elif pc==0x5bc73:
            self.rows.append([hex(pc),hex(c.Eax),c.Ebx+8,self.read(c.Esi,c.Ebx).split(b'\0')[0].decode('ascii','replace')])
        elif pc==0x3abb5:
            self.rows.append([hex(pc),hex(c.Eax),c.Edi+8,self.read(c.Esi,c.Edi).decode('ascii','replace')])
def run(ns,dest):
    a=[]
    for n in ns:
        z=observe(D2,n,'alcmd',require_equal=False)
        paths=[r for r in z.rows if r[3].endswith('tr_alcmd.c')]
        r=dict(n=n,b1=hex(z.buf[0]),b2=hex(z.buf[1]),delta=z.buf[1]-z.buf[0],pages=len(z.buf),
               text=z.meta['text'],control=z.meta.get('control_text',z.meta['text']),omf_equal=z.meta['omf_control'],
               debug_path=paths[0][3],debug_size=paths[0][2],debug_a=paths[0][1],other_size=paths[-1][2],other_a=paths[-1][1])
        a.append(r)
        (B/f"debug{n}_{r['text'][:7]}_{len(r['b1'])}").write_bytes(z.raw)
        print(n,r['b1'],r['delta'],r['text'][:7],r['control'][:7],flush=True)
        with (R/dest).open('w',newline='') as f:
            w=csv.DictWriter(f,a[0]);w.writeheader();w.writerows(a)
if __name__=='__main__':run([int(t) for t in sys.argv[2:]],sys.argv[1])
