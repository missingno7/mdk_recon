"""Reconstruct the requested historical checkpoint from accepted rows and audit dependencies.
Read-only analysis, not a verifier. Run python -I research/process/debt.py."""
from pathlib import Path
import csv,json,collections,subprocess
out=Path('research/process')
def save(name,rows):
    with (out/name).open('w',encoding='utf8',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def read(path):
    return json.loads(Path(path).read_text(encoding='utf8'))
def git(f):
    return subprocess.check_output(['git','show','bc9de12:'+f]).decode('utf8')
def keyed(f,field):
    return {r[field]:r for r in csv.DictReader(git(f).splitlines())}
mac=keyed('research/mac/pc_names.csv','pc_va')
ps=keyed('research/crosswalk/names.csv','pc_va')
units=keyed('research/tumap/functions.csv','va')
inventory=json.loads(git('config/functions.json'))['functions']
run_ends={s['end'] for s in json.loads(git('config/functions.json'))['spans'] if s['kind']=='data-in-code' and s['evidence']=='relocated code pointer run'}
game={r['va']:r for r in inventory if r['kind']=='function'}
symbols=read('build/integ3/initial_symbols.json')['symbols']
tus=read('build/integ3/initial_recovery.json')['tus']
assert tus==json.loads(git('recovery.json'))['tus']
rows={}
def select(tu,entry,rr):
    for n,f in entry['functions'].items():
        r,=[r for r in rr if r['name']==n]
        assert r['status']=='STRICT' and r['size']==f['size'] and r['va']==int(f['va'],16)
        rows[f['va']]=(tu,r)
for tu,t in tus.items():
    select(tu,t,read('build/integ2/audit/'+Path(tu).stem+'.json')['unplaced'])
assert len(rows)==323
for line in Path('build/integ3/commands.txt').read_text().splitlines()[:6]:
    stem=Path(line.split()[3]).stem
    j=read('build/integ3/pub/'+stem+'.json')
    assert 'published '+j['tu'] in Path('build/integ3/pub/'+stem+'.log').read_text()
    select(j['tu'],j['entry'],j['rows']);symbols.update(j['changes'])
assert len(rows)==356
target={r['va']:(n,r) for n,r in symbols.items()}
groups=collections.defaultdict(list); by=collections.defaultdict(list)
accepted=[]; edges=[]
for va,(tu,r) in rows.items():
    need=set()
    for d in r['dependencies']:
        if d['source'] not in ['hypothesis','object-bss']:continue
        v='%08x'%d['va']
        if d['source']=='object-bss':kind='BSS';name=tu
        else:
            if v in rows:continue
            name,s=target[v]
            assert s['status']=='hypothesis'
            kind=s['kind']
        need.add((kind,v,name))
    g='+'.join(sorted({k for k,v,n in need})) or 'closed'
    groups[g].append(r['size'])
    accepted.append(dict(va=va,tu=tu,public=r['name'],size=r['size'],group=g,distinct_pending=len(need)))
    for k,v,n in sorted(need):
        by[k,v,n].append((r['size'],len(need)))
        edges.append(dict(caller=va,target=v,kind=k,name=n))
print(len(rows),sum(r['size'] for _,r in rows.values()),{k:(len(v),sum(v)) for k,v in groups.items()})
assert len(groups['closed'])==98
save('checkpoint.csv',accepted);save('edges.csv',edges)
ranking=[]
for (k,v,n),deps in by.items():
    ranking.append(dict(kind=k,va=v,name=n,users=len(deps),exposed=sum(b for b,c in deps),sole_users=sum(c==1 for b,c in deps),sole_bytes=sum(b for b,c in deps if c==1),tu=units.get(v,{}).get('tu_name',''),own_size=game.get(v,{}).get('size',''),mac=mac.get(v,{}).get('confidence',''),ps1=ps.get(v,{}).get('confidence','')))
save('targets.csv',sorted(ranking,key=lambda r:(-r['sole_bytes'],-r['users'],r['va'])))
pre=[]
for v,f in game.items():
    u=units.get(v,{})
    pre.append(dict(va=v,size=f['size'],tu=u.get('tu_name',''),lane=u.get('lane',''),held=int(not f['eligible']),conflict=int(bool(f.get('range_conflicts'))),after_pointer_run=int(v in run_ends),movie=int('00485b80'<=v<'00487c29'),accepted356=int(v in rows),calls=u.get('direct_calls',''),fp=u.get('fp_insns',''),mac=mac.get(v,{}).get('confidence',''),ps1=ps.get(v,{}).get('confidence','')))
save('screen.csv',pre)
for k in ['held','conflict','after_pointer_run','movie','accepted356']:
    print(k,sum(x[k] for x in pre),sum(x[k]*x['size'] for x in pre))
for k in ['func','data','BSS']:
    z=[r for r in ranking if r['kind']==k]
    print(k,len(z),sum(r['sole_bytes'] for r in z),sum(r['sole_users'] for r in z),sum(r['mac']=='high' for r in z),sum(r['ps1']=='high' for r in z))
