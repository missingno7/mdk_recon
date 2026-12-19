"""Inventory of independent D39 PUBLIC starts for the pending functions.
Use the verifier's own authorized anchors. This does not suppress any order veto."""
import json,sys,csv
from pathlib import Path
sys.path.insert(0,'tools')
from object_data import bss_witness
root=Path('research/bind2')
rows=json.loads((root/'after.json').read_text())['placements']
with (root/'withheld.csv').open('w',newline='') as fp:
    writer=csv.writer(fp)
    writer.writerow(['tu','reader','public','gate_failure','surviving_offsets_hex','pair_sites_hex'])
    for tu,r in rows.items():
        for va,u in r['users'].items():
            if 'failure' not in u: continue
            fields=[f for f in r['fields'] if f.get('anchor') and f['reader']!=int(va,16)]
            offsets=sorted({f['offset'] for f in fields})
            pair=[]
            if len(offsets)>=2 and offsets[0]==0:
                bss_witness(fields,evidence=pair)
                print(tu,u['name'],[hex(f['site']) for f in pair])
            writer.writerow([tu,va,u['name'],u['failure'],' '.join('%x'%x for x in offsets),' '.join('%x'%f['site'] for f in pair)])
