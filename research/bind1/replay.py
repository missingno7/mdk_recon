"""Dry run only. Preserve every protected extent,
data obligation and D39 consumer. Use the same gate as promote.py, without publishing."""
import sys,json
from pathlib import Path
sys.path.insert(0,'tools')
import symbols,gate,promote,cc
dest=Path('research/bind1')
state=symbols.ledger()
cat=symbols.load()
ctx=gate.context(state,cat)
cc.install(cc.profile()['install'])
def compile_unit(tu):
    return gate.compile_checked(gate.tu_path(tu),tu,state['tus'][tu]['profile'])
def stage(tu,build,movie=False):
    global state,cat,ctx
    # Request exactly the previously accepted public set. In particular do not promote
    # a new check_connect_ claim from the other lane.
    at={n:int(r['va'],16) for n,r in state['tus'][tu]['functions'].items()}
    if tu=='src/main/traverse.c' and '--check-connect' in sys.argv and build[1]['source_sha256']==sha256_file(Path('candidates/bind1/traverse.c')):
        at['check_connect_']=0x41c550
    review={'_movie_timer_elapsed':0x485ba0} if movie else {}
    state,rows,cat=promote.prepare(state,tu,build,at,ctx,cat,reviewed=review)
    ctx=(*ctx[:2],symbols.bindings(*ctx[:2],state,catalog=cat))
def verify(sources):
    _,s,_=promote.verify_proposal(state,sources,cat)
    print('STRICT',len(s),'pending',len(s.pending),'D39',len(s.d39['records']),flush=True)
    return s
from common import sha256_file
base=verify(None) if '--baseline' in sys.argv else None
copies={}
for n in sys.argv[1:]:
    if n.startswith("--"):continue
    tu='src/'+('movie' if n.startswith('mve') else 'main')+'/'+n+'.c'
    path=Path('candidates/bind1')/(n+'.c')
    copies[tu]=path
    stage(tu,gate.compile_checked(path,tu,state['tus'][tu]['profile']),n=='mve_setup')
    print(tu,[(k,r['va'],r['size'],len(r['sites'])) for k,r in state['tus'][tu]['data'].items()],flush=True)
amend=json.loads((dest/'proposal.json').read_text())
cat=symbols.amend(cat,amend,*ctx[:2],state)
after=verify(copies)
for v,(tu,r) in sorted(after.rows.items()):
    def deps(row):
        return {d['name'] for d in row['dependencies'] if d['source'] in ('hypothesis','object-bss')}
    now=deps(r)
    if base is None:
        if tu in copies or r["name"] in ("trun_pickup_","do_bullet_camera_","damp_debug_keys_"):
            if now or r["name"] in ("traversal_action_","trun_pickup_","check_connect_","check_hot_","current_scope_bitmap_","draw_sniper_overlay_","muse5_plane_","draw_bullet_views_","do_bullet_camera_","tmove_bullet_","camera_check_walls_","DAMP_HandleSliding_","traversal_init_","damp_debug_keys_","_movie_mode"): print('%08x'%v,r["name"],sorted(now) or 'closed')
        continue
    before=deps(base.rows[v][1])
    now=deps(r)
    if before!=now: print('%08x'%v,r['name'],sorted(before),'->',sorted(now) or 'closed')
for name in ('main','traverse','tr_damp','gfxtback'):
    for tu,p in after.d39['placements'].items():
        if tu.endswith('/'+name+'.c'):
            print(tu,p['errors'],{v:u.get('failure') for v,u in p['users'].items() if 'failure' in u})
            for v,d in after.d39['records'].items():
                if d['tu']==tu and (v in ('00401cb8','00468db8') or name in ('traverse','gfxtback')):
                    print(tu,v,d['witnesses'])
                    if name in ('traverse','gfxtback'): break
for name in ('_rmstepmovie','_movie_sync_audio','_movie_use_default_mode','event_loop_','push_damp_'):
    print(name,next(r['closure'] for _,r in after.rows.values() if r['name']==name))
# Independently withhold the foreign reader. Exclude every foreign field
# to a newly proposed binding, even as evidence for another symbol.
import object_data
original=symbols.load()
upgraded={symbols.external(x['name'],original[x['name']]) for x in amend}
for name in ('healthIdle','healthRun','bullet_camera_anim','secondary_top','secondary_bottom'):
    rec=original[name]
    reader=int(state['tus'][rec['tu']]['functions'][rec['witness']['public']]['va'],16)
    owner='src/d3d/gfxtback.c' if name.startswith('secondary') else 'src/main/traverse.c'
    part=after.d39['placements'][owner]
    pair=[]
    fields=[f for f in part['fields'] if not (f['external'] and f['symbol'] in upgraded)]
    object_data.bss_witness(fields,None,reader,pair)
    print('independent pair',name,[(hex(f['site']),f['offset']) for f in pair])
for item in amend:
    rec=original[item['name']]
    va=int(state['tus'][rec['tu']]['functions'][rec['witness']['public']]['va'],16)
    r=after.rows[va][1]
    assert r['status']=='STRICT' and all(d['source']!='object-bss' for d in r['dependencies']),item['name']
    assert any(site==rec['witness']['site'] and target==rec['witness']['target'] for site,label,target in r['resolved']), item['name']
print(len(amend),'original witness fields rechecked')
print('DRY RUN ONLY')
