"""Fewest declaration groups that stay exact. tidy.py TU FILE PUBLIC VA BODIES.json SECONDS OUT   (BODIES: list of exact bodies that start with single declarations)
The order of declarations counts across types, so a search leaves them scattered. This moves variables next to others of their type and keeps exact results only."""
import sys,json,re,random,time; sys.path.insert(0,'tools')
import bsearch as B
from multiprocessing import Pool
DEC=re.compile(r'    ([A-Za-z_]\w*(?: \w+)*?) (\**\w+(?:\[[^\]]*\])*(?: = [^;,]*)?);$')
def split(body):
    L=body.split('\n'); o=[]; i=1
    while i<len(L) and (m:=DEC.match(L[i])) and m[1] not in('return','goto'): o.append((m[1],m[2])); i+=1
    return tuple(o),'\n'.join(L[i:])
def text(o,rest):
    out=[]
    for t,v in o:
        if out and out[-1][0]==t: out[-1][1].append(v)
        else: out.append((t,[v]))
    return '{\n'+''.join(f'    {t} {", ".join(v)};\n' for t,v in out)+'\n'+rest.lstrip('\n')
def groups(o): return 1+sum(o[i][0]!=o[i-1][0] for i in range(1,len(o)))
def init(s): B.start(s)
def test(a):
    r=B.compile_batch([text(o,x) for o,x in a]); return [(a[i],r[i][2]==0) for i in r]
if __name__=='__main__':
    tu,f,pub,va,js,secs,out=sys.argv[1:8]; S=[split(b) for b in json.load(open(js))]; rng=random.Random(3); good={}; seen=set(); t0=time.time(); n=0
    with Pool(10,init,((tu,f,pub,int(va,16)),)) as p:
        for r in p.map(test,[[s] for s in S]):
            for s,k in r:
                if k: good[s]=groups(s[0])
        print('start',len(S),'exact',sorted(good.values())[:8],flush=True); low=min(good.values())
        while time.time()-t0<float(secs):
            top=sorted(good,key=lambda s:(good[s],rng.random()))[:40]; jobs=[]; tries=0
            while sum(map(len,jobs))<800 and tries<20000:
                tries+=1; o,x=rng.choice(top); o=list(o)
                for _ in range(rng.choice((1,1,2,2,3,4))):
                    v=o.pop(rng.randrange(len(o))); js_=[j for j in range(len(o)+1) if (j and o[j-1][0]==v[0]) or (j<len(o) and o[j][0]==v[0])]
                    o.insert(rng.choice(js_) if js_ and rng.random()<.8 else rng.randrange(len(o)+1),v)
                s=(tuple(o),x)
                if s in seen or groups(s[0])>low+2: continue
                seen.add(s)
                if not jobs or len(jobs[-1])>=40: jobs.append([])
                jobs[-1].append(s)
            if not jobs: break
            for r in p.imap_unordered(test,jobs):
                for s,k in r:
                    n+=1
                    if k: good[s]=groups(s[0]); low=min(low,good[s])
    print(n,'tested',len(good),'exact, fewest groups',low)
    b=[text(*s) for s in good if good[s]==low]; json.dump(b,open(out,'w')); 
    for x in b[:4]: print(x[:x.index('\n\n')])
