"""Which single change of the allocator's list gives a register the original uses?

  python -B research/stackslots/reginv.py TU FILE.c PUBLIC OUT.json                      list the decisions, in order
  python -B research/stackslots/reginv.py TU FILE.c PUBLIC OUT.json NAME=REG [NAME=REG]  solve: NAME should get REG, every other name keeps its register

WCC386 11.0 ranks the names of a function by weight (uses x 20^loop depth) with an unstable shell sort, then gives registers in that order. A name prefers a register it is
copied to or from, then one that was already given to an earlier name, then the first free one of EAX EDX ECX EBX ESI EDI. So names of equal weight exchange registers when an
unrelated name appears, disappears or changes weight. This replays the sort and the choice (regalloc1/model.py) with one name inserted, dropped, moved or given another
weight. The live ranges stay as traced, so a solution is a lead, not a proof. Diagnostic only: it says what kind of source change to look for, never what the source was.
"""
import json,subprocess,sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[1])]
from regalloc1 import model as M
R={2:'al',1:'ah',0x80:'dl',0x40:'dh',8:'bl',4:'bh',0x20:'cl',0x10:'ch',3:'ax',0xc0:'dx',0xc:'bx',0x30:'cx',
   0x1000003:'eax',0x80000c0:'edx',0x200000c:'ebx',0x4000030:'ecx',0x10000100:'esi',0x20000200:'edi',0:'-'}
def load(tu,src,public,out):
    if not Path(out).exists():
        p=subprocess.run([sys.executable,'-B','tools/wcctrace.py',src,public,'--tu',tu,'--full','--out',out],capture_output=True,text=True)
        if not Path(out).exists(): raise SystemExit(p.stdout[-600:]+p.stderr[-1500:])
    return json.load(open(out))['events']
def decide(order,leaf):
    """Registers of the names that the traced function coloured, in a new order."""
    return dict(M.assign([leaf[n] for n in order if n in leaf]))
def main():
    tu,src,public,out,*ask=sys.argv[1:]; e=load(tu,src,public,out); rounds=list(M.priorities(e['weight'])); done=[]; leaf={}
    for r in e['reg']: done.append(r['name']); leaf[r['name']]=r
    ranks=[[c['name'] for c in M.rank(s)] for s in rounds]
    base=dict(M.assign(e['reg'])); n=max(range(len(rounds)),key=lambda i:len(set(ranks[i])&set(leaf)))        # the round that decides most names
    order=[x for x in ranks[n] if x in leaf]; same=decide(ranks[n],leaf); row=rounds[n]; late=[x for x in done if x not in order]
    print(f"{public}: {len(rounds)} rounds, {len(row)} names in round {n}, {len(done)} decisions; the replay agrees for {sum(same[x]==base[x] for x in order)} of {len(order)}"+(f'; decided in another round: {late}' if late else ''))
    if not ask:
        w={c['name']:c['savings'] for c in row}; pos={c['name']:i for i,c in enumerate(row)}
        for r in e['reg']: print(f"  {r['name']:>12} weight {w.get(r['name'],r['savings'])} place {pos.get(r['name'],'-')} -> {R.get(base[r['name']],hex(base[r['name']]))}  ins {r['first']}..{r['last']} lines {r['line']}..{r['end_line']} {r['source'] or ''} may take",' '.join(R.get(c,hex(c)) for c in r['choices'] if not c&r['exclude']))
        return
    goal={x:same[x] for x in order}; inv={v:k for k,v in R.items()}
    for a in ask: k,v=a.split('='); goal[k]=inv[v] if v in inv else int(v,0)
    global JOB; JOB=(row,leaf,goal); W=sorted({c['savings'] for c in row}); tries=sorted({0,1,W[-1]+1}|set(W)|{w+1 for w,v in zip(W,W[1:]) if v>w+1}); hit=defaultdict(list); N=len(row)
    todo=[('+',k,w) for k in range(1,5) for w in tries]+[('-',k,0) for k in range(1,5)]+[('m',p,0) for p in range(N)]+[('w',p,w) for p in range(N) for w in tries if w!=row[p]['savings']]
    with Pool(initializer=setup,initargs=(JOB,)) as pool:
        for job,r in zip(todo,pool.imap(solve,todo,chunksize=4)):
            if r: print('  '+{'+':f'+{job[1]} names of weight {job[2]} at','-':f'-{job[1]} names without a register from','m':f"move {row[job[1]]['name']} (weight {row[job[1]]['savings']}, place {job[1]}) to",'w':f"weight of {row[job[1]]['name']} {row[job[1]]['savings']} -> {job[2]}"}[job[0]],r if len(r)<24 else f'{len(r)} places: {r[:20]}...')
JOB=None
def setup(j): global JOB; JOB=j
def good(l):
    """Every name gets the wanted register; stops at the first that does not."""
    row,leaf,goal=JOB; given=0
    for c in M.rank(l):
        n=c['name']
        if n in leaf:
            got=M.colour(dict(leaf[n],given=given))
            if goal.get(n,got)!=got: return False
            given|=got
    return True
def solve(job):
    kind,k,w=job; row,leaf,goal=JOB; N=len(row)
    if kind=='+': return [p for p in range(N+1) if good(row[:p]+[dict(row[0],name=f'new{j}',savings=w) for j in range(k)]+row[p:])]
    if kind=='-': return [p for p in range(N-k+1) if not any(c['name'] in goal for c in row[p:p+k]) and good(row[:p]+row[p+k:])]
    l=row[:k]+row[k+1:]
    if kind=='m': return [j for j in range(N) if j!=k and good(l[:j]+[row[k]]+l[j:])]
    return [w] if good(row[:k]+[dict(row[k],savings=w)]+row[k+1:]) else []
if __name__=='__main__': main()
