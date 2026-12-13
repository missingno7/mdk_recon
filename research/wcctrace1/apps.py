"""Three bounded predictions. Run from repo root with -B. Store diffs, gate receipts and retraces."""
import difflib
import json
import os
from pathlib import Path
import sys
import tempfile

import capstone
sys.path.insert(0,'tools')
import compare
import gate
import symbols
import wcctrace
from common import scratch

HERE = Path(__file__).parent
decl = 'int colour, ticks;'
tick = 'ticks = g_frame_ticks;'
clamp = tick+'\n                if (ticks > 2) ticks = 2;'
width = 'scale * BLIT(me)->width'
height = 'scale * BLIT(me)->height'
wrev = 'BLIT(me)->width * scale'
hrev = 'BLIT(me)->height * scale'
branch = '''if (!i)
                arena = damp_arena;
            else if (damp_arenashow && !damp_mat_loading)
                arena = damp_arenashow;
            else
                break;'''
test = '''if (i) {
                if (!damp_arenashow || damp_mat_loading) break;
                arena = damp_arenashow;
            }'''
loop = 'for (other = arena->alive_alien; other; other = other->next)'
cases = {
    'camera': ('Move ticks behind t60 in savings order so EDX ties and wins by reuse and order.', [
        [(decl,'int colour;'),(tick,'int '+tick)],
        [(decl,'int ticks, colour;')],
        [(clamp,'ticks = g_frame_ticks > 2 ? 2 : g_frame_ticks;')],
        [(clamp,'if (g_frame_ticks > 2) ticks = 2;\n                else ticks = g_frame_ticks;')]]),
    'draw': ('Commute the product to fold scale as a memory operand and put width in EAX without scratch EBX.', [
        [(width,wrev)], [(width,wrev),(height,hrev)], [(height,hrev)],
        [('w = ('+width+') >> 9;', 'w = BLIT(me)->width;\n    w = (w * scale) >> 9;')]]),
    'nuke': ('Split the arena definitions to remove the ECX tie and let EAX feed the list head.', [
        [(branch,'arena = damp_arena;\n            '+test)],
        [(branch,test+' else arena = damp_arena;')],
        [(branch,branch.replace('arena = damp_arena;', 'other = damp_arena->alive_alien;')
                       .replace('arena = damp_arenashow;', 'other = damp_arenashow->alive_alien;')),
         (loop,'for (; other; other = other->next)'),('arena_struct *arena;\n    chunk *piece;', 'chunk *piece;')],
        [(branch,'if (i && (!damp_arenashow || damp_mat_loading)) break;\n            arena = i ? damp_arenashow : damp_arena;')]])
}

def run(exploratory=False):
    os.environ['MDK_SCRATCH']='build/wt1'
    state = symbols.ledger()
    ctx = gate.context(state)
    md = capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    results = []
    if exploratory:
        split_w = cases['draw'][1][3]
        split_h = ('h = ('+height+') >> 9;', 'h = BLIT(me)->height;\n    h = (h * scale) >> 9;')
        cases['draw'][1][:] = [split_w+[(height,hrev)], split_w+[split_h],
                              [(width,wrev),split_h], [split_h]]
        cases['camera'][1][:] = [[(decl,'int colour;'),(s,s+'\n            int ticks;')]
            for s in ['if (drawscreen && pass == 1 && colour != -1) {',
                      'if (bullets[index].state == 4) {','if (!stereo || stereo_eye == 1) {']]
        cases['nuke'][1][:] = [
            [(branch,branch.replace('damp_arenashow &&','(arena = damp_arenashow) &&')
                           .replace('arena = damp_arenashow;', '{}'))],
            [('arena_struct *arena;\n    chunk *piece;', 'arena_struct *arena = NULL;\n    chunk *piece;')],
            [(loop, 'other = arena->alive_alien;\n            for (; other; other = other->next)')]]
    for case,(prediction, trials) in cases.items():
        data = json.loads((HERE/(case+'.json')).read_text())
        tu,name = data['tu'],data['function']
        original = Path(tu).read_text(encoding='latin-1')
        entry = state['tus'][tu]
        at = {name:data['va']}
        off, goal = data['anchor']['want']
        def build(path):
            rows, stamp = gate.rebuild(path,tu,'base',ctx,at,
                data_map={k:int(v,16) for k,v in entry.get('data_map',{}).items()},
                legacy='data_version' not in entry)
            row = next(r for r in rows if r['name']==name)
            return rows,stamp,row
        rows,stamp,base = build(Path(tu))
        assert stamp['source_sha256']==data['meta']['sha256']
        assert base['status']=='DIFF' and not base.get('raw')
        gate.protect(entry['functions'],gate.accepted(rows),rows)
        start = base['va']-base['diff_base']
        want = base['want'][start:]
        target = next(x for x in md.disasm(want,0) if x.address==off)
        assert goal == (target.mnemonic+' '+target.op_str).strip()
        for i,changes in enumerate(trials,1):
            tag = case+('X' if exploratory else '')+str(i)
            src = original
            p = src.rindex('void '+name[:-1]+'(')
            end = src.index('\n}',p)
            body = src[p:end]
            for old,new in changes:
                assert body.count(old)==1,old
                body = body.replace(old,new)
            src = src[:p]+body+src[end:]
            patch = ''.join(difflib.unified_diff(original.splitlines(True),src.splitlines(True),'a/'+tu,'b/'+tu))
            with tempfile.TemporaryDirectory(dir=scratch()) as work:
                path = Path(work)/Path(tu).name
                path.write_text(src,encoding='latin-1',newline='\n')
                new, stamp, r = build(path)
                lost = None
                try:
                    gate.protect(gate.accepted(rows),gate.accepted(new),new)
                except ValueError as exc:
                    lost = str(exc)
                got = r['got'][start:]
                ins = next((x for x in md.disasm(got,0) if x.address==off),None)
                same = len(got)==len(want)
                hit = bool(ins and ins.bytes==target.bytes and same and not lost and not r.get('raw')
                           and not set(range(start+off,start+off+target.size)).intersection(r['unknown']))
                record = dict(tag=tag,tu=tu,name=name,prediction=prediction,offset=off,goal=goal,
                    actual=(ins.mnemonic+' '+ins.op_str).strip() if ins else None,flip=hit,
                    prior_strict=len(gate.accepted(rows)),rejected=lost,extent=len(want),size=len(got),
                    prefix_unchanged=got[:off]==base['got'][start:start+off],
                    status=r['status'],patch=patch,stamp=stamp,receipt=compare.receipt([r])[0])
                results.append(record)
                print(tag,record['actual'],record['size'],record['status'],hit,lost,flush=True)
                if (i==1 and not exploratory) or hit or tag=='draw4':
                    trace = wcctrace.capture(path,name,tu)
                    (HERE/(tag+'.json')).write_text(json.dumps(trace,separators=(',',':'))+'\n')
            (HERE/('extra.json' if exploratory else 'trials.json')).write_text(json.dumps(results,indent=2)+'\n')

if __name__=='__main__':
    run('--extra' in sys.argv)
