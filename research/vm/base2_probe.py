"""Repeat size and case-local experiments under base with trailing -d2."""
import csv
import time
from skeleton import OUT, source, cc
from measure import pair
import homes_probe

flags = cc.profile('base')['flags'] + ['-d2']
rows = []
OUT.mkdir(exist_ok=True,parents=True)
for n, repeat in [(12,1),(32,1),(252,5)]:
    elapsed = []
    for size in (n,n+1):
        stem = f'w{size}x{repeat}'
        src = OUT/(stem+'.c')
        src.write_text('\n'.join(source(size,repeat))+'\n')
        start = time.perf_counter()
        rc, log = cc.compile_one(src,OUT/(stem+'.obj'),flags,as_name='main/scale.c')
        if rc:
            raise RuntimeError(log)
        elapsed.append(round(time.perf_counter()-start,3))
    row = pair('w',n,repeat)
    row.update(seconds_before=elapsed[0],seconds_after=elapsed[1])
    rows.append(row)
    print(row,flush=True)
with open('research/vm/base2_probes.csv','w',newline='') as f:
    writer = csv.DictWriter(f, fieldnames=rows[0])
    writer.writeheader()
    writer.writerows(rows)
homes_probe.main('w', flags, 'base2_homes.csv')

