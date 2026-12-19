import sys,subprocess,json,concurrent.futures as cf
from pathlib import Path
sys.path.insert(0,'tools')
import xref
idx=xref.Index()
syms=json.load(open('config/symbols.json'))['symbols']
def run(tool,arg):
    return json.loads(subprocess.check_output([sys.executable,'tools/'+tool+'.py',arg]))
def symbol(n):
    r=json.loads(subprocess.check_output([sys.executable,'tools/symbols.py','show',n]))
    a=int(r['va'],16)
    sites=[s for s in idx.sites if idx.img.u32_va(s)==a]
    assert r['witness']['site'] in sites
    return dict(symbol=r,sites={f'{s:08x}':idx.owner(s) for s in sites},original=idx.img.read_va(a,24).hex() if idx.img.section_at_rva(a-idx.img.image_base).filesize else 'BSS',reader=idx.owner(r['witness']['site']))
with cf.ThreadPoolExecutor(4) as p:
    rows=list(p.map(symbol,[n for n,r in syms.items() if r['kind']=='data' and r['status']=='hypothesis']))
    readers=sorted(set(r['reader'] for r in rows))
    data=dict(zip(readers,p.map(lambda va:run('xref',va),readers)))
for row in rows:
    r=row['symbol']
    assert any(int(x['site'],16)==r['witness']['site'] and x['target']==r['va'] for x in data[row['reader']]['data'])
    print(r['name'],r['va'],row['original'],row['sites'])
Path('research/bind1/evidence.json').write_text(json.dumps(rows,indent=1))
