from probe import *
import gate,symbols,object_data
from contextlib import nullcontext
state=symbols.ledger()
ctx=gate.context(state)
def check(rel,n):
    tu='src/'+rel
    ent=state['tus'][tu]
    src=cursor if rel==setup else Path(tu)
    os.environ['MDK_SCRATCH']=str(B if n<=42 else cwd(n-13,'a'))
    obj={}
    with directory(n) if n<=41 else nullcontext():
        rows,stamp=gate.rebuild(src,tu,ent['profile'],ctx,{},data_map={k:int(v,16) for k,v in ent['data_map'].items()},objects=obj)
    issues=[]
    try:gate.protect(ent['functions'],gate.accepted(rows),rows)
    except ValueError as e:issues.append(str(e))
    try:gate.check_records(tu,ent['data'],object_data.obligations(rows,ent['functions']),rows)
    except ValueError as e:issues.append(str(e))
    strict=[r['name'] for r in rows if r['status']=='STRICT']
    failures=[{key:r[key] for key in ('name','size','status','problems','data_errors','missing') if key in r} for r in rows if r['status']!='STRICT']
    print(n,rel,len(strict),[r['name'] for r in failures][:10],str(issues)[:120],flush=True)
    return dict(n=n,tu=tu,stamp=stamp,text=sha(text(obj[tu][0])),protect=issues,strict=strict,failures=failures)
if __name__=='__main__':
    save(R/'gate_paths.json',[check(setup,n) for n in (40,41,42,44)]+[check(alcmd,n) for n in (42,47,54,77,80)])
