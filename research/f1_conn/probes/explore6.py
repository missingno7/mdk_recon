import sys, itertools, time, collections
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
SV=(1463,1481,1501,1521,1541)
for dl in (0,1,2):
    later=[newname(10000+i) for i in range(dl)]+S.later
    ok=collections.defaultdict(list)
    for a in range(len(S.single)+1):
        for b in range(a,len(S.single)+1):
            for s1 in SV:
              for s2 in SV:
                single=S.single[:a]+[(('x',0,0),s1)]+S.single[a:b]+[(('y',0,0),s2)]+S.single[b:]
                sc=full(later=later,single=single)
                if sc==(0,0,0): ok[(a,b)].append((s1,s2))
    print('later',dl,'pairs exact',len(ok))
    for k in sorted(ok): print('  ',k,ok[k])
