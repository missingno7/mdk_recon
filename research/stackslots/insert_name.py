"""One more name in the allocator's list: where would it give the order of a version that is right?

  python -B research/stackslots/insert_name.py RIGHT.json OTHER.json EXTRA      (traces of reginv.py; EXTRA: the name that only RIGHT has, such as t3@0/4)

Prints the weights and places. Written for gf_text_bigleft_zoom_ (docs/decisions.md, 2026-12-17). Diagnostic only."""
import json,sys,collections
sys.path[:0]=['research']
from regalloc1 import model as M
L={n:list(M.priorities(json.load(open(n))['events']['weight']))[0] for n in sys.argv[1:3]}
F,Y=L[sys.argv[1]],L[sys.argv[2]]; i=[c['name'] for c in F].index(sys.argv[3]); G=F[:i]+F[i+1:]
assert len(G)==len(Y); print('weights that differ',[(a['name'],a['savings'],b['name'],b['savings']) for a,b in zip(G,Y) if a['savings']!=b['savings']], 'extra at',i,F[i]['savings'])
name={a['name']+str(k):k for k,a in enumerate(G)}
for k,c in enumerate(G): c['k']=k
for k,c in enumerate(Y): c['k']=k
F[i]['k']=-1
want=[c['k'] for c in M.rank(F) if c['k']>=0]; now=[c['k'] for c in M.rank(Y)]
print('natural: names out of place',sum(a!=b for a,b in zip(want,now)))
W=sorted({c['savings'] for c in Y}|{10822,10823,10824,10825,10826,10860,10880,11620,0}); ok=collections.defaultdict(list)
for w in W:
    for p in range(len(Y)+1):
        T=Y[:p]+[dict(Y[0],savings=w,k=-1)]+Y[p:]
        if [c['k'] for c in M.rank(T) if c['k']>=0]==want: ok[w].append(p)
print('one more name:',dict(ok))
# another weight of one name
for k,c in enumerate(Y):
    for w in W:
        T=[dict(x,savings=w) if x is c else x for x in Y]
        if w!=c['savings'] and [x['k'] for x in M.rank(T)]==want: print('weight',c['name'],c['savings'],'->',w)
print([(k,c['name'],c['savings']) for k,c in enumerate(Y)][:30:1])
