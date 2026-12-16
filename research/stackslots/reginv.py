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
    def good(l): d=decide([c['name'] for c in M.rank(l)],leaf); return all(d.get(k)==v for k,v in goal.items())
    W=sorted({c['savings'] for c in row}); tries=sorted({x for w in W for x in (w-1,w,w+1) if 0<=x}|{0,1,2}); hit=defaultdict(list); N=len(row)
    for k in range(1,5):
        for w in tries:
            for p in range(N+1):
                if good(row[:p]+[dict(row[0],name=f'new{j}',savings=w) for j in range(k)]+row[p:]): hit[f'+{k} names of weight {w} at'].append(p)
        for p in range(N-k+1):
            if any(c['name'] in goal for c in row[p:p+k]): continue
            if good(row[:p]+row[p+k:]): hit[f'-{k} names without a register from'].append(p)
    for k,v in hit.items(): print(' ',k,v if len(v)<24 else f'{len(v)} places: {v[:20]}...')
    for p,c in enumerate(row):
        for w in tries:
            if w!=c['savings'] and good(row[:p]+[dict(c,savings=w)]+row[p+1:]): print(f"  weight of {c['name']} {c['savings']} -> {w}")
        l=row[:p]+row[p+1:]; q=[j for j in range(N) if j!=p and good(l[:j]+[c]+l[j:])]
        if q: print(f"  move {c['name']} (weight {c['savings']}, place {p}) to",q[:20])
if __name__=='__main__': main()
