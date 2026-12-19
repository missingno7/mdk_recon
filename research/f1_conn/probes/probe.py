"""python build/f1_conn/probe.py FILE [k...] : per body: score + N names + conflicts (single-block list) quickly."""
import sys, os, json, re, tempfile, time
os.environ.setdefault('MDK_SCRATCH','build/f1_conn')
sys.path.insert(0,'tools'); sys.path.insert(0,'build/f1_conn'); sys.path.insert(0,'research')
from pathlib import Path
import t as T, mk
import wcctrace as W
from stackslots import trace as ST
def probe(body, name='pr'):
    out='build/f1_conn/tu/%s.c'%name
    mk.make(body,out)
    with tempfile.TemporaryDirectory(dir='build/f1_conn/wt') as work:
        meta,events=W.collect(Path(out),'main/traverse.c','check_connect_',Path(work),['sort'])
    g=[x for x in events['sort'] if isinstance(x,dict)][0]
    ssd='build/f1_conn/ss_%s'%name
    import shutil; shutil.rmtree(ssd,ignore_errors=True)
    os.system('python -B research/stackslots/trace.py %s --as-name main/traverse.c --out %s >NUL 2>&1'%(out,ssd))
    d=json.load(open(ssd+'/trace.json'))
    i=[i for i,n in enumerate(d['publics']) if n[1]=='check_connect_'][0]
    p=d['passes'][i]; names=p['rough'][0]
    multi={n['id'] for n in names if n['savings'] is not None}
    tid=lambda nm:int(re.match(r't(\d+)@',nm).group(1))
    single=[(tid(b['name']),b['savings']) for b in g['before'] if tid(b['name']) not in multi]
    pat=''.join('c' if n['savings'] is not None else '.' for n in names)
    return dict(N=len(names),nconf=len(g['before']),nsingle=len(single),single=single,later=len(p['before'])-len(names),frame=p['frame'],pattern=pat)
BASEPAT=None
if __name__=='__main__':
    os.makedirs('build/f1_conn/wt',exist_ok=True)
    b,l=T.load([sys.argv[1]])
    ks=[int(x) for x in sys.argv[2:]] or range(len(b))
    base=json.load(open('build/f1_conn/basepat.json')) if os.path.exists('build/f1_conn/basepat.json') else None
    for k in ks:
        r=probe(b[k])
        if base is None and l[k]=='base':
            json.dump(r,open('build/f1_conn/basepat.json','w')); base=r
        same = base and r['pattern']==base['pattern']
        extra=''
        if base:
            sb=[s for _,s in base['single']]; sr=[s for _,s in r['single']]
            # diff of single savings lists
            import difflib
            ops=[(op,i1,i2,sr[j1:j2]) for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,sb,sr,autojunk=False).get_opcodes() if op!='equal']
            extra=str(ops)
        print('%-30s N %d nconf %d nsingle %d later %d frame %d pattern-same %s  %s'%(l[k][:30],r['N'],r['nconf'],r['nsingle'],r['later'],r['frame'],same,extra))
