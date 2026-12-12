"""Replay from repo root with python -B. Each row is a whole-TU try, never a promotion."""
from pathlib import Path
import os, sys, subprocess, shutil, json, csv, difflib, hashlib
R=Path('research/helpers')
B=Path('build/helpers')
os.environ['MDK_SCRATCH']=str(B)
sys.path.insert(0,'tools')
from common import load_json, sha256_file
import gate,symbols,cc
img,inventory,_=gate.context(symbols.ledger())
# stem: lane, subfolder, addresses to follow
jobs={
'optd3d':('render03','d3d','476804 476afc'),
'strikean':('core20','main','4398f0 439d70'),
'cyl_coll':('core20','share','4093e0 409680'),
'drawbsp':('render07','main','40bddc'),
'xform3d':('core07','share','46dcd4 46dd38 46e1e8'),
'stream':('core29','main','434838 4366f4 436828'),
'fall_3d':('core26','main','4123e8'),
'tr_bull':('core24','main','462708'),
'traverse':('core27','main','417ee8'),
'tr_alien':('core25','main','43af28 43f370'),
'muse5':('core21','main','4779e0'),
'draw_tri':('render09','main','40e770')}
def csvwrite(p,rs):
    with open(p,'w',encoding='utf-8',newline='') as h:
        w=csv.DictWriter(h,fieldnames=rs[0])
        w.writeheader()
        w.writerows(rs)
def paths(stem,live=False):
    lane,folder,_=jobs[stem]
    d=(Path('candidates') if live else B/'input')/lane
    return d,d/(stem+'.c'),f'src/{folder}/{stem}.c',d/('placements.json' if stem=='muse5' else stem+'.placements.json')
def snapshot():
    for stem in jobs:
        d,src,tu,pl=paths(stem,True)
        w=paths(stem)[0]
        w.mkdir(parents=True,exist_ok=True)
        for f in [src,*d.glob('*.h'),pl,d/'bindings.json']:
            if f.exists():shutil.copyfile(f,w/f.name)
def dest(stem,phase):
    # tr_bull uses ../../src paths. Preserve its include nesting depth.
    return B/phase/stem/(stem+'.c')
def copy(stem,phase,content):
    d,src,tu,_=paths(stem)
    out=dest(stem,phase)
    out.parent.mkdir(exist_ok=True,parents=True)
    for h in d.glob('*.h'):shutil.copyfile(h,out.parent/h.name)
    out.write_text(content,encoding='utf-8')
    return out
def replay(stem,phase):
    d,src,tu,pl=paths(stem)
    if phase!='base':src=dest(stem,phase)
    if stem=='tr_bull':
        for h in src.parent.glob('*.h'):shutil.copyfile(h,B/h.name)
        shutil.copyfile(src,B/src.name)
        src=B/src.name
    od=B/phase
    od.mkdir(exist_ok=True,parents=True)
    for fx in ([False,True] if (d/'bindings.json').exists() else [False]):
        key=stem+('.fixture' if fx else '')
        cmd=[sys.executable,'-B','tools/try.py',str(src),'--tu',tu,'--profile','base','--placements',str(pl),'--segments','--diff','--hide-unresolved']
        if fx:cmd.extend(['--test-symbols',str(d/'bindings.json')])
        receipt=B/'try.json'
        if receipt.exists():receipt.unlink()
        with (od/(key+'.txt')).open('wb') as h:
            a=subprocess.run(cmd,stdout=h,stderr=subprocess.STDOUT)
        if not receipt.exists():
            print('ERROR',phase,key,(od/(key+'.txt')).read_text(errors='replace')[-600:],flush=True)
            continue
        r=load_json(receipt)
        assert r['source_sha256']==sha256_file(src)
        shutil.copyfile(receipt,od/(key+'.json'))
        print(phase,key,len(r['rows']),[(x['name'],x['size'],x['status']) for x in r['rows'] if x['va'] in targets(stem)],flush=True)
def targets(stem):return [int(x,16) for x in jobs[stem][2].split()]
if __name__=='__main__':
    if sys.argv[1]=='snapshot':snapshot()
    else:
        for s in sys.argv[2:] or jobs:replay(s,sys.argv[1])
