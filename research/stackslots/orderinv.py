"""Which names more or fewer in the allocator's list would exchange given pairs of names, and keep the order of all other names that touch each other?

  python -B research/stackslots/orderinv.py TRACE.json FIRST<SECOND [FIRST<SECOND ...]      (TRACE.json of reginv.py; FIRST<SECOND: FIRST must get its register before SECOND)

reginv.py solves with the registers that each name could take in the trace. Two names that live at the same time exclude each other there, so it cannot exchange them.
This one looks only at the order. Prints the insertions (number of names, weight, places) and removals with the fewest broken orders. Diagnostic only: it says how the list differs, never what the source was."""
import json,sys
from multiprocessing import Pool
from pathlib import Path
R=Path(__file__).resolve().parents[2]; sys.path[:0]=[str(R/'research/regalloc1'),str(R/'tools')]
import model as M
JOB=None
def setup(j): global JOB; JOB=j
def cost(l):
    row,want,keep=JOB; at={c['name']:i for i,c in enumerate(M.rank(l))}; INF=10**9
    return sum(at.get(a,INF)>at.get(b,INF) for a,b in want)*1000+sum(a in at and b in at and at[a]>at[b] for a,b in keep)
def solve(job):
    kind,k,w,p=job; row=JOB[0]
    if kind=='+': return cost(row[:p]+[dict(row[0],name=f'new{j}',savings=w) for j in range(k)]+row[p:]),job
    if kind=='-': return cost(row[:p]+row[p+k:]),job
    return cost(row),job
def spans(p):
    out=[]
    for x in p:
        if out and out[-1][1]==x-1: out[-1][1]=x
        else: out.append([x,x])
    return " ".join(str(a) if a==b else f"{a}-{b}" for a,b in out[:24])
def main():
    e=json.load(open(sys.argv[1]))['events']; want=[tuple(x.split('<')) for x in sys.argv[2:]]; rounds=list(M.priorities(e['weight'])); leaf={r['name']:r for r in e['reg']}
    n=max(range(len(rounds)),key=lambda i:len({c['name'] for c in rounds[i]}&set(leaf))); row=rounds[n]; names=[c['name'] for c in M.rank(row) if c['name'] in leaf]; w={c['name']:c['savings'] for c in row}
    touch=lambda a,b:leaf[a]['first']<=leaf[b]['last'] and leaf[b]['first']<=leaf[a]['last']
    keep=[(a,b) for i,a in enumerate(names) for b in names[i+1:] if w[a]==w[b] and touch(a,b) and (b,a) not in want and (a,b) not in want]
    W=sorted({c['savings'] for c in row}); N=len(row); T=sorted({0,1}|set(W)|{x+1 for x in W}); job=(row,want,keep); setup(job); print(len(keep),'orders to keep; now',cost(row))
    todo=[('+',k,x,p) for k in range(1,7) for x in T for p in range(N+1)]+[('-',k,0,p) for k in range(1,7) for p in range(N-k+1)]
    with Pool(initializer=setup,initargs=(job,)) as pool: res=sorted(pool.imap_unordered(solve,todo,chunksize=200))
    out={}
    for c,(kind,k,x,p) in res[:4000]:
        if c<1000: out.setdefault((c,kind+str(k),x),[]).append(p)
    for (c,k,x),p in sorted(out.items(),key=lambda t:(t[0][0],int(t[0][1][1:])))[:40]: print(f'  broken {c}: {k} names'+(f' of weight {x}' if k[0]=='+' else '')+f' at {spans(sorted(p))}')
if __name__=='__main__': main()
