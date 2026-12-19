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
def newname(i=9999,sav=None,flags=8,size=4):
    return dict(id=i,offset=0,type=4,size=size,usage=0,flags=flags,savings=sav)
c=collections.defaultdict(list)
for pos in range(len(N)+1):
    names=N[:pos]+[newname()]+N[pos:]
    for cp in (38,48,51,53,54):
        for sav in (1481,1501):
            for dl in (0,1,2):
                later=[newname(10000+i) for i in range(dl)]+S.later
                sc=full(names=names,single=S.single[:cp]+[(('x',0,0),sav)]+S.single[cp:],later=later)
                if sc[0]==0 and sc[2]==0: c[(pos,dl)].append(sc[1])
for k in sorted(c): print(k,min(c[k]),len(c[k]))
