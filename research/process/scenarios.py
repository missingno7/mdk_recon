"""Run last, python -I research/process/scenarios.py. Counterfactuals, never accepted progress."""
from pathlib import Path
import csv,collections,json,subprocess
p=Path('research/process')
def read(f):return list(csv.DictReader(open(p/f,encoding='utf8')))
def dump(f,rows):
    with (p/f).open('w',encoding='utf8',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
s=read('sessions.csv')
b={r['group']:float(r['usd']) for r in read('budget.csv')}
u=b['pilot']+b['wave1'];i=b['integ1']+b['integ2'];cost=u+i
size=52277
rate=cost*1024/size
ph=collections.Counter()
for r in read('phases.csv'):ph[r['phase']]+=float(r['usd'])
sample=ph['total']
cache_shrink=sum(4000*((8 if r['model']=='astra' else 2)*(1+.05*(int(r['ticks'])-3)))/1e6 for r in s if r['lane'] in ('core06','core11','core21','render04','core28'))
cases=[]
def what(name,saved=0,extra=0,gain=0):
    new=(cost-saved+extra)*1024/(size+gain)
    cases.append(dict(scenario=name,base_usd=cost,base_bytes=size,save_usd=round(saved,5),spend_usd=extra,gain_bytes=gain,usd_kib=round(new,4),drop_usd_kib=round(rate-new,4)))
what('baseline')
what('report -50%, friction -50%',u*.5*(ph['report']+ph['friction'])/sample)
what('4000 fewer retained tokens',u*cache_shrink/sample)
what('reviewed mechanical 25%, cost 1/16',i*.25*15/16)
what('skip 1 unproductive average wave1 lane',b['wave1']/8)
what('save 10% search+iterate',u*.1*(ph['search']+ph['iterate'])/sample)
what('recover keys plus muse5 pool at 10 USD',extra=10,gain=3909+4216)
what('keys only at 10 USD',extra=10,gain=3909)
what('neither at 10 USD',extra=10)
what('skip one wave1 mean lane and lose mean output',b['wave1']/8,gain=-23421/8)
what('one avoided retry at 1 USD',1)
what('one extra launch at 1 USD',extra=1)
dump('scenarios.csv',cases)
print([(r['scenario'],r['drop_usd_kib']) for r in cases])
units={'keys_self_pointer':3909,'muse5_peer_repair':4216,'movie_profile':3167,'switch_pair':1300,'signed_indexed_sites':1040,'holds_and_tail':552,'movie_abi':311,'patch':0,'airstrike_diagnostic_only':0}
dump('ceilings.csv',[dict(item=k,conditional_public_bytes=n,break_even_at_full_yield_usd=round(rate*n/1024,3),break_even_at_half_yield_usd=round(rate*n/2048,3)) for k,n in units.items()])
for k,v in units.items():print(k,v,round(rate*v/1024,2))
d=collections.defaultdict(list)
for r in read('checkpoint.csv'):d[r['group']].append(int(r['size']))
dump('closure.csv',[dict(group=k,functions=len(v),size=sum(v)) for k,v in d.items()])
# A dated cohort can be reproduced without reading logged prompts or the supervisor transcript.
at_decision=list(csv.DictReader(subprocess.check_output(['git','show','bc5dc6b:research/efficiency/lanes.csv']).decode('utf8').splitlines()))
for model in ['sol','astra']:
    lanes=[r for r in at_decision if r['model'].endswith(model)]
    c=sum(float(x['usd']) for x in s if x['lane'] in {r['lane'] for r in lanes})
    v=sum(int(r['lane_strict_bytes']) for r in lanes)
    print(model,len(lanes),round(c,4),v,round(c*1024/v,4))
for name in ['core06','core11','core21','render04','core28']:
    a=next(x for x in s if x['lane']==name)
    t=[r for r in read('coded.csv') if r['lane']==name]
    assert all(int(a[k])==sum(int(r[k]) for r in t) for k in ('input','cached','output'))
    assert abs(float(a['usd'])-sum(float(r['usd']) for r in t))<.00001
assert sum(len(v) for v in d.values())==356 and sum(map(sum,d.values()))==59960
assert sum(r['kind']=='func' for r in read('targets.csv'))==116
print('sample and checkpoint checks passed')
