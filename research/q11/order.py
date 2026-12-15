"""Pair each debugger observation with a plain compile, even on disagreements."""
from arenas import *
class Order(Arena):
    def __init__(self):
        super().__init__()
        self.points=(0x5f309,0x43a57,0x7db1c,0x7db24)
def sweep(ns):
    out=[]
    for n in ns:
        z=observe(Order,n,'alcmd',require_equal=False)
        out.append(dict(meta=z.meta,pages=z.pages,stream=z.stream))
        save(B/'order.json',out)
        if len(out)%20==0:print(len(out),flush=True)
def write(rows):
    a=[]
    for r in rows:
        meta=r['meta']
        b,c=r['pages'][:2]
        a.append(dict(n=meta['cwd'],first=b[0],second=c[0],second_lower=int(c[0],16)<int(b[0],16),request=c[1],
                     buffer2=r['stream'][1],buffer3=r['stream'][2],text=meta['text'],plain=meta.get('control_text',meta['text']),omf_equal=meta['omf_control']))
    with (R/'order.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,a[0]);w.writeheader();w.writerows(a)
if __name__=='__main__':
    probes=[47,49,53,60,61,75,77,78,84,86,87,88,92,99]
    ns=([54]*26+[42]*8+[47]*5+[77]*5+[80]*5 + list(range(31,101))+
        [42]*11+probes*2+[55,76,81]+[42]*28+probes*3)
    sweep(ns)
    write(json.loads((B/'order.json').read_text()))
