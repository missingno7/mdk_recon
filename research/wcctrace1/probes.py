"""Recompile proposed operand repairs in scratch. No new address bindings."""
import sys
import os
import json
import tempfile
from pathlib import Path
import capstone
sys.path.insert(0,'tools')
import semdiff, gate, symbols
from common import scratch

here = Path(__file__).parent
os.environ['MDK_SCRATCH']='build/wt1'
state = symbols.ledger()
ctx = gate.context(state)
md = capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
end = Path('src/main/endlev.c').read_text(encoding='latin-1')
decl = end[end.index('typedef struct endpolyrec'):end.index('extern float tumbleMatrices')]
cases = [
    ('main','event_loop_', [('extern int cheat_mask', '#include "traverse.h"\n#pragma pack(1)\n'+decl+'\nextern int cheat_mask'),('level_over','endlev.finished')],['0x490638','0x573b60']),
    ('fall_3d','FALL3D_RenderAliens_',[('(unsigned long)me->standface','me->objhideflags')],['0x2c8]','0x2b0]']),
    ('tr_bull','do_bullet_camera_',[('set_stereo_eye(', 'set_eye(')],['0x4339a0','0x433b28']),
    ('endlev','ENDLEV_HandleDamp_',[],['0x490638','0x573b60']),
]
results = []
for module,name,changes,needles in cases:
    tu = 'src/main/'+module+'.c'
    original = Path(tu).read_text(encoding='latin-1')
    text = original
    for a,b in changes:
        assert a in text
        text = text.replace(a,b)
    result = dict(name=name,tu=tu)
    with tempfile.TemporaryDirectory(dir=scratch()) as work:
        path = Path(work)/Path(tu).name
        for key,source in [('baseline',original),('probe',text)]:
            path.write_text(source,encoding='latin-1',newline='\n')
            rows,stamp = semdiff.rebuild(path,tu,state,ctx)
            row = next(r for r in rows if r['name']==name)
            d = row.get('diagnostic',row)
            def hits(buf):
                return [[hex(x.address),x.mnemonic,x.op_str] for x in md.disasm(buf,row['diff_base'])
                        if any(s in x.op_str for s in needles)]
            result['oracle'] = hits(row['want'])
            result[key] = dict(status=row['status'],size=row['size'],sha256=stamp['source_sha256'],hits=hits(d['got']))
            if not changes: break
    results.append(result)
    print(result)
(here/'probes.json').write_text(json.dumps(results,indent=2)+'\n')
