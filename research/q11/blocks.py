"""Replay the A/R/W mechanism of research/align on the current accepted tr_alcmd."""
from observe import *
from collections import Counter
class Block(wt.watch('reg',None)):
    def __init__(self):
        super().__init__()
        self.points=(0x46cce,0x46ee0,0x73491,0x63489)
        self.active={}; self.donor={}; self.emits={}; self.stats=Counter()
    def hit(self,c):
        event='ARWP'[self.points.index(c.Eip-self.base)]
        self.stats[event]+=1
        a=c.Eax
        if event=='A':
            o,cp=self.donor.get(a+0xb8,(None,[]))
            v=self.u(a+0xb8)
            self.active[a]=dict(ordinal=self.stats[event],block=hex(a),label=c.Ecx,old=hex(v),donor=o,copy=cp)
            self.stats['neg']+=v==4294967295
            self.stats['unexpected']+=(o is None)==(v==4294967295)
            for i in [*range(0,0x68,4),0xa8,0xb0,0xc4,0xc8,0xcc,0xd4,0xdc,0xe8]:
                self.donor.pop(a+i,None)
        elif event=='R':
            b=self.u(self.base+0x9ecc8)
            self.active[a]=self.active.pop(b)
            for i in range(0,0xec,4):
                if b+i in self.donor:
                    obj,path=self.donor[b+i]
                    self.donor[a+i]=(obj,path+[(hex(b),hex(a),hex(i))])
                else:self.donor.pop(a+i,None)
        elif event=='W':
            obj=self.active[a]
            obj.update(write=hex(a),index=self.stats['W'])
            self.donor[a+0xb4]=(obj,[])
            self.emits[obj['label']]=obj
        else:
            label=self.u(c.Ecx+8)
            mask=self.u(c.Ecx)&255
            obj=self.emits.pop(label,None)
            if obj:
                self.stats['paired']+=1
                obj.update(pc=hex(a))
                self.stats['mask_diff']+=(obj['old']=='0xffffffff')!=(mask!=0)
            if mask or (obj and obj['old']=='0xffffffff'):
                self.rows.append((a,mask,obj))
def replay(n):
    z=observe(Block,n,'alcmd')
    code=text(compare.object_module(z.out))
    rows=[]
    for a,mask,o in z.rows:
        pad=-a&mask
        r=dict(pc=hex(a),mask=mask,pad=pad,emitted=code[a:a+pad].hex())
        if o:
            r.update({k:v for k,v in o.items() if k not in ('donor','label')})
            if o['donor']:r['donor']={k:v for k,v in o['donor'].items() if k in ('ordinal','pc','write','index')}
        rows.append(r)
    print(n,z.stats,len(rows),[(r['pc'],r['pad']) for r in rows][:24],flush=True)
    save(R/f'blocks{n}.json',dict(meta=z.meta,counts=z.stats,rows=rows))
if __name__=='__main__':
    for s in sys.argv[1:]:replay(int(s))
