import json,sys
from pathlib import Path
for t,r in json.load(open('research/bind2/'+(sys.argv[1] if len(sys.argv)>1 else 'before')+'.json'))['placements'].items():
    b=r.get('base',0)
    fail=[u['failure'] for u in r['users'].values() if 'failure' in u]
    print('%-15s %06x-%06x %2d %s %d/%d'%(Path(t).stem,b,b+r['size'],r['alignment'],str(r.get('excess',0)).rjust(6),len(fail),len(r['users'])),len(set(f['offset'] for f in r['fields'] if f.get('anchor'))),','.join(set(fail+r['errors']))[:90])
