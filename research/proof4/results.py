from rank import *
import promote
trial=read(b/'trial.json')
assert set(before)==set(trial)
assert promote.baseline()==read(out/'baseline.json')
a=read(b/'before-d39.json')
c=read(b/'trial-d39.json')
assert a['records']==c['records']==symbols.ledger()['D39']
ids=rows(out/'identities.csv')
offer={r['name'] for r in read(out/'amend.json')}
assert offer=={r['symbol'] for r in ids if r['proposed_status']=='confirmed'}
tier={r['symbol'] for r in ids if r['strength']=='A'}
uses=rows(out/'uses.csv')
assert {r['symbol'] for r in ids}==set(s.values())=={r['symbol'] for r in rows(out/'cross.csv')}
assert {(r['symbol'],r['seed']) for r in ids}=={(r['symbol'],r['site']) for r in uses if r['seed']=='True'}
assert all(r['evidence']==next(i['evidence'] for i in ids if i['symbol']==r['name']) for r in read(out/'amend.json'))
assert rows(out/'ranked.csv')==[{k:str(v) for k,v in x.items()} for x in ranked]
assert {r['consumer'] for r in rows(out/'withheld.csv')}=={v for v,u in needs.items() if u&d39.keys()}
assert {t for t,r in d39.items() if not r['users'] or any('failure' in u for u in r['users'].values())}=={r['tu'] for r in rows(out/'placements.csv')}
def stats(vs):return dict(functions=len(vs),bytes=sum(before[v]['size'] for v in vs))
remaining={};changes=[]
for v,x in before.items():
    y=trial[v]
    assert all(x[k]==y[k] for k in ('name','tu','size'))
    pre=needs.get(v,set())
    post={s[r['va']] if r['source']=='hypothesis' else y['tu'] for r in y['deps'] if r['source'] in ['hypothesis','object-bss']}
    assert post==pre-offer and bool(post)==(y['closure']=='pending-binding')
    if post:remaining[v]=post
    if pre:
        changes.append(dict(va=v,name=x['name'],tu=x['tu'],size=x['size'],before=x['closure'],trial=y['closure'],
            cleared='|'.join(sorted(pre-post)),remaining='|'.join(sorted(post)),strong_alone=pre<=tier))
write('transitions.csv',changes)
write('remaining.csv',make(remaining))
def sites(proof):
    return {(t,q['site']):q for t,d in proof['placements'].items() for q in d['fields']}
base=sites(a);new=sites(c)
assert all(new[k]==r for k,r in base.items())
extra=[dict(tu=t,site='%08x'%p,symbol=new[t,p]['symbol'],reader='%08x'%new[t,p]['reader'],offset=new[t,p]['offset']) for t,p in sorted(new.keys()-base.keys())]
if extra:write('projected-fields.csv',extra)
def groups(d):
    return {key:stats([v for v,u in d.items() if bool(u&d39.keys())==bs and bool(u-d39.keys())==hyp]) for key,bs,hyp in [('BSS_only',1,0),('both',1,1),('identity_only',0,1)]}
lead={v for r in rows(out/'leads.csv') for v in r['potential_users'].split()}
win={v for v,r in remaining.items() if r=={'src/share/winsound.c'} and v!='0046eeb0'}
assert len(win)==4
assert set(win)=={'0046ec98','0046ed58','0046edb8','0046ee28'}
summary=dict(actual_before=read(out/'before-metrics.json'),dry_trial=read(out/'trial-metrics.json'),
    delta=stats(set(needs)-remaining.keys()),A_only_arithmetic=stats([v for v,u in needs.items() if u<=tier]),
    proposed=collections.Counter(r['kind'] for r in ids if r['symbol'] in offer),grades=collections.Counter(r['strength'] for r in ids),
    before=groups(needs),after=groups(remaining),D39_extra_fields=len(extra),D39_changed_records=0,
    speculative_winsound=stats(win),conditional_lead_consumers=stats(lead),leads_without_other_deps=stats([v for v in lead if len(needs[v])==1]),
    with_separate_span_review_only_if_accepted=stats([v for v in trial if v not in remaining or v in win]))
print(json.dumps(summary,indent=2))
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
