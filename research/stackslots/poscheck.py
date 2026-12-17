"""Does the place of a copy in a batch change its code?  python -B research/stackslots/poscheck.py [VA ...]

Compiles 60 equal copies of a body in one run, and the same body alone in the real file. Reports how many different codes come out and how many copies equal the code in place."""
import json,re,sys,collections
from multiprocessing import Pool
from pathlib import Path
sys.path[:0]=['tools']
import bsearch as B
def one(a):
    va,w,f=a
    try:
        B.start((w['orig'],f,w['name'],int(va,16))); u=B.UNIT; body=u.body(Path(f).read_bytes().decode('latin1').replace('\r\n','\n'))
        got=[]; sc=u.score; u.score=lambda g,n=():(got.append((bytes(g),tuple(sorted(dict(n).items(),key=repr)))),sc(g,n))[1]
        r=B.compile_batch([body]*60); codes=[g for g in got]; c=collections.Counter(g for g,_ in codes); cr=collections.Counter(codes)
        alone=[]
        for k in range(3):
            got.clear(); B.compile_batch([body]); alone+= [got[-1][0]] if got else []
        k=collections.Counter(x[0] for x in r.values()); sizes=sorted(((n,[(x[1],round(x[2],1)) for x in r.values() if x[0]==q][0]) for q,n in k.items()),reverse=True); where=[''.join('ABCDEFGH'[[q for _,q in sorted(((n,q) for q,n in k.items()),key=lambda z:-z[0])].index(r[i][0])] if i in r else '-' for i in range(60))]; c=k
        return va,w['name'],len(codes),len(c),sizes[:6],where[0],'segments' if B.SEGMENTS else 'plain'
    except (Exception,SystemExit) as e: return va,w['name'],0,0,str(e)[-120:],'',''
if __name__=='__main__':
    W=json.load(open('build/p4/work.json')); ask=sys.argv[1:] or [p.stem for p in Path('build/best').glob('*.c')]
    J=[(va,W[va],f'build/best/{va}.c') for va in ask if va in W]
    with Pool(8) as P:
        for r in P.imap_unordered(one,J): print(*r,flush=True)
