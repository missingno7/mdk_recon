"""Dry-run from the root, with relative scratch rooted inside the lane."""
import os, argparse, json
from pathlib import Path
import gate, promote, symbols, funcmap, pe, idata
b=Path("build/proof4").resolve()
out=Path("research/proof4")
p=argparse.ArgumentParser()
p.add_argument("--scratch",required=True,choices=["build/p4"])
p.add_argument("--trial",action="store_true")
a=p.parse_args()
idata.BUILD_DIR=b/a.scratch
os.environ["MDK_SCRATCH"]=str(b)  # shorter Watcom path, see probe.py
base=promote.baseline()
st=symbols.ledger()
db=symbols.load()
tag="trial" if a.trial else "before"
def save(path,x): path.write_text(json.dumps(x,indent=2)+"\n")
if a.trial:
    assert base==json.loads((out/"baseline.json").read_text())
    img=pe.load()
    changes=json.loads((out/"amend.json").read_text())
    db=symbols.amend(db,changes,img,funcmap.inventory(img),st)
    f,s,n=promote.verify_proposal(st,catalog=db)
else:
    objs={}
    f,s,n=gate.verify(st,objects=objs)
    pubs={t:[(name,o,local) for name,i,o,local in m.publics if i and m.segments[i].name=="_BSS"] for t,(m,_) in objs.items()}
    save(b/"pubs.json",pubs)
    save(out/"baseline.json",base)
assert base==promote.baseline()
save(b/(tag+"-d39.json"),s.d39)
save(b/(tag+".json"),{f"{v:08x}":dict(tu=t,name=r["name"],deps=r["dependencies"],closure=r["closure"],size=f[v]["size"]) for v,(t,r) in sorted(s.rows.items())})
m=dict(strict=len(s),strict_bytes=sum(f[v]["size"] for v in s),closed=len(s-s.pending),closed_bytes=sum(f[v]["size"] for v in s-s.pending),pending=len(s.pending),normalized=len(n),D39=len(s.d39["records"]),D39_same=s.d39["records"]==symbols.ledger()["D39"],published=False)
print(tag,m)
save(out/(tag+"-metrics.json"),m)

