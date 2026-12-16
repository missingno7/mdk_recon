"""bench.py JOBS VERSIONS SEEDS MODES OUT [VA..]: versions to the first exact one.
For the forms.py of commit 48fb2c4; its flags are gone. Use evolve.py for new comparisons."""
import json,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
par,cap,seeds,modes,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4].split(','),sys.argv[5]; only=sys.argv[6:]
C=[(i,c) for i,c in enumerate(json.load(open('build/search_bench/cases.json'))) if not only or str(i) in only]
M={'pool':['--grid','0','--plain'],'free':['--free','--plain'],'grid':['--plain'],'grid2':['--grid','20x16','--plain'],'slots':['--grid','0'],'gslots':[]}
def one(j):
    i,c,s,m=j
    p=subprocess.run([sys.executable,'-B','tools/forms.py',c[0],f'{c[1]}={c[2]}',c[3],c[4],'--minutes','9','--jobs','4','--first','--versions',str(cap),'--seed',str(s),*M[m]],capture_output=True,text=True)
    q=re.search(r': (\d+) versions, best ([\d.]+) .*? (\d+) exact, (\d+)s',p.stdout)
    r=dict(case=i,name=c[1],seed=s,mode=m,n=int(q[1]),best=float(q[2]),hit=int(q[3])>0,secs=int(q[4])) if q else dict(case=i,name=c[1],seed=s,mode=m,error=(p.stdout+p.stderr)[-300:])
    open(out,'a').write(json.dumps(r)+'\n'); return r
J=[(i,c,s,m) for s in range(1,seeds+1) for i,c in C for m in modes]
with ThreadPoolExecutor(par) as p: list(p.map(one,J))
R=[json.loads(l) for l in open(out)]
for i,c in C:
    print(i,c[1],' | '.join(m+' '+' '.join(('E' if 'error' in r else str(r['n'])+('' if r['hit'] else f"!{r['best']:g}")) for r in R if r['case']==i and r['mode']==m) for m in modes))
