
"""fid.py N : every accepted base function must score 0 as 3 copies in a batch. Env BSEARCH_SEGMENTS selects the layout."""
import sys,json,random; sys.path.insert(0,'tools')
from concurrent.futures import ProcessPoolExecutor
import bsearch as B
def f(j):
    tu,n,va=j
    try:
        B.start((tu,tu,n,va)); u=B.UNIT; b=u.src[u.h+len(u.head):u.b]; r=B.compile_batch([b]*3)
        return n,tu,[r[i][2] if i in r else None for i in range(3)]
    except Exception as e: return n,tu,repr(e)[:80]
if __name__=='__main__':
    R=json.load(open('recovery.json'))['tus']; J=[(t,n,int(x['va'],16)) for t,e in R.items() if t.endswith('.c') and e.get('profile')=='base' for n,x in e['functions'].items()]
    random.Random(1).shuffle(J); J=J[:int(sys.argv[1])]
    with ProcessPoolExecutor(8) as ex: rows=list(ex.map(f,J))
    bad=[r for r in rows if r[2]!=[0,0,0]]; print(len(rows),'bad',len(bad)); [print(*r) for r in bad[:60]]
