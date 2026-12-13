"""Frozen-IR counterfactuals. This does not predict the IR of an edited TU."""
import json
from pathlib import Path
import sys
sys.path.insert(0,'tools')
from wcctrace import model, reg, REGS
here = Path(__file__).parent
records = []
for case,index,after in [('camera',7,'edx'),('nuke',4,'eax'),('draw',45,'eax')]:
    trace = json.loads((here/(case+'.json')).read_text())
    leaf = trace['events']['reg'][index]
    r = next(k for k in REGS if REGS[k]==after)
    assert model.colour(leaf)==leaf['actual']
    changed = dict(leaf,given=leaf['given'] | r)
    result = dict(case=case,decision=index,source=leaf['source'],savings=leaf['savings'],
                  candidates={reg(c):model.affinity(leaf,c) for c in leaf['eligible']},
                  observed=reg(leaf['actual']),target=after,if_already_used=reg(model.colour(changed)))
    if case=='draw':
        # Isolate the effect of EAX interference, holding all other inputs fixed.
        changed = dict(leaf,exclude=leaf['exclude'] & ~r)
        del changed['range']
        result['if_eax_free'] = reg(model.colour(changed))
    records.append(result)
(here/'ties.json').write_text(json.dumps(records,indent=2)+'\n')
