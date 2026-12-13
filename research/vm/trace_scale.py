"""Run the existing tracer with the same compiler, changing only optimization in memory."""
import json
import sys
import time
from pathlib import Path
sys.path.insert(0, 'research/stackslots')
import trace
import predict
import cc, compare

profile = cc.profile
out = Path('build/vm')
rows = []
new = '--base2' in sys.argv
stems = ('w12x1','w32x1','w253x5') if new else ('b12x1','d12x1','d32x1','b253x5','d253x5')
for stem in stems:
    def selected(name):
        p = profile(name)
        if stem.startswith('d'):
            p['flags'] = [x for x in p['flags'] if x != '-oaxt'] + ['-od']
        elif stem.startswith('w'):
            p['flags'] = p['flags'] + ['-d2']
        return p

    folder = out/('trace_'+stem)
    cc.profile = selected
    start = time.perf_counter()
    try:
        data = trace.observe(out/(stem+'.c'), folder, 'main/scale.c')
        elapsed = time.perf_counter()-start
        assert (compare.object_module(folder/'plain.obj').segments[1].data ==
                compare.object_module(out/(stem+'.obj')).segments[1].data)
        path = folder/'trace.json'
        path.write_text(json.dumps(data))
        row = dict(stem=stem, seconds=round(elapsed, 2), bytes=path.stat().st_size,
                   flags=data['profile']['flags'], omf=data['omf'], passes=len(data['passes']))
        try:
            for r in predict.evaluate(path):
                locations = r.pop('locations')
                r['errors'] = len(r['errors'])
                r.pop('control')
                row.setdefault('replay', []).append(r)
        except Exception as e:
            row['predict_error'] = repr(e)
    except Exception as e:
        row = dict(stem=stem, trace_error=repr(e), seconds=round(time.perf_counter()-start,2))
    finally:
        cc.profile = profile
    print(str(row)[:700], flush=True)
    rows.append(row)
    Path('research/vm', 'base2_traces.json' if new else 'traces.json').write_text(json.dumps(rows, indent=2)+'\n')

