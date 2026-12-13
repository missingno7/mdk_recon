# free re-check: every lane candidate whose TU still has unaccepted bytes, compiled under current rules
import csv,glob,os,subprocess,sys,re,json
cov={r['tu']:r for r in csv.DictReader(open('build/tu_coverage.csv'))}
tus={t['tu_name']:t for t in csv.DictReader(open('research/tumap/tus.csv'))}
out=open('build/recheck.csv','w',newline='')
w=csv.writer(out); w.writerow(['lane','tu','strict','rn','diff','accepted_fn','fn'])
for c in sorted(glob.glob('candidates/*/*.c')):
    lane=c.split(os.sep)[1] if os.sep in c else c.split('/')[1]
    stem=os.path.basename(c)[:-2]
    if stem not in cov or int(cov[stem]['remaining'])<=0: continue
    pl=c[:-2]+'.placements.json'
    if not os.path.exists(pl): continue
    d=os.path.dirname(tus[stem]['path'].replace('../mdksrc/','src/')) if 'path' in tus[stem] else None
    src=[p for p in glob.glob(f'src/*/{stem}.c')]
    tu=src[0] if src else 'src/main/'+stem+'.c'
    env=dict(os.environ,MDK_SCRATCH='build/recheck/'+lane)
    r=subprocess.run([sys.executable,'-B','tools/loop.py',c,'--tu',tu,'--placements',pl,'--first','0'],capture_output=True,text=True,env=env)
    t=r.stdout+r.stderr
    m=re.search(r"\{[^}]*\}",t); dct=eval(m.group(0)) if m else {}
    w.writerow([lane,stem,dct.get('STRICT',0),dct.get('RELOC_NORMALIZED',0),dct.get('DIFF',0),cov[stem]['acc_fn'],cov[stem]['fn']]); out.flush()
