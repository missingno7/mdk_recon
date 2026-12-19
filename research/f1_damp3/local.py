"""Run a repo tool with its private compiler cwd inside this lane. Preserve Q11's 42-byte path."""
from pathlib import Path
import runpy, os, sys, tempfile
ROOT=Path(__file__).resolve().parents[2]
LANE=ROOT/'build/f1_damp3'
def route():
    assert Path(os.environ['MDK_SCRATCH']).resolve()==LANE
    sys.path.insert(0,str(ROOT/'tools'))
    import common
    common.INFRA=LANE
    original=tempfile.TemporaryDirectory
    def temp(*args,**kwargs):
        if kwargs.get('dir')==LANE/'cc' and kwargs.get('prefix') in ('c','b'):
            kwargs.update(dir=LANE,prefix=kwargs['prefix'])
        return original(*args,**kwargs)
    tempfile.TemporaryDirectory=temp
    (LANE/'cc').mkdir(exist_ok=True,parents=True)
if __name__=='__main__':
    route()
    sys.argv=sys.argv[1:]
    sys.path.insert(0,str(Path(sys.argv[0]).resolve().parent))
    runpy.run_path(sys.argv[0],run_name='__main__')
