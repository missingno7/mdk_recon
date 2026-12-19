import sys, itertools
sys.path.insert(0,'build/f1_conn')
from sim2 import *
S=Sim(sys.argv[1],sys.argv[2])
N=S.names
def newname(i=9999,sav=None,flags=0,size=4):
    return dict(id=i,offset=0,type=4,size=size,usage=0,flags=flags,savings=sav)
print('names',len(N),'single',len(S.single),'later',len(S.later))
res=[]
def rec(tag,f,sl,ex):
    sc=S.score(f,sl)
    res.append((sc,tag,ex))
# 1 insert a no-conflict name
for pos in range(len(N)+1):
    f,sl,ex,_,_=S.run(names=N[:pos]+[newname()]+N[pos:]); rec(('insname',pos),f,sl,ex)
# 2 delete a no-conflict name
for pos in range(len(N)):
    if N[pos]['savings'] is None:
        f,sl,ex,_,_=S.run(names=N[:pos]+N[pos+1:]); rec(('delname',pos,N[pos]['id']),f,sl,ex)
# 4 extra single-block conflict
for pos in range(len(S.single)+1):
    for sav in (1463,1501,1521,1541,21):
        f,sl,ex,_,_=S.run(single=S.single[:pos]+[(('x',0,0),sav)]+S.single[pos:]); rec(('insconf',pos,sav),f,sl,ex)
# 6 later count
for dl in (-2,-1,1,2):
    later=S.later[:dl] if dl<0 else [newname(10000+i) for i in range(dl)]+S.later
    f,sl,ex,_,_=S.run(later=later); rec(('later',dl),f,sl,ex)
res.sort(key=lambda r:(r[0][0]+r[0][1]))
for r in res[:40]: print(r)
print('--- by kind')
import collections
best=collections.defaultdict(list)
for r in res: best[r[1][0]].append(r)
for k,v in best.items():
    v.sort(key=lambda r:(r[0][0]+r[0][1]))
    print(k,len(v),'exact',sum(1 for r in v if r[0]==(0,0)),'best',v[0][0],v[0][1])
ex=[r[1] for r in best['insconf'] if r[0]==(0,0)]
import itertools
byp=collections.defaultdict(list)
for _,p,s in ex: byp[p].append(s)
print({p:byp[p] for p in sorted(byp)})
