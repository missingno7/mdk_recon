import sys, itertools, time, collections
sys.path.insert(0,'build/f1_conn')
from sim2 import *
S=Sim(sys.argv[1],sys.argv[2])
N=S.names
def newname(i=9999,sav=None,flags=0,size=4):
    return dict(id=i,offset=0,type=4,size=size,usage=0,flags=flags,savings=sav)
t=time.time()
hits=collections.defaultdict(list)
# name insert + conflict insert
for pos in range(len(N)+1):
    names=N[:pos]+[newname()]+N[pos:]
    for cp in range(0,len(S.single)+1):
        for sav in (1501,):
            f,sl,ex,_,_=S.run(names=names,single=S.single[:cp]+[(('x',0,0),sav)]+S.single[cp:])
            sc=S.score(f,sl)
            if sc==(0,0): hits[pos].append(cp)
print('insname+insconf exact:',{k:len(v) for k,v in hits.items()}, time.time()-t)
# two name inserts
h2=[]
for a in range(len(N)+1):
    for b in range(a,len(N)+1):
        names=N[:a]+[newname(9998)]+N[a:b]+[newname(9999)]+N[b:]
        f,sl,ex,_,_=S.run(names=names)
        if S.score(f,sl)==(0,0): h2.append((a,b))
print('2 insname exact',h2[:50],len(h2))
# name insert + name delete
h3=[]
for a in range(len(N)+1):
    for b in range(len(N)):
        if N[b]['savings'] is not None: continue
        names=N[:a]+[newname(9998)]+N[a:]
        names=[n for n in names if n is not N[b]]
        f,sl,ex,_,_=S.run(names=names)
        if S.score(f,sl)==(0,0): h3.append((a,N[b]['id']))
print('ins+del name exact',h3[:50],len(h3))
