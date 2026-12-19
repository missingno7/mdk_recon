"""python research/f1_stream/sim.py TRACE.json [--perturb]

Predict from the conflict list of a tools/wcctrace.py --full trace which register (C = ECX, A = EAX) scales the
index of each of the six COL_GenerateTransparencyLUT calls of STREAM_init, without compiling.

Rule (found with research/f1_stream/probes/p2.c and the trace): per call three temporaries have equal savings:
A = i<<8 (load..add constant), B = light_luts (load..final add), C = (i<<8)+N (..final add). The allocator visits
conflicts in the order of the rough sort (savings descending, gapped exchange sort, not stable). C before A and B
-> C takes ECX (affinity with the parameter), index in ECX. Otherwise A takes EAX (first of the list) or B takes
ECX: index in EAX. Call 1 has only A and B: the first of the two takes ECX.
--perturb lists single insertions/deletions in the list that would give CACACA.
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'research'))
from stackslots.predict import shell

def rank(items):
    return shell(items, lambda a, b: a['savings'] > b['savings'])

def roles(d):
    """name -> (call 1..6, role) for the LUT call temporaries, found by their IR ranges."""
    reg = d['events']['reg']
    spans = {}
    for l in reg:
        spans.setdefault(l['name'], (l['first'], l['last'], l['savings']))
    # the six final adds: temporaries [x, x+10] with affinity to ecx and the top savings just above the group
    cand = sorted((f, n) for n, (f, l, s) in spans.items())
    out = {}
    # find runs: B: first=X+10,last=X+30 ; A: X, X+20 ; C: X+20, X+30
    by = {}
    for n, (f, l, s) in spans.items():
        by.setdefault((f, l), []).append((n, s))
    calls = []
    for (f, l), v in by.items():
        if l - f == 20 and (f+10, f+30) in by and (f+20, f+30) in by:
            for n, s in v:
                for nb, sb in by[(f+10, f+30)]:
                    for nc, sc in by[(f+20, f+30)]:
                        if s == sb == sc:
                            calls.append((f, n, nb, nc))
    calls.sort()
    return calls, spans

def pattern(order, calls, first):
    pos = {n: i for i, n in enumerate(order)}
    s = ''
    if first:
        a, b = first
        s += 'C' if pos[a] < pos[b] else 'A'
    for f, a, b, c in calls:
        s += 'C' if pos[c] < pos[a] and pos[c] < pos[b] else 'A'
    return s

def load(path):
    d = json.load(open(path))
    groups = [s for s in d['events']['sort'] if isinstance(s, dict)]
    before = [dict(name=b['name'], savings=b['savings']) for b in groups[0]['before']]
    calls, spans = roles(d)
    S = spans[calls[0][1]][2]
    used = {x for c in calls for x in c[1:]}
    by = {}
    for n, (f, l, s) in spans.items():
        if s == S and n not in used:
            by.setdefault((f, l), []).append(n)
    first = None
    for (f, l), v in by.items():
        if l-f == 20 and (f+10, f+20) in by and any(sp[:2] == (f+20, f+30) for sp in spans.values()):
            first = (v[0], by[(f+10, f+20)][0], f)
    # program order: the block of call 1 first (ascending IR), then the lower-numbered block
    f1 = first[2] if first else calls[0][0]-100
    calls = sorted([c for c in calls if c[0] > f1])+sorted([c for c in calls if c[0] < f1])
    return d, before, calls[-5:] if len(calls) > 5 else calls, first[:2] if first else None

if __name__ == '__main__':
    d, before, calls, first = load(sys.argv[1])
    names = [b['name'] for b in before]
    assert len(set(n for n in names if n.startswith('t'))) == len([n for n in names if n.startswith('t')])
    order = [b['name'] for b in rank(before)]
    print(len(before), 'conflicts; calls', calls, first)
    print('predicted', pattern(order, calls, first))
    want = 'CACACA'
    for a in sys.argv:
        if a.startswith('--want='):
            want = a[7:]
    if '--perturb' in sys.argv:
        S = sorted({b['savings'] for b in before})
        tests = sorted({0, 1} | {s+k for s in S for k in (-1, 0, 1) if s+k >= 0})
        hits = {}
        for p in range(len(before)+1):
            for s in tests:
                lst = before[:p]+[dict(name='NEW', savings=s)]+before[p:]
                pat = pattern([b['name'] for b in rank(lst)], calls, first)
                if pat == want:
                    hits.setdefault(s, []).append(p)
        print('insert one: savings -> positions (ranges)')
        def rng(v):
            out, a = [], None
            for x in v:
                if a is None: a = b = x
                elif x == b+1: b = x
                else:
                    out.append((a, b)); a = b = x
            if a is not None: out.append((a, b))
            return ' '.join(f'{a}-{b}' if a != b else str(a) for a, b in out)
        seen = {}
        for s, v in sorted(hits.items()):
            seen.setdefault(rng(v), []).append(s)
        for r, ss in seen.items():
            print(f'  savings {ss[0]}..{ss[-1]} ({len(ss)} classes): positions {r}')
        print('delete one:')
        for p in range(len(before)):
            lst = before[:p]+before[p+1:]
            if before[p]['name'] in {x for c in calls for x in c[1:]} | set(first or ()):
                continue
            if pattern([b['name'] for b in rank(lst)], calls, first) == want:
                print(' ', p, before[p])
