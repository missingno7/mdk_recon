import sys,os,csv,json
from pathlib import Path
sys.path.insert(0,"tools")
import semdiff,gate,symbols,cc
tu="src/share/setupob.c"
C=Path("candidates/r6q11")
B=Path("build/r6q11")
state=symbols.ledger()
ctx=gate.context(state)
os.environ["MDK_SCRATCH"]=str(B)
print(len(str((B/'cc'/'c00000000').resolve())),state['tus'][tu])
im=ctx[0]
sites=[0x430eef,0x430efc,0x421a45,0x421a52,0x4747cf,0x4747dc]
assert all(a in im.reloc_sites() and im.u32_va(a)==0x4d1a50 for a in sites)
out=dict(oracle_buffer_fields={f'{a:08x}':f'{im.u32_va(a):08x}' for a in sites},
    metric='absolute length delta plus unequal common positions outside candidate fixup fields',rows=[])
for label,p in zip(['before','cursor'],[Path(tu),C/'setupob.c']):
    rows,stamp=semdiff.rebuild(p,tu,state,ctx)
    changes=[]
    for r in rows:
        d=r.get("diagnostic",r)
        score=abs(len(d["got"])-len(r["want"]))+sum(a!=b and i not in d["fields"] for i,(a,b) in enumerate(zip(d["got"],r["want"])))
        print(label,r["name"],r["status"],r["size"],score,r.get("data_errors"),r.get("missing"))
        out['rows'].append(dict(source=label,name=r['name'],status=r['status'],size=r['size'],expected=len(r['want']),diff_bytes=score,missing=r.get('missing')))
        changes.extend(dict(name=r["name"],**x) for x in semdiff.differences(r,ctx[0].reloc_sites()))
    (C/(label+'.semdiff.json')).write_text(json.dumps(changes,indent=1))

(C/'measurements.json').write_text(json.dumps(out,indent=1)+'\n')
