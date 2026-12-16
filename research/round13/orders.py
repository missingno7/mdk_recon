"""variants of the variable set x random declaration orders"""
import sys,random,time,re; sys.path.insert(0,'tools'); from permute_edits import bounds
import bsearch as B
from multiprocessing import Pool
def rd(p): return open(p,encoding='latin1',newline='').read().replace('\r\n','\n')
SPEC=None
def init(s): B.start(s)
def run(vs):
    try: r=B.compile_batch([b for _,b in vs])
    except Exception as e: return []
    return [(r[i][2],r[i][3],vs[i][0],vs[i][1],r[i][0]) for i in r]
def go(spec,bodies,secs=90,jobs=8,per=100):
    """bodies: {label: (list of declaration lines, rest of the body after the brace)}"""
    rng=random.Random(5); t0=time.time(); R=[]; best={}; objs=set(); n=0
    def batch():
        out=[]
        for _ in range(per):
            k=rng.choice(list(bodies)); d,rest=bodies[k]; d=list(d); rng.shuffle(d); out.append((k,'{\n'+''.join(f'    {x};\n' for x in d)+rest))
        return out
    with Pool(jobs,init,(spec,)) as p:
        while time.time()-t0<secs:
            for rs in p.imap_unordered(run,[batch() for _ in range(jobs*4)]):
                for s,nb,k,b,o in rs:
                    n+=1; objs.add(o)
                    if k not in best or s<best[k][0]: best[k]=(s,nb,b)
            if any(v[0]==0 for v in best.values()): break
    print(n,'variants',len(objs),'objects',int(time.time()-t0),'s')
    for k,v in sorted(best.items(),key=lambda x:x[1][0]): print(f'  {v[0]:5d} {v[1]:4d} {k}')
    k,v=min(best.items(),key=lambda x:x[1][0]); return k,v
