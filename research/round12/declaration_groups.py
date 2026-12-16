import re,random,time,sys
from multiprocessing import Pool
exec(open('build/p4/w2/t1.py').read().split("print('HEAD'")[0])
L=re.sub(r'^\{[^\n]*\n','{\n',body('build/p4/w2/tfire.c','tfire_gun')); R=L[L.index("    if (!damp_firing"):].replace("            } else {\n                \n","            } else {\n")
INIT={'target':'*target = NULL','score':'score = -1','alien':'*alien','next':'*next','arena':'*arena'}
def parse(i):
    t=body(f'build/p4/w2/tfire/bind{i}.c','tfire_gun'); t=t[:t.index('    if (!damp_firing')]; o=[]
    for l in t.split('\n')[1:]:
        m=re.match(r'\s+(Point3D|alien_data|float|int|arena_struct) (.*);',l)
        if m:
            for v in m[2].split(','): o.append((m[1],re.sub(r'[* ]|=.*','',v)))
    return tuple(o)
def text(o):
    out=[];last=None
    for t,v in o:
        v=INIT.get(v,v)
        if t==last: out[-1]+=', '+v
        else: out.append(f'    {t} {v}'); last=t
    return '{\n'+''.join(x+';\n' for x in out)+R
def groups(o): return 1+sum(o[i][0]!=o[i-1][0] for i in range(1,len(o)))
def init():
    B.start(('src/main/traverse.c','build/p4/w2/tfire.c' if 0 else 'build/p4/w2/cur.c','tfire_gun_',0x41a304))
def test(o):
    try: return o,tuple(B.inplace(text(o))[1:3])==(2088,0)
    except Exception: return o,False
if __name__=='__main__':
    src=rd('src/main/traverse.c'); a,b=bounds(src,'tfire_gun'); open('build/p4/w2/cur.c','w',encoding='latin1',newline='').write(src[:a]+body('build/p4/w2/tfire/bind1.c','tfire_gun')+src[b:])
    S=[parse(i) for i in range(1,7)]; assert all(len(set(s))==len(S[0]) for s in S)
    good={}; seen=set(); t0=time.time(); n=0
    with Pool(10,init) as p:
        for o,k in p.imap_unordered(test,S): good.update({o:groups(o)} if k else {}); seen.add(o)
        print('start',sorted(good.values()),len(S[0]),flush=True)
        while time.time()-t0<600:
            top=sorted(good,key=lambda o:(good[o],random.random()))[:25]; batch=[]
            while len(batch)<60:
                o=list(random.choice(top))
                for _ in range(random.choice((1,1,1,2,2,3))):
                    i=random.randrange(len(o)); x=o.pop(i); js=[j for j in range(len(o)+1) if (j and o[j-1][0]==x[0]) or (j<len(o) and o[j][0]==x[0])] if random.random()<.75 else range(len(o)+1)
                    o.insert(random.choice(list(js) or [i]),x)
                o=tuple(o)
                if o in seen: 
                    if random.random()<.02: break
                    continue
                if groups(o)<=min(good.values())+2: batch.append(o); seen.add(o)
            for o,k in p.imap_unordered(test,batch):
                n+=1
                if k:
                    if groups(o)<min(good.values()): print(int(time.time()-t0),n,groups(o),flush=True)
                    good[o]=groups(o)
    m=min(good.values()); print(n,'tested',len(good),'exact, min groups',m)
    for o in [o for o in good if good[o]==m][:5]: print(text(o)[:text(o).index('    if (!damp')])
    import pickle; pickle.dump(good,open('build/p4/w2/good.pkl','wb'))
