"""python research/f1_stream/blk.py BODY.c [--95] : trace a body and show how the inner loop was cut into blocks.
Prints the IR positions of the three interpolation quotients and the six LUT call arguments. A statement whose IR number
is LOWER than an earlier statement's lies in a later block (the cut is between them)."""
import json, subprocess, sys, os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'research/f1_stream'))
import lab

def trace(text, tag):
    c = ROOT/f'build/f1_stream/{tag}.c'
    c.write_text(lab.splice(text))
    out = ROOT/f'build/f1_stream/{tag}.trace.json'
    r = subprocess.run([sys.executable, str(ROOT/'tools/wcctrace.py'), str(c), 'STREAM_init_', '--tu', 'src/main/stream.c',
                        '--full', '--scratch', 'build/f1_stream', '--out', str(out)], capture_output=True, text=True, cwd=ROOT)
    if r.returncode:
        raise SystemExit(r.stderr[-800:])
    return json.load(open(out))

def structure(d):
    seen, quot, args, loops = set(), [], [], []
    top = max(l['savings'] for l in d['events']['reg'])
    for l in d['events']['reg']:
        if l['name'] in seen:
            continue
        seen.add(l['name'])
        if l['depth'] == 2 and l['width'] == 4 and l['last']-l['first'] in (6, 10):
            # quotient temp [x+4, x+10] or call argument [x, x+10] with the ecx affinity
            if l['last']-l['first'] == 6:
                quot.append(l['first'])
            elif l['actual'] == 0x4000030 and l['savings'] > 5700:
                args.append(l['first'])
        if l['last']-l['first'] > 500 and l['depth'] >= 1:
            loops.append((l['first'], l['last'], l['name'].split('@')[0], l['savings']))
    return sorted(quot), sorted(args), sorted(loops)

if __name__ == '__main__':
    text = Path(sys.argv[1]).read_text()
    if '--95' in sys.argv:
        text = lab.body95(text)
    d = trace(text, 'blk_tmp')
    q, a, lp = structure(d)
    g = [s for s in d['events']['sort'] if isinstance(s, dict)][0]
    print('conflicts', len(g['before']), 'quotients at', q, 'call args at', a)
    print('multi-block', lp)
