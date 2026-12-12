"""Read back emitted files and check complete, disjoint ownership against the installed inventory."""
import csv,json,hashlib
from pathlib import Path
from collections import Counter
root=Path('research/tumap')
def read(name):
    with (root/(name+'.csv')).open(encoding='utf-8-sig',newline='') as h:
        records=list(csv.DictReader(h))
    assert all(None not in row and None not in row.values() for row in records)
    return records
def size(rows):return sum(int(r['bytes']) for r in rows)
def spans(rows):return [(r['va'],r['end'],r['kind'],int(r['bytes'])) for r in rows]
def interval(row,start='first_va',end='end_va'):
    return [f for f in fs if row[start]<=f['va']<row[end]]
source=Path('config/functions.json').read_bytes()
summary=json.loads((root/'summary.json').read_text())
assert hashlib.sha256(source).hexdigest()==summary['inventory_sha256']
expected=[(f['va'],f['end'],f['kind'],f['size']) for f in json.loads(source)['functions'] if f['kind'] in ('function','asm-candidate')]
fs,ts,ls,ms=map(read,['functions','tus','lanes','milestones'])
assert spans(fs)==expected
assert all(x['end']<=y['va'] for x,y in zip(fs,fs[1:]))
assert size(ts)==size(ls)==size(fs)==summary['bytes']
assert Counter(t['tu_name'] for t in ts)==Counter(set(f['tu_name'] for f in fs))==Counter(t for l in ls for t in l['tus'].split())
assert len(set(l['lane'] for l in ls))==len(ls)
for t in ts:
    units=interval(t)
    assert units[0]['va']==t['first_va'] and units[-1]['end']==t['end_va']
    assert int(t['object_start_hint'],16)<=int(t['first_va'],16)
    assert size(units)==int(t['bytes']) and len(units)==int(t['n_functions'])
    assert all(f['tu_name']==t['tu_name'] and f['lane']==t['lane'] for f in units)
    assert {r['direct_path'] for r in units if r['direct_path']}==({t['path']} if t['path'] else set())
    assert int(t['end_va'],16)-int(t['first_va'],16)==size(units)+int(t['internal_gap_bytes'])
for a,b in zip(ts,ts[1:]):assert a['end_va']<=b['object_start_hint']
for l in ls:
    members=[f for f in fs if f['lane']==l['lane']]
    assert size(members)==int(l['bytes']) and len(members)==int(l['n'])
    assert {f['tu_name'] for f in members}==set(l['tus'].split())
    assert all((f['kind']=='asm-candidate')==(l['queue']=='asm') for f in members)
    assert all(t['queue']==l['queue'] for t in ts if t['lane']==l['lane'])
    parts=[m for m in ms if m['lane']==l['lane']]
    assert len(parts)==int(l['n_milestones'])
    if size(members)>8192:
        assert len(l['tus'].split())==1
        assert sum((interval(m,'first','end') for m in parts),[])==members
    else:assert not parts
for m in ms:
    rows=interval(m,'first','end')
    assert size(rows)==int(m['bytes']) and len(rows)==int(m['n'])
for r in read('uncertain'):
    assert set(r['units'].split())<={f['tu_name'] for f in interval(r)}
for n in ('mdk95','mdk3dfx'):
    placed=sorted((int(f[n],16),int(f['bytes'])) for f in fs if f[n])
    assert len(placed)==summary['siblings'][n]['unique']
    assert all(a+s<=b for (a,s),(b,_) in zip(placed,placed[1:]))
both=[f for f in fs if f['mdk95'] and f['mdk3dfx']]
covered=[]
for r in read('shared_runs'):
    g=interval(r,'va','end')
    assert len(g)==int(r['n']) and size(g)==int(r['bytes'])
    for n in ('mdk95','mdk3dfx'):
        assert all(int(f[n],16)-int(r[n],16)==int(f['va'],16)-int(r['va'],16) for f in g)
    covered.extend(g)
assert covered==both
paths=read('paths')
assert set(t['path'] for t in ts if t['path'])=={r['path'] for r in paths if r['image']=='mdkd3d'}
for f in ['boundaries','repeat_strings','pools','call_targets']:read(f)
print(f'OK {len(fs)} functions, {size(fs)} bytes, {len(ts)} proposed units, {len(ls)} lanes, {len(ms)} milestones, {len(both)} two-sibling hits')

