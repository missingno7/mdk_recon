"""Stack edits that change nothing, or only ties, when they are used alone.

  python -B research/stackslots/ties.py TU FILE.c PUBLIC=VA [--minutes 4] [--jobs 10] [--max 10] [--worse 60] [--only REGEX] [--forbid REGEX] [--fresh .3] [--grade] [--out DIR]

Names of equal weight in the allocator's list are ordered by an unstable sort (D42, reginv.py). An edit can add or remove a name and leave the code equal: the search counts
it as a repeat and drops it. Several together can still exchange the registers that are wrong. This compiles every single edit of FILE.c, keeps those that cost at most --worse
points, and then tries random sets of them, guided by the best sets so far. A hit is mechanical: reduce it, find the natural cause and write that (D43)."""
import argparse,difflib,random,re,sys,time
from multiprocessing import Pool
from pathlib import Path
R=Path(__file__).resolve().parents[2]; sys.path[:0]=[str(R/'tools')]
import bsearch as B
def hunks(old,new):
    a,b=old.split('\n'),new.split('\n')
    return tuple((i,j,tuple(b[k:l])) for o,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if o!='equal')
def apply(old,sets):
    a=old.split('\n'); out=[]; last=0
    for i,j,new in sorted(h for s in sets for h in s):
        if i<last: return None
        out+=a[last:i]+list(new); last=j
    return '\n'.join(out+a[last:])
def clash(s,t): return any(h[0]<=g[1] and g[0]<=h[1] for h in s for g in t)
def init(args,forbid,grade=False):
    B.start(args); B.FORBID=forbid; u=B.UNIT
    if grade:
        import forms as F
        plain=u.score
        def score(got,names=()):
            r=plain(got,names)
            if not r[0]: return r
            c,m=F.grade(u.want,got); return (max(1,round(c*10)+m),*r[1:])
        u.score=score
def run(job):
    bodies=job; r=B.compile_batch(list(bodies)); return [(i,r[i][1:]) if i in r else (i,None) for i in range(len(bodies))]
def main():
    p=argparse.ArgumentParser(); p.add_argument('tu'); p.add_argument('src'); p.add_argument('target'); p.add_argument('--minutes',type=float,default=4); p.add_argument('--jobs',type=int,default=10)
    p.add_argument('--max',type=int,default=10); p.add_argument('--worse',type=int,default=60); p.add_argument('--forbid',default=None); p.add_argument('--grade',action='store_true',help='rank by the instruction cost of forms.py, times 10'); p.add_argument('--only',help='regex of the edit labels to use'); p.add_argument('--fresh',type=float,default=.3,help='share of sets that do not start from a good one'); p.add_argument('--out',default='build/ties'); a=p.parse_args()
    name,va=a.target.split('='); args=(a.tu,a.src,name,int(va,16)); init(args,a.forbid,a.grade); u=B.UNIT; base=u.src[u.h+len(u.head):u.b]; rng=random.Random(1)
    kids=B.children(base); kids={b:l for b,l in kids.items() if not a.only or re.search(a.only,l)}; texts=list(kids); t0=time.time()
    first=B.compile_batch([base])[0]; print(f'{name}: score {first[2]}, {len(texts)} edits',flush=True)
    chunk=lambda v:[v[i:i+60] for i in range(0,len(v),60)]; good=[]; key0=first[0]
    with Pool(a.jobs,init,(args,a.forbid,a.grade)) as pool:
        for part,res in zip(chunk(texts),pool.imap(run,chunk(texts))):
            for i,r in res:
                if r and r[1]<=first[2]+a.worse: good.append((hunks(base,part[i]),kids[part[i]],r[1]))
        good=[g for g in good if all(len(h[2])<40 for h in g[0])]; print(f'{time.time()-t0:.0f}s: {len(good)} edits of at most +{a.worse}, {sum(g[2]==first[2] for g in good)} with the same score, best single {min([g[2] for g in good] or [0])}',flush=True)
        top=[(first[2],())]; seen=set(); n=0; best=first[2]; out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
        def make():
            s=list(rng.choice(top[:40])[1]) if rng.random()>a.fresh else []
            if s and rng.random()<.4: s.pop(rng.randrange(len(s)))
            for _ in range(rng.choice((1,1,2,3,5))):
                k=rng.randrange(len(good))
                if len(s)<a.max and not any(clash(good[k][0],good[x][0]) for x in s): s.append(k)
            return tuple(sorted(s))
        def feed():
            while time.time()-t0<a.minutes*60:
                part=[]
                for _ in range(600):
                    s=make()
                    if s and s not in seen: seen.add(s); part.append(s)
                    if len(part)==60: break
                if not part: return
                yield part
        pend=[]; f=feed()
        while True:
            while len(pend)<a.jobs*2 and (q:=next(f,None)): pend.append((q,pool.apply_async(run,([apply(base,[good[k][0] for k in s]) or '{}' for s in q],))))
            if not pend: break
            q,r=pend.pop(0); n+=len(q)
            for i,v in r.get():
                if v: top.append((v[1],q[i]))
            top.sort(key=lambda t:(t[0],len(t[1]))); top=top[:400]
            if top[0][0]<best:
                best=top[0][0]; print(f'{time.time()-t0:.0f}s {n}: {best} <- {[good[k][1] for k in top[0][1]]}',flush=True); (out/'best.c').write_bytes(u.full(apply(base,[good[k][0] for k in top[0][1]])).encode('latin1'))
            if best==0: break
    print(f'{n} sets, best {best}')
    for s,k in top[:3]: print(s,[(good[x][1],[(h[0],h[1],list(h[2])) for h in good[x][0]]) for x in k])
if __name__=='__main__': main()
