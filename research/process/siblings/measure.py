"""Historical analysis only. Run after survey.py at the MDK root. Needs round 2 scratch."""
from survey import *
import json, hashlib, collections
P=pins()
mdk='8bbed2390dbcbd2e069f113c3e24fb057f8f533d'
def snapshot(n,h):
    if n=='cyberstorm':
        u=json.loads(git(n,'show',h+':recovery.json'))['tus']
        records=[(v['va'],v['size']) for t in u.values() for v in t['functions'].values()]
        assert len(dict(records))==len(records)
        return dict(records)
    u=json.loads(git(n,'show',h+':config/units.json'))['units']
    return {(key,k):None for key,t in u.items() for k,v in t['functions'].items() if v['status']=='STRICT'}
days=[]
for n in ('cyberstorm','rayman','lameduke'):
    path='recovery.json' if n=='cyberstorm' else 'config/units.json'
    revs=git(n,'log','--first-parent','--format=%cs %H',P[n],'--',path).splitlines()
    bydate=dict(z.split() for z in reversed(revs))
    assert list(bydate)==sorted(bydate)
    prior={}
    for d,h in bydate.items():
        current=snapshot(n,h)
        b,delta=('','') if n!='cyberstorm' else (sum(current.values()),sum(current.values())-sum(prior.values()))
        days.append((n,d,h,len(current),len(current)-len(prior),b,delta))
        prior=current
write(out/'daily.csv','project commit_date last_ledger_commit recorded_strict_functions net_functions recorded_public_bytes net_bytes',days)
reports=[]
for n in ('jng','lameduke','rayman'):
    path='docs/status.md' if n=='jng' else 'docs/STATUS.md'
    revs=git(n,'log','--first-parent','--format=%cs %H',P[n],'--',path).splitlines()
    prev=None
    for d,h in dict(z.split() for z in reversed(revs)).items():
        s=git(n,'show',h+':'+path)
        if n=='jng':
            m=re.search(r'(?im)^\| first-party [^\n]*?(\d+) / 892[^\n]*?([\d,]+) / 490,349',s) or re.search(r'First-party strict functions \| (\d+) / 892.*?\n\| First-party strict bytes \| ([\d,]+) / 490,349',s)
            f,b=m.groups()
            scope='Linux first-party'
        elif n=='lameduke':
            f,b=re.search(r'Totals: (\d+) STRICT / 666 functions, ([\d,]+) bytes',s).groups()
            scope='game and sound system'
        else:
            scope='game code incl assembly as reported'
            f=''
            b=re.search(r'([\d,]+)(?: code bytes\*\*| of ~457,702 bytes)',s)[1]
        b=int(b.replace(',',''))
        reports.append((n,d,h,scope,f,b,b-prev if prev!=None else ''))
        prev=b
write(out/'reported.csv','project commit_date last_status_commit scope reported_functions reported_bytes change_since_previous_report',reports)
rounds=[]
for ref,label,cost in [('153977f','triage plus extent revision',21.53),('744b2be','unsourced inc assembly',14.46),('6ee196d','shared tail roots',25.41),('b09364b','reopened',29.94),('c982fb1','near followup',4.26),('bb477ed','near pool',16.10)]:
    n='cyberstorm'
    old,new=snapshot(n,ref+'^'),snapshot(n,ref)
    added=new.keys()-old.keys()
    gain=sum(new[k] for k in added)
    lost=old.keys()-new.keys()
    change=sum(new[k]-old[k] for k in new.keys()&old.keys())
    rounds.append((ref,label,len(added),gain,len(lost),change,cost,round(gain/cost,1)))
write(out/'rounds.csv','cyberstorm_commit cohort added_starts added_bytes lost_starts retained_size_delta reported_usd added_bytes_per_reported_usd',rounds)
print('Derived historical curves and Cyberstorm comparisons.')
def local(p):
    data=Path(p).read_bytes()
    print(p,hashlib.sha256(data).hexdigest())
    return list(csv.DictReader(data.decode('utf-8-sig').splitlines()))
report=local('build/integ2/functions.csv')
sessions={r['lane']:r for r in local('research/process/sessions.csv')}
fixtures={r['lane']:int(r['lane_strict_bytes']) for r in csv.DictReader(git('mdk','show',mdk+':research/efficiency/lanes.csv').splitlines()) if r['note'].startswith('fixture STRICT')}
ledger=json.loads(git('mdk','show',mdk+':recovery.json'))['tus']
assert {(t,k,f['va'],f['size']) for t,v in ledger.items() for k,f in v['functions'].items()}=={(r['tu'],r['public'],r['va'],int(r['bytes'])) for r in report if r['result']=='STRICT'}
assert set(fixtures)=={r['lane'] for r in report}-{'integ1'}
rows=[]
for lane in [*fixtures,'integ1']:
    group=[r for r in report if r['lane']==lane and r['result']=='STRICT' and r['claim']!='previous']
    a=sum(int(r['bytes']) for r in group)
    pending=sum(int(r['bytes']) for r in group if r['closure']=='pending-binding')
    rows.append((lane,fixtures.get(lane,''),len(group),a,pending,sessions[lane]['usd'] if lane!='integ1' else ''))
write(out/'mdk_wave.csv','origin fixture_bytes accepted_additions added_bytes pending_subset_bytes worker_usd_est',rows)
print('wave totals',sum(fixtures.values()),sum(r[3] for r in rows[:-1]),sum(float(r[-1]) for r in rows[:-1]),'integration',sessions['integ2']['usd'])
db=json.loads(git('mdk','show',mdk+':config/symbols.json'))['symbols']
print('hypotheses',collections.Counter(v['kind'] for v in db.values() if v['status']=='hypothesis'))
print('publication commands',sum('--publish' in l for l in Path('build/integ2/commands.txt').read_text(encoding='utf8').splitlines()))
sample={int(r['va'],16):(int(r['bytes']),r['closure']) for r in report if r['result']=='STRICT' and r['lane'] in fixtures}
checks=[x for f in sorted(Path('build/integ2/checks').glob('*.final.json')) for x in json.loads(f.read_bytes()) if x['status']=='STRICT']
assert len(sample)==len(checks)==149 and {x['va']:(x['size'],x['closure']) for x in checks}==sample
classes=collections.defaultdict(list)
for x in checks:
    deps={(d['source'],d['name'],d['va']) for d in x['dependencies'] if d['source'] in ('hypothesis','object-bss')}
    assert bool(deps)==(x['closure']=='pending-binding')
    kinds={d[0] for d in deps}
    label='closed' if not deps else 'both' if len(kinds)>1 else 'BSS' if 'object-bss' in kinds else 'hypothesis'
    classes[label,'multiple' if len(deps)>1 else str(len(deps))].append(x['size'])
write(out/'wave_dependencies.csv','kind direct_obligations functions bytes',[(a,b,len(v),sum(v)) for (a,b),v in sorted(classes.items())])
