"""Aggregate completed controls. Oracle bytes always come from the pinned PC executable."""
import sys
sys.path.insert(0,'research/deadroot')
from evidence import *
img=pe.load()
tests=[]
for dataset in ('controls','shape','span'):
    for k,v in read('deadroot/'+dataset).items():
        peers=[r for r in v['rows'] if r['name']!='tcmd_alien_']
        assert len(peers)==26
        passed=v['status']=='STRICT' and v['data_ok'] and v['peer_ok']
        if passed:assert v['size']==103868 and v['resolved']==1678 and v['missing']==0 and all(r['status']=='STRICT' for r in peers)
        row=dict(dataset=dataset,trial=k)
        for op,va,n in [('56',0x4422d1,14),('186',0x443263,13)]:
            s=v['sites'][op]
            exact=''.join(h for h,i in s['next']).startswith(img.read_va(va,n).hex())
            if passed:assert exact
            row['window'+op]='same' if exact else 'cmp only' if s['same_cmp'] else 'different'
            row['after'+op]=s['next'][int(s['same_cmp'])][1]
        row.update(bytes=v['size'],interpreter='UNRESOLVED' if v['status']=='DIFF' else v['status'],peer_strict=sum(r['status']=='STRICT' for r in peers),peer_ledger=v['peer_ok'],data=v['data_ok'],all_pass=passed)
        tests.append(row)
        print(k,row['window56'],row['window186'],row['bytes'],row['peer_strict'],passed)
with (out/'trials.csv').open('w',newline='') as fp:
    w=csv.DictWriter(fp,fieldnames=tests[0])
    w.writeheader()
    w.writerows(tests)
print('totals',len(tests),sum(r['all_pass'] for r in tests),sum(r['interpreter']=='STRICT' for r in tests))
print('same locally',sum(r['window56']==r['window186']=='same' for r in tests))

