from pathlib import Path
import os,sys,json
sys.path.insert(0,'tools')
os.environ['MDK_SCRATCH']='build/z1'
import symbols,gate,promote,object_data,common,compare
p=Path('build/z1');out=Path('research/zero1')
base=promote.baseline()
st=symbols.ledger()
cat=symbols.load()
if len(sys.argv)>1:
 cat=symbols.amend(cat,common.load_json(out/'amend.json'),*gate.context(st)[:2],st)
tag='current_prior'
objects={}
funcs,strict,rn=gate.verify(st,catalog=cat,objects=objects)
assert base==promote.baseline()
common.dump_json(p/(tag+'-base.json'),base)
common.dump_json(p/(tag+'-rows.json'),{f'{v:08x}':[tu,compare.receipt([r])[0]] for v,(tu,r) in strict.rows.items()})
common.dump_json(p/(tag+'-d39.json'),strict.d39)
summary=dict(strict=len(strict),size=sum(funcs[v]['size'] for v in strict),pending=len(strict.pending),closed=len(strict-strict.pending),closed_size=sum(funcs[v]['size'] for v in strict-strict.pending),normalized=len(rn),tus=len(objects),d39=len(strict.d39['records']),baseline_unchanged=True)
print(summary)
common.dump_json(out/(tag+'.json'),summary)
