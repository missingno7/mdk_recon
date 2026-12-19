import sys, itertools, time, collections, copy
sys.path.insert(0,'build/f1_conn')
from sim2 import *
S=Sim(sys.argv[1],sys.argv[2])
N=S.names
RET=[43,38,33,28,23,18,13,6]; TI='ax ax dx ax ax dx dx dx'.split()
def imuls(srt):
    pos={}
    for i,x in enumerate(srt):
        if isinstance(x[0],tuple): pos[x[0][1]]=i
    return ['dx' if pos[S.E[k]]<pos[S.S[k]] else 'ax' for k in RET]
def full(**kw):
    f,sl,ex,srt,hs=S.run(**kw)
    a,b=S.score(f,sl)
    c=sum(x!=y for x,y in zip(imuls(srt),TI))
    return a,b,c
SV=[1462,1463,1464,1465,1481,1483,1501,1503,1521,1523,1541,1561,1581,1601,1621]
sg=S.single
def setsav(idx,s):
    l=list(sg)
    for i,v in zip(idx,s if isinstance(s,(list,tuple)) else [s]*len(idx)): l[i]=(l[i][0],v)
    return l
res=[]
# (a) nz ghosts
for s1 in SV:
    for s2 in SV:
        res.append((full(single=setsav([38,47],[s1,s2])),'nz',s1,s2))
# (d) per arm xor results all -> s ; arms: start indices
arms={'p0':0,'p1':6,'p2':12,'p3':18,'p6':24,'p7':30,'p5':36,'el':45}
for a,st in arms.items():
    xs=[st+2+i for i in range(4)] if a not in('p5','el') else [st+3+i for i in range(6)]
    for s in SV: res.append((full(single=setsav(xs,s)),'xor',a,s))
    for s1 in SV:
        for s2 in SV: res.append((full(single=setsav([st,st+1],[s1,s2])),'ret',a,s1,s2))
# all xors
allx=[i for i,(k,v) in enumerate(sg) if v==1501]
for s in SV: res.append((full(single=setsav(allx,s)),'allxor',s))
allr=[i for i,(k,v) in enumerate(sg) if v==1463]
for s in SV: res.append((full(single=setsav(allr,s)),'allret',s))
res.sort(key=lambda r:sum(r[0]))
for r in res[:25]: print(r)
