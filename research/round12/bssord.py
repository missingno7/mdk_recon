"""bssord.py : _BSS variable order of every TU with the headers of the tree it is run in (cwd). Prints JSON."""
import sys,tempfile,json; sys.path.insert(0,'tools')
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import bsearch as B,cc,omf
R=json.load(open('recovery.json'))['tus']; K=int(sys.argv[1]) if len(sys.argv)>1 else 0; HDR=sys.argv[2] if len(sys.argv)>2 else None
pad=' '.join(f'void zz{i}(void);' for i in range(K))
base=Path(sys.argv[3]).resolve() if len(sys.argv)>3 else Path('.').resolve()
def f(tu):
    C=B.Compiler(cc.profile(R[tu]['profile'])); p=base/tu; s=p.read_bytes().decode('latin1').replace('\r\n','\n')
    class L: pass
    L.tu,L.path,L.input=tu,p,p.parent
    with tempfile.TemporaryDirectory(prefix='b',dir=B.INFRA/'cc') as td:
        o,e=C.compile(L,Path(td),s.encode('latin1'))
        if o is None: return 'ERR '+str(e)[:100]
        m,_=omf.parse_module(o.read_bytes())
    r={}
    for seg in ('_BSS','_DATA'):
        i=next((i for i,x in enumerate(m.segments) if x and x.name==seg),None)
        r[seg]=[n for o,n in sorted((o,n) for n,g,o,l in m.publics if g==i)]
    return r
tus=[t for t in R if t.endswith('.c') and R[t].get('profile')=='base']
with ThreadPoolExecutor(10) as ex: print(json.dumps(dict(zip(tus,ex.map(f,tus)))))
