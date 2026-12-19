"""Run project checks with a proposed TU profile. No change to the original config or verifier."""
from pathlib import Path
import runpy,sys
import local
TU='src/main/tr_damp.c'
NAME='base-on'
def setup():
    import cc, common
    # Keep every tool and header pin, plus the old default and installed profiles.
    cfg=common.load_json(common.CONFIG/'toolchain.json')
    base=cfg['profiles']['base']
    profile=dict(base,flags=base['flags']+['-on'])
    assert cfg['profiles'].get(NAME,profile)==profile
    cfg['profiles'][NAME]=profile
    cfg['tu_profiles'][TU]=NAME
    common.dump_json(local.LANE/'toolchain.json',cfg)
    cc.CONFIG=local.LANE
    assert cc.profile(cc.default_profile(TU))==profile
    print('Proposed profile',NAME,'for',TU,*profile['flags'],flush=True)
if __name__=='__main__':
    local.route()
    setup()
    sys.argv=sys.argv[1:]
    sys.path.insert(0,str(Path(sys.argv[0]).resolve().parent))
    runpy.run_path(sys.argv[0],run_name='__main__')
