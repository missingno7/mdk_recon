"""Which single change of the compiler's list of temporaries gives the original stack layout?

  python -B research/stackslots/invert.py TU FILE PUBLIC VA OUTDIR

For a function whose instructions are all right and only [ebp-N] differ. The home sort of WCC386 11.0 is an unstable shell sort over ALL names, so one temporary more or
less anywhere moves unrelated slots. This replays the sort (predict.py) with one name inserted, dropped or moved, and lists the changes that put every displaced
name where the original has it and leave the rest alone. Diagnostic only: it says what kind of source change to look for, never what the source was.
"""
import copy,json,re,subprocess,sys
from collections import Counter,defaultdict
from pathlib import Path
sys.path[:0]=[str(Path(__file__).parent),'tools']
import capstone,pe,predict as P
MD=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def slots(code):
    out=[]
    for i in MD.disasm(code,0):
        m=re.search(r'\[ebp - (0x[0-9a-f]+|\d+)\]',i.op_str); out.append((i.address,'leave' if i.op_str.startswith('esp') else i.mnemonic,-int(m[1],0) if m else None))
    return out
def pairs(tu,src,public,va):
    import bsearch as B
    B.start((tu,src,public,va)); u=B.UNIT; r=B.inplace(u.src[u.h+len(u.head):u.b]); return u,r
def load(tu,src,out):
    if not (Path(out)/'trace.json').exists():
        p=subprocess.run([sys.executable,'-B','research/stackslots/trace.py',src,'--as-name',tu[4:],'--out',out],capture_output=True,text=True)
        if p.returncode: raise SystemExit(p.stdout[-300:]+p.stderr[-600:])
    return json.loads((Path(out)/'trace.json').read_text())
def layout(r,before,refs):
    q=dict(r); q['before']=before; order=P.homes(q); q['references']=[refs.get(P.key(n),0) for n in order]
    return P.predict(q)[2]

def setup(tu,src,public,va,out):
    t=load(tu,src,out); i=[p[1] for p in t['publics']].index(public); r=t['passes'][i]
    assert P.predict(r)[2]=={P.key(n):n['loc'] for n in r['after'] if n['loc']<0 and not n['flags']&2},'the model does not reproduce this function'
    refs={P.key(n):c for n,c in zip(P.homes(r),r['references'],strict=True)}; loc=layout(r,r['before'],refs)
    import bsearch as B
    B.start((tu,src,public,va)); u=B.UNIT; keep=[]; s=u.score; u.score=lambda g,n:(keep.append(bytes(g)),s(g,n))[1]
    B.inplace(u.src[u.h+len(u.head):u.b]); ours,orig=slots(keep[-1]),slots(pe.load().read_va(va,u.size))
    bad=[(a,b) for a,b in zip(ours,orig) if a[:2]!=b[:2]]
    if bad or len(ours)!=len(orig): print('warning: the instructions differ too',len(bad),file=sys.stderr)
    move=defaultdict(Counter)
    for (_,_,a),(_,_,b) in zip(ours,orig):
        if a is not None and b is not None: move[a][b]+=1
    return r,refs,loc,move,ours
def biases(code):
    """Saved registers below EBP: the function leaves with lea esp,[ebp-N]."""
    return -next(v for _,m,v in reversed(code) if m=='leave' and v is not None)
def want(loc,move,s):
    w,free={},{}
    for k,v in loc.items():
        size=int(k.split('/')[1]); to={b-a for a in move if v-s<=a<v-s+size for b in move[a]}
        if len(to)==1: w[k]=v+to.pop()
        elif to: raise SystemExit(f'{k} at {v}: the original uses two places {to}, one name of ours is two there')
        else: free[k]=v
    return w,free
def main():
    tu,src,public,va,out=sys.argv[1:6]; va=int(va,16); r,refs,loc,move,code=setup(tu,src,public,va,out); s=biases(code); w,free=want(loc,move,s)
    print(f"{public}: {len(r['before'])} names, {len(loc)} homes, saved registers {s} bytes"); bad={k:(loc[k]-s,w[k]-s) for k in w if loc[k]!=w[k]}
    sym={P.key(n):(n['sym'],n['usage']) for n in r['before']}
    print('displaced (ours, original):',{k:tuple(hex(x) for x in v) for k,v in bad.items()}); print('homes without any use:',{k:hex(v-s) for k,v in free.items()})
    base=r['before']; n=len(base); good=lambda l: all(l.get(k)==v for k,v in w.items()); hit=defaultdict(list)
    for size in (1,2,4,8):
        for k in range(1,9):
            for p in range(n+1):
                new=[dict(base[0],id=9000+j,size=size,offset=0,usage=0,flags=1) for j in range(k)]
                if good(layout(r,base[:p]+new+base[p:],refs)): hit[f'+{k} names of {size} bytes at'].append(p)
    for k in range(1,9):
        for p in range(n-k+1):
            cut=base[p:p+k]
            if any(P.key(x) in loc for x in cut): continue
            if good(layout(r,base[:p]+base[p+k:],refs)): hit[f'-{k} names from'].append(p)
    for k,v in hit.items(): print(' ',k,v if len(v)<24 else f'{len(v)} places: {v[:20]}...')
    if not hit: print('  no change of this kind')
    for p in range(n):
        if P.key(base[p]) in loc:
            l=base[:p]+base[p+1:]; q=[j for j in range(n) if good(layout(r,l[:j]+[base[p]]+l[j:],refs))]
            if q: print(f"  move {P.key(base[p])} (place {p}, home {hex(loc[P.key(base[p])]-s)}) to",q[:20],'now between',[P.key(x) for x in (l[q[0]-1:q[0]+1])])
if __name__=='__main__': main()
