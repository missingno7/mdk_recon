import sys, itertools, time, collections
sys.path.insert(0,'build/f1_conn')
from sim2 import *
S=Sim(sys.argv[1],sys.argv[2])
RET=[43,38,33,28,23,18,13,6]   # code order p0,p1,p2,p3,p6,p7,p5,el
TI='ax ax dx ax ax dx dx dx'.split()
def imuls(srt):
    pos={x[0]:i for i,x in enumerate(srt)}
    out=[]
    for k in RET:
        # E/S hold temp ids; single conflicts are keyed ('s',tid,idx)
        pe=[v for key,v in pos.items() if isinstance(key,tuple) and key[1]==S.E[k]][0]
        ps=[v for key,v in pos.items() if isinstance(key,tuple) and key[1]==S.S[k]][0]
        out.append('dx' if pe<ps else 'ax')
    return out
f,sl,ex,srt,hs=S.run()
print('base imul',imuls(srt), 'target',TI)
for i,(k,sav) in enumerate(S.single): print(i,k,sav, end=' | ')
print()
ok=collections.defaultdict(list)
for pos in range(len(S.single)+1):
    for sav in (1,21,41,61,1461,1463,1465,1481,1483,1485,1501,1503,1505,1521,1541,1561,1581):
        f,sl,ex,srt,hs=S.run(single=S.single[:pos]+[(('x',0,0),sav)]+S.single[pos:])
        if S.score(f,sl)==(0,0):
            im=imuls(srt)
            ok[pos].append((sav,''.join('.' if a==b else 'X' for a,b in zip(im,TI))))
for p in sorted(ok): print(p,ok[p])
