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
print('base',full())
def newname(i=9999,sav=None,flags=8,size=4):
    return dict(id=i,offset=0,type=4,size=size,usage=0,flags=flags,savings=sav)
t=time.time()
# E1 insert multi-block name
hits=[]
for pos in range(len(N)+1):
    for r in (1,3,10,20,40,60,62,100):
        for f_ in (1463,1465,1481,1501,1521,1541):
            fin=dict(S.final); fin[9999]=f_
            sc=full(names=N[:pos]+[newname(sav=r)]+N[pos:],final=fin)
            if sc[0]==0 and sc[1]==0: hits.append((pos,r,f_,sc))
print('E1 hits',len(hits),hits[:40],time.time()-t)
# E2 delete no-conflict name + insert single conflict
hits=[]
for pos in range(len(N)):
    if N[pos]['savings'] is not None: continue
    names=N[:pos]+N[pos+1:]
    for cp in range(len(S.single)+1):
        for sav in (1481,1501,1521):
            sc=full(names=names,single=S.single[:cp]+[(('x',0,0),sav)]+S.single[cp:])
            if sc[0]==0 and sc[1]==0: hits.append((N[pos]['id'],cp,sav,sc))
print('E2 hits',len(hits),hits[:40],time.time()-t)
