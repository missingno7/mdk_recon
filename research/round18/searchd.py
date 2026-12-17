"""searchd.py: run the searches of sandboxed workers, who may not create process pools.
A worker writes build/lanes/LANE/queue/NAME.job (JSON: kind forms|order|ties, tu, target "name_=VA", file, template, minutes, seed) and waits for NAME.done.
Only the three named tools are run, only on files inside build/lanes or src. Ends when build/p4/searchd.stop exists."""
import json,subprocess,sys,time,re
from pathlib import Path
R=Path('.').resolve(); L=R/'build/lanes'; run=[]; MAX=3; JOBS=9
def ok(p):
    q=(R/p).resolve(); return q.is_file() and (L in q.parents or R/'src' in q.parents)
def start(j):
    d=json.loads(j.read_text(encoding='utf-8-sig')); out=j.with_suffix(''); kind=d.get('kind','forms'); tu=d['tu']; name,va=d['target'].split('=')
    if not (re.fullmatch(r'src/[\w/]+\.c',tu) and re.fullmatch(r'\w+',name) and re.fullmatch(r'[0-9a-fA-F]{8}',va) and ok(d['file'])): raise ValueError('bad job')
    m=str(min(float(d.get('minutes',3)),8)); s=str(int(d.get('seed',1)))
    if kind=='forms':
        if not ok(d['template']): raise ValueError('bad template path')
        c=['tools/forms.py',tu,f'{name}={va}',d['file'],d['template'],'--minutes',m,'--jobs',str(JOBS),'--seed',s,'--first','--out',str(out)]
    elif kind=='order': c=['research/stackslots/order.py',tu,d['file'],name,va,str(out),'--seconds','20','--jobs',str(JOBS),'--write',str(out)+'_ordered.c']
    elif kind=='ties': c=['research/stackslots/ties.py',tu,d['file'],f'{name}={va}','--minutes',m,'--jobs',str(JOBS),'--out',str(out)]
    else: raise ValueError('kind')
    f=open(str(out)+'.log','w'); return subprocess.Popen([sys.executable,'-B',*c],stdout=f,stderr=subprocess.STDOUT,cwd=R),f
while True:
    for r in run[:]:
        p,f,j,t=r
        if p.poll() is not None or time.time()-t>1200:
            if p.poll() is None: p.kill()
            f.close(); run.remove(r); j.with_suffix('.done').write_text(f'exit {p.returncode}, {time.time()-t:.0f} s, see {j.stem}.log\n')
    if (R/'build/p4/searchd.stop').exists() and not run: break
    for j in sorted(L.glob('*/queue/*.job'),key=lambda p:p.stat().st_mtime):
        if len(run)>=MAX: break
        if j.with_suffix('.done').exists() or any(r[2]==j for r in run): continue
        try: run.append((*start(j),j,time.time())); print(time.strftime('%H:%M:%S'),j.relative_to(L),flush=True)
        except Exception as e: j.with_suffix('.done').write_text(f'refused: {e!r}\n')
    time.sleep(1)
