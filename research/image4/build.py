"""Run both stock build paths with private output and a current revision."""
import sys,subprocess,tempfile
from pathlib import Path
sys.path.insert(0,'tools')
import image, playbuild as p, idata
from common import *
lane=BUILD/'image4'
image.LANE=p.OUT=lane
image.OUT=lane/'oldreports'
image.REV=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
def hashes():
    return {f.as_posix():sha256_file(f) for d in ['src','play'] for f in Path(d).rglob('*') if f.is_file()}
if __name__=='__main__':
    before=hashes()
    dump_json(lane/'hashes.json',before)
    if 'play' not in sys.argv:
        work=image.rebuild()
        dump_json(lane/'paths.json',dict(image=work.name,revision=image.REV))
    if 'src' not in sys.argv:
        p.compiler_directory=lambda prefix,dir: tempfile.TemporaryDirectory(prefix='',dir=dir)
        assert not p.build(ROOT,lane/'p',load_json(idata.RESEARCH/'inputs.json'))
    assert hashes()==before
