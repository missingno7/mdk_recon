"""Build a promote batch manifest: pubmk.py OUT tu=name@va ... (existing claims kept)."""
import json,glob,subprocess,sys
out=sys.argv[1]; adds={}
for a in sys.argv[2:]:
    tu,rest=a.split('=',1); n,va=rest.rsplit('@',1); adds.setdefault(tu,{})[n]=va
r=json.load(open('recovery.json'))
s2=json.load(open('config/symbols.json')); s2=s2.get('symbols',s2)
alias={a:n for n,v in s2.items() if isinstance(v,dict) for a in v.get('aliases',[])}
func={int(v['va'],16):n for n,v in s2.items() if isinstance(v,dict) and v.get('kind')=='func' and v.get('status')=='confirmed' and v.get('va')}
revs={}
for f in sorted(glob.glob('build/integ*/manifest*.json'))+sorted(glob.glob('build/integ*/batch*.json'))+sorted(glob.glob('research/*/publish_manifest.json'))+sorted(glob.glob('research/*/*/publish_manifest.json'))+sorted(glob.glob('research/*/repin_manifest.json')):
    try: d=json.load(open(f))
    except: continue
    for t in d.get('tus',[]): revs[t['tu']]=(t.get('reviewed',{}),t.get('imply',True))
tus=[]
for tu,new in adds.items():
    at={k:f['va'] for k,f in r['tus'].get(tu,{'functions':{}})['functions'].items()}; at.update(new)
    rv,imp=revs.get(tu,({},True)); nr={}
    for k,v in rv.items():
        if int(v,16) in {int(x,16) for x in at.values()}: continue  # the function is claimed under its own name now
        b=k.rstrip('_'); c=alias.get(b) or (func.get(int(v,16),b) if b not in s2 else b)  # an old manifest may hold a name from before the function was identified
        nr[c+k[len(b):]]=v
    item={'tu':tu,'at':at,'reviewed':nr,'imply':imp}
    prof=r['tus'].get(tu,{}).get('profile')
    if prof and prof!='base': item['profile']=prof  # keep the TU's accepted compiler profile (e.g. msvc42)
    tus.append(item)
b=json.loads(subprocess.check_output(['python','tools/promote.py','--base']))
json.dump({'base':b.get('base',b),'tus':tus},open(out,'w'),indent=1)
