"""stable.py reads 'base' from the accepted ledger. Exercise its checks on the proposed profile."""
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import on,local
local.route()
on.setup()
import gate,stable,symbols,compare
from source import ready,make,TU,slots
from common import load_json
def run(i):
    m,stamp=gate.compile_checked(ready,TU,on.NAME)
    assert stamp['options']['flags'][-1]=='-on'
    return stable.whole(m),tuple(stable.functions(m))
if __name__=='__main__':
    assert ready.read_bytes()==make()
    with ThreadPoolExecutor(5) as pool:
        variants=Counter(pool.map(run,range(120)))
    print('120 runs',len(variants),'variants',[(h,count) for (h,fs),count in variants.items()])
    assert len(variants)==1
    state=symbols.ledger()
    ctx=gate.context(state)
    for profile in ('base',on.NAME):
        for file in (local.ROOT/TU,ready):
            rows,stamp=gate.rebuild(file,TU,profile,ctx,{},find=True)
            row=next(r for r in rows if r['name']==slots.PUB)
            print(file.name,profile,dict(Counter(r['status'] for r in rows)),row['status'],len(row['resolved']),len(row['missing']))
            if profile==on.NAME and file==ready:
                gate.protect(state['tus'][TU]['functions'],gate.accepted(rows),rows)
                assert all(r['status']=='STRICT' for r in rows) and row['got']==row['want']
                assert len(row['resolved'])==288 and not row['missing'] and len(row['got'])==4684
