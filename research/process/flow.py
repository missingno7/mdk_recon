"""Run python -I research/process/flow.py. Local publication receipts, mtime intervals include idle time."""
import csv,json,statistics,collections,re,datetime
from pathlib import Path
out=Path('research/process')
def save(f,rows):
    with (out/f).open('w',encoding='utf8',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def read(f):return json.loads(Path(f).read_text(encoding='utf8'))
records=[]
for n,limit in [(2,45),(3,20)]:
    folder=Path(f'build/integ{n}')
    prior=read(folder/'initial_recovery.json')['tus']
    accepted={f['va'] for t in prior.values() for f in t['functions'].values()}
    last=None; gaps=[]
    for line in (folder/'commands.txt').read_text().splitlines()[:limit]:
        tu=line.split()[3];stem=Path(tu).stem
        path=folder/'pub'/(stem+'.json')
        t=path.stat().st_mtime
        data=read(path)
        assert 'published '+tu in path.with_suffix('.log').read_text()
        assert tu==data['tu']
        new=[r for r in data['entry']['functions'].values() if r['va'] not in accepted]
        accepted.update(r['va'] for r in new)
        if last:gaps.append(round(t-last,2))
        records.append(dict(round=n,tu=tu,new=len(new),new_bytes=sum(r['size'] for r in new),receipt_utc=datetime.datetime.fromtimestamp(t,datetime.timezone.utc).isoformat(),gap_s=gaps[-1] if last else ''))
        last=t
    print(n,len(gaps)+1,'median gap',statistics.median(gaps),'elapsed minutes',sum(gaps)/60,'first and last 6 medians',statistics.median(gaps[:6]),statistics.median(gaps[-6:]))
save('flow.csv',records)
lanes={r['lane']:r for r in csv.DictReader(open(out/'lanes.csv'))}
def group(tu):
    return next(k for k,stems in {'core02':'col_lut error pause ray_test state_scale','core06':'tr_pick','core08':'optsound','core09':'flic','core10':'message optsave','core11':'keys','core13':'control','core17':'gifread main','core21':'muse5','platform01':'window wininput winkeys winsound wintime'}.items() if Path(tu).stem in stems.split())
subset=[]
for k,r in lanes.items():
    rs=[a for a in records if a['round']==3 and group(a['tu'])==k]
    if not rs:continue
    b=sum(x['new_bytes'] for x in rs)
    subset.append(dict(lane=k,proxy_net=r['proxy_net'],published_increment=b,usd=r['usd'],usd_new_kib=round(float(r['usd'])*1024/b,4) if b else ''))
save('wave2_prefix.csv',subset)
for model in ['astra','sol']:
    sub=[r for r in subset if lanes[r['lane']]['model']==model]
    print(model,len(sub),sum(r['published_increment'] for r in sub),sum(float(r['usd']) for r in sub))
# In-process preaudit is diagnostic only. Count distinct affected publics, no assumed gain.
failure=collections.defaultdict(set)
for line in Path('build/integ3/preaudit.log').read_text(encoding='utf16').splitlines():
    if 'has no HIGHLOW' in line:
        tu,fn,rest=line.split(' ',2)
        for va in re.findall(r'has no HIGHLOW at ([\da-f]{8})',rest):
            failure[tu,va].add(fn)
save('sites.csv',[dict(tu=t,example=v,flagged=len(s),publics=' '.join(sorted(s))) for (t,v),s in sorted(failure.items())])
print('publics reporting site failures',len({(t,f) for (t,v),s in failure.items() for f in s}))
