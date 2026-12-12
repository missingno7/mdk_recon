"""Run after costs.py and debt.py. Hand-tagged tick ranges refer to the five frozen first passes only."""
from pathlib import Path
import csv,collections,subprocess,re,json,statistics,datetime
p=Path('research/process')
def read(f):return list(csv.DictReader(open(f,encoding='utf8')))
def dump(f,rows):
    with (p/f).open('w',encoding='utf8',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def git(f):
    b=subprocess.check_output(['git','show','bc9de12:'+f])
    try:return b.decode('utf8')
    except UnicodeDecodeError:return b.decode('cp1252')
def indices(s):
    for interval in s.split():
        a,*b=map(int,interval.split('-'))
        yield from range(a,(b or [a])[0]+1)
# Exclusive estimates. First three ticks include initial prompt and first doc outputs.
# Remaining ticks assigned to dominant operation based on command review. Errors override
# after onboarding. Batch cost may include successful work and diagnostics.
tags={
'core06':['4-15 19 29 32 37 43 46 58 65 80-87 89','16-18 25 88','21-24 26-28 30-31 33-35 38-42 44-45 47-50 52-56 59-62 66-79 90','36 51 57 63-64 91-93','94-103'],
'core11':['4-15 17 25 30 55-56 59','16 18 50-52 57-58','19-24 26-28 31-38','29 39-49 53-54 60-63','64-72'],
'core21':['4-17 20-21 23 35-36 38 41-42 44 47 51-52 57 59 61-62 65 67-68 75 79 82 90-91 93','18 22 24 28 31 94','19 25-27 29-30 33 37 39-40 43 45-46 48-50 53-54 58 63-64 66 69-70 72-74 80-81 83-89 92','32 34 55-56 60 71 76-78 95-98 100-101','99 102-106'],
'render04':['4-11 13 18-20 22-23 25-27 31 34 36-37 40 43 45-49 51 54 57 68 74','12 14','15-17 21 24 28-29 32-33 38-39 41-42 44 52 59-65 71','30 35 50 53 55-56 58 66-67 72-73','69-70 75-81'],
'core28':['4-12 14-17 20-21 33 36-37 43 45','18','13 19 22 30-31 34-35 38 48-50','23-29 39-42 44 46-47','32 51-55']}
ticks=read(p/'ticks.csv'); phases=[]
for lane,spans in tags.items():
    coded={n:k for k,s in zip(['search','draft','iterate','proof','report'],spans) for n in indices(s)}
    t=[r for r in ticks if r['lane']==lane]
    for r in t:
        n=int(r['tick'])
        r['error_signal']=int(r.pop('signal')=='friction')
        r['phase']='onboard' if n<=3 else 'friction' if r['error_signal'] else coded[n]
    for k in ['onboard','search','draft','iterate','proof','report','friction','total']:
        sel=[r for r in t if k=='total' or r['phase']==k]
        phases.append(dict(lane=lane,phase=k,ticks=len(sel),errors=sum(r['error_signal'] for r in sel),**{a:sum(int(r[a]) for r in sel) for a in ('input','cached','output')},usd=round(sum(float(r['usd']) for r in sel),5)))
    print(lane,[r['usd'] for r in phases[-8:]],'errors',phases[-1]['errors'])
dump('phases.csv',phases);dump('coded.csv',ticks)
sessions=read(p/'sessions.csv'); S={r['lane']:r for r in sessions}
assert len(S)==len(sessions)
data=git('research/efficiency/lanes.csv').splitlines()
raw=list(csv.DictReader(data,restkey='extra'))
for row in raw:
    if 'extra' in row:row['note']+=','+','.join(row.pop('extra'))
wave1=set('core01 core04 core05 core07 core14 core16 core19 core20'.split())
pilot=set('psnd palloc pmem pgif prdb popt'.split())
wave2=set('core02 core06 core08 core09 core10 core11 core13 core17 core21 render01 platform01 movie01'.split())
lanes={r['lane'] for r in raw}
def group(l):
    if l in wave1:return 'wave1'
    if l in wave2:return 'wave2'
    if l in pilot:return 'pilot'
    if l in lanes:return 'wave3'
    if l.endswith('-pass2'):return 'pass2'
    if l.startswith('integ'):return l
    return 'infra' if l=='infra' else 'research'
def dollars(rows):return sum(float(r['usd']) for r in rows)
def rate(cost,b):return round(cost*1024/b,4) if b else None
budget=[]
for k in sorted(set(map(group,S))):
    sel=[r for l,r in S.items() if group(l)==k]
    budget.append(dict(group=k,sessions=len(sel),open=sum(r['end']=='open' for r in sel),usd=round(dollars(sel),5)))
print(budget,round(dollars(sessions),4));dump('budget.csv',budget)
A=collections.Counter();B=collections.Counter();V=read('build/integ2/functions.csv')
for r in V:
    B[r['lane']]+=int(r['bytes'])
    if r['result']=='STRICT':A[r['lane']]+=int(r['bytes'])
assert sum(A.values())==52277
for r in read(p/'checkpoint.csv'):
    if Path(r['tu']).stem in {'col_lut','error','pause','ray_test','state_scale','tr_pick'}:
        A['core06' if 'tr_pick' in r['tu'] else 'core02']+=int(r['size'])
stats=[]
for r in raw:
    l=r['lane'];s=S[l]; cost=float(s['usd']); gross=int(r['lane_strict_bytes'])
    # keep the raw mixed proxy separate from incremental results
    b=gross-(733 if l=='core17' else 0)
    tu=len(re.findall(r'^\|\s*[^|]+\|[^|]*\|\s*00[0-9a-f]{6}\s*\|',git('docs/briefs/'+l+'.md'),re.M|re.I))
    stats.append(dict(lane=l,model=s['model'],wave=group(l),tu_rows=tu,assignment=int(r['lane_bytes']),inventory_wave1=B[l] or '',proxy_gross=gross,proxy_net=b,usd=cost,usd_proxy_kib=rate(cost,b),accepted356=A[l] if l in wave1|{'core02','core06'} else '',usd_accepted_kib=rate(cost,A[l]),note=r['note']))
dump('lanes.csv',stats)
agg=[]
for name,sel in [('wave1',wave1),('wave2-astra',{l for l in wave2 if l.startswith('core')}),('wave2-sol',{l for l in wave2 if not l.startswith('core')}),('wave3-render',{l for l in lanes if l.startswith('render') and l!='render01'}),('wave3-large-sol',lanes-wave1-wave2-{'core24'}-{l for l in lanes if l.startswith('render')}),('wave1-1to3',{r['lane'] for r in stats if r['wave']=='wave1' and r['tu_rows']<=3}),('wave1-4plus',{r['lane'] for r in stats if r['wave']=='wave1' and r['tu_rows']>3})]+[(m,{l for l in lanes if S[l]['model']==m}) for m in ['sol','astra','terra']]:
    x=[r for r in stats if r['lane'] in sel]
    if not x:continue
    cost=dollars(x); b=sum(r['proxy_net'] for r in x); gross=sum(r['proxy_gross'] for r in x)
    a=sum(A[l] for l in sel) if sel<=wave1 else 0
    agg.append(dict(group=name,n=len(x),usd=round(cost,5),assigned=sum(r['assignment'] for r in x),gross=gross,net=b,gross_rate=rate(cost,gross),net_rate=rate(cost,b),accepted=a or '',accepted_rate=rate(cost,a),minutes_median=statistics.median(float(S[l]['minutes']) for l in sel)))
    print(list(agg[-1].values()))
dump('cohorts.csv',agg)
def dt(t):return datetime.datetime.fromisoformat(t)
lags=[]
for seq,work,commit in [(1,pilot,'7afc707'),(2,wave1,'6219d29'),(3,wave2-{'movie01'},None)]:
    start=dt(S['integ'+str(seq)]['start'])
    for l in sorted(work):
        end=dt(S[l]['end']); pub=dt(subprocess.check_output(['git','show','-s','--format=%cI',commit]).decode().strip()) if commit else None
        lags.append(dict(lane=l,round=seq,minutes_to_start=round((start-end).total_seconds()/60,2),minutes_to_commit=round((pub-end).total_seconds()/60,2) if pub else ''))
    print('lag',seq,[statistics.median(r[k] for r in lags if r['round']==seq and r[k]!='') for k in (['minutes_to_start','minutes_to_commit'] if commit else ['minutes_to_start'])])
dump('lags.csv',lags)
for k in set(r['phase'] for r in ticks):
    x=[r for r in ticks if r['phase']==k];print(k,len(x),round(dollars(x),3),sum(int(r['output']) for r in x))
print('cached usd',sum(int(r['cached'])*(.4 if r['lane'].startswith('core0') or r['lane'] in ('core11','core21') else .1) for r in ticks)/1e6)
