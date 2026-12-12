"""Reproduce full-TU fixture diagnostics from root, in isolated scratch."""
from pathlib import Path
import sys,os,shutil,csv,json,subprocess
sys.dont_write_bytecode=True
sys.path.insert(0,'tools')
B=Path('build/ss').resolve()
R=Path('research/stackslots')
os.environ['MDK_SCRATCH']='build/ss'
import compare,cc,gate,symbols,capstone
lanes={'fan':'core14','streamer':'core05','strikean':'core20','endlev':'prdb','3d_sound':'psnd'}
targets={'fan':['FAN_CheckFan','FAN_HandleFans'],'streamer':['STREAMER_Draw2'],'strikean':['airstrike_anim'],'endlev':['ENDLEV_HandleDamp'],'3d_sound':['SOUND_ProcessConicSound']}
def configure(stem):
    lane=Path('candidates')/lanes[stem]
    tu='src/main/'+stem+'.c'
    places=lane/(stem+'.placements.json')
    if stem=='3d_sound': places=lane/'placements.json'
    if stem=='endlev':
        places=B/'endlev.json'
        places.write_text(json.dumps({r['name']+'_':r['va'] for r in csv.DictReader((lane/'functions.csv').open()) if r['tu']==tu}))
    return lane,tu,places
def runtry(stem,src,label):
    lane,tu,places=configure(stem)
    cmd=['python','-B','tools/try.py',str(src),'--tu',tu,'--placements',str(places),'--test-symbols',str(lane/'bindings.json'),'--stack-summary']
    result=subprocess.run(cmd,capture_output=True,text=True,env=dict(os.environ,MDK_SCRATCH='build/ss'))
    (B/(label+'.txt')).write_text(subprocess.list2cmdline(cmd)+'\n'+result.stdout+result.stderr)
    if result.stderr:print(result.stderr)
    assert 'TEST ONLY' in result.stdout
    shutil.copyfile(B/'try.json',B/(label+'.json'))
    report=json.loads((B/'try.json').read_text())
    assert report['tu']==tu and report['source_sha256']==cc.sha256_file(src)
    return report
def setup(stem):
    lane,tu,places=configure(stem)
    src=B/stem/(stem+'.c')
    src.parent.mkdir(exist_ok=True,parents=True)
    for h in lane.glob('*.h'):shutil.copyfile(h,src.parent/h.name)
    shutil.copyfile(lane/src.name,src)
    runtry(stem,src,stem+'.before')
    if stem=='strikean':
        src=src.with_name('stack.c')
        # Reconstruct the lane's seven-displacement control even after build cleanup.
        text=(lane/'strikean.c').read_text().replace(
            '            if (pause_enabled && (pause_button || (pause_key | escape_key)) && menu_mode != 6) {',
            '            int resume_keys;\n            if (pause_enabled &&\n'
            '                (pause_button || (resume_keys = pause_key, resume_keys |= escape_key)) &&\n'
            '                menu_mode != 6) {')
        src.write_bytes(text.rstrip().encode('ascii')+b'\r\n')
        runtry(stem,src,'stack.before')
    ctx=gate.context(symbols.ledger())
    for name,r in json.loads((lane/'bindings.json').read_text())['symbols'].items():
        symbols.bind(ctx[2],name,int(r['va'],16))
    obj=src.with_suffix('.obj')
    rc,log=cc.compile_one(src,obj,as_name=tu[4:])
    assert not rc,log
    mod=compare.object_module(obj)
    rows=compare.Comparison(mod,*ctx,compare.placements([],places,tu),tu).reports()
    for r in rows:
        name=r['name'][:-1]
        if name not in targets[stem]:continue
        print(name,r['status'],r['problems'])
        a,b=r['want'],r['got']
        assert len(a)==len(b)
        mask=set(r['fields'])
        (B/(name+'.want')).write_bytes(a)
        (B/(name+'.mask')).write_text(json.dumps(sorted(mask)))
        md=capstone.Cs(3,4)
        md.detail=True
        lines=[]
        prefix=28 if name=='FAN_CheckFan' else 0
        for i,j in zip(md.disasm(a[prefix:],prefix),md.disasm(b[prefix:],prefix)):
            if 'ebp' in i.op_str or i.bytes!=j.bytes:
                lines.append('%03x %s %-38s %s'%(i.address,i.mnemonic,i.op_str, j.op_str if i.bytes!=j.bytes else ''))
        (B/(name+'.asm')).write_text('\n'.join(lines))
if __name__=='__main__':
    for s in sys.argv[1:] or lanes:setup(s)
