"""Report D39 placement diagnostics on the staged proposal. Never publish."""
import local, on, sys
from pathlib import Path
local.route()
on.setup()
import gate, promote, symbols
from source import TU, ready, make
va=0x46ac4c
keys='src/share/winkeys.c'
companion=Path('candidates/f1_damp3/companion/winkeys.c')
def key_source():
    s=Path(keys).read_bytes()
    marker=b'#include "platform_input.h"'
    assert s.count(marker)==1 and b'win_types.h' not in s
    return s.replace(marker,b'#include "win_types.h"'+(b'\r\n' if b'\r\n' in s else b'\n')+marker)
def details(strict):
    d=strict.d39
    before=state['D39']
    after=d['records']
    print('D39',len(before),'->',len(after),'lost',sorted(before.keys()-after.keys()),'added',sorted(after.keys()-before.keys()))
    for tu in ['src/main/tr_alcmd.c',TU,'src/share/winkeys.c']:
        p=d['placements'][tu]
        print(tu,{k:v for k,v in p.items() if k not in ('fields','users')})
        if tu==TU:
            print(p['users'].get('0046ac4c'))
    print('row',strict.rows[va][1]['status'],strict.rows[va][1]['closure'])
if __name__=='__main__':
    assert ready.read_bytes()==make()
    state,cat=symbols.ledger(),symbols.load()
    before=promote.baseline()
    print('ledger',before['ledger'])
    build=gate.compile_checked(ready,TU,on.NAME)
    proposed,rows,draft=promote.prepare(state,TU,build,{'DAMP_ControlSnowBoard_':va},gate.context(state,cat),cat)
    print('claims',len(proposed['tus'][TU]['functions']),flush=True)
    sources={TU:ready}
    if '--pair' in sys.argv:
        companion.parent.mkdir(parents=True,exist_ok=True)
        companion.write_bytes(key_source())
        sources[keys]=companion
        kbuild=gate.compile_checked(companion,keys,state['tus'][keys]['profile'])
        at={n:int(x['va'],16) for n,x in state['tus'][keys]['functions'].items()}
        proposed,kr,draft=promote.prepare(proposed,keys,kbuild,at,gate.context(proposed,draft),draft)
        print('winkeys',[(r['name'],r['status']) for r in kr],flush=True)
    try:
        _,strict,_=promote.verify_proposal(proposed,sources,draft)
    except ValueError as exc:
        # Only read the frame if the gate raised after computing D39.
        frame=exc.__traceback__
        while frame:
            seen=frame.tb_frame.f_locals.get('seen')
            if getattr(seen,'d39',None):
                details(seen)
            frame=frame.tb_next
        raise
    details(strict)
    assert before==promote.baseline() and ready.read_bytes()==make()
    if keys in sources:
        assert key_source()==companion.read_bytes()
    assert va in strict and va not in strict.pending
    print('promotion dry run passed',len(strict),'STRICT',strict.d39['records']['0046ac4c'])
