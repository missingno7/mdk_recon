from pathlib import Path
import sys,json
sys.path.insert(0,'tools')
import symbols,gate,promote,cc
dest=Path("research/bind2")
from common import sha256_file
print("ledger",sha256_file(Path("recovery.json")),"catalog",sha256_file(Path("config/symbols.json")),flush=True)
state=symbols.ledger()
cat=symbols.load()
ctx=gate.context(state,cat)
cc.install(cc.profile()['install'])
def verify(label,copies):
    funcs,s,n=promote.verify_proposal(state,copies,cat)
    print(label,len(s),'STRICT',len(s.pending),'pending',len(s.d39['records']),'D39',len(n),'normalized',flush=True)
    print('certificates', {k:len(v) for k,v in state['certificates'].items()},flush=True)
    (dest/(label+'.json')).write_text(json.dumps(dict(records=s.d39['records'],placements={k:dict(r,fields=[{q:f[q] for q in ('reader','site','offset','anchor') if q in f} for f in r['fields'] if f.get('anchor')]) for k,r in s.d39['placements'].items() if r['errors'] or any('failure' in u for u in r['users'].values())})))
    return s
base=verify("before",None)
copies={}
for path in sorted(Path('candidates/bind2').glob('*.c')):
    tu,=[t for t in state['tus'] if Path(t).name==path.name]
    at={n:int(r['va'],16) for n,r in state['tus'][tu]['functions'].items()}
    build=gate.compile_checked(path,tu,state['tus'][tu]['profile'])
    state,rows,cat=promote.prepare(state,tu,build,at,ctx,cat)
    ctx=(*ctx[:2],symbols.bindings(*ctx[:2],state,catalog=cat))
    copies[tu]=path
    print(tu,sha256_file(path),[(k,r['va'],r['size'],len(r['sites'])) for k,r in state['tus'][tu]['data'].items()],flush=True)
if not copies: sys.exit()
amend=json.loads((dest/'proposal.json').read_text())
prior=cat
cat=symbols.amend(cat,amend,*ctx[:2],state)
after=verify('after',copies)
assert set(base)<=set(after) and set(after.pending)<=set(base.pending)
for v in sorted(set(base.pending)-set(after.pending)):print(hex(v),after.rows[v][1]['name'])
assert base.d39['records'].items()<=after.d39['records'].items()
for a in amend:
    rec=prior[a['name']]
    w=rec['witness']
    va=int(state['tus'][rec['tu']]['functions'][w['public']]['va'],16)
    row=after.rows[va][1]
    assert row['status']=='STRICT' and va not in after.pending
    assert any(site==w['site'] and target==w['target'] for site,label,target in row['resolved'])
    print(a['name'],'original witness retained',hex(w['site']),hex(w['target']))
print('No STRICT, closure, D39 or certificate losses. Dry run only.')
