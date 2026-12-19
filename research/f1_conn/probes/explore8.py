import sys, itertools, time, collections, copy
sys.path.insert(0,'build/f1_conn')
from sim2 import *
S=Sim(sys.argv[1],sys.argv[2])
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
for cp in range(0,len(S.single)+1):
    ok=[sav for sav in (1462,1463,1464,1465,1466,1467,1481,1500,1501,1502,1503,1521,1522,1523,1541,1561,1581,1601) if full(single=S.single[:cp]+[(('x',0,0),sav)]+S.single[cp:])==(0,0,0)]
    if ok: print(cp, S.single[cp][0][1] if cp<len(S.single) else 'end', ok)
