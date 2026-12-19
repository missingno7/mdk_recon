"""python research/f1_stream/lst.py TRACE.json [TRACE2.json] : the conflict list (order before the rough sort) by region.
One line per run of equal kind: position, name, savings, IR span. With two traces: a diff of the (savings, span length,
width) sequences."""
import json, sys, difflib
def load(p):
    d = json.load(open(p))
    g = [s for s in d['events']['sort'] if isinstance(s, dict)][0]
    spans = {}
    for l in d['events']['reg']:
        spans.setdefault(l['name'], (l['first'], l['last']))
    rows = []
    for i, b in enumerate(g['before']):
        f, l = spans.get(b['name'], (None, None))
        rows.append((i, b['name'], b['savings'], f, l))
    return rows
def key(r):
    i, n, s, f, l = r
    return f"{s}/{'-' if f is None else l-f}/{n.split('/')[-1] if '/' in n else n}"
if __name__ == '__main__':
    a = load(sys.argv[1])
    if len(sys.argv) > 2:
        b = load(sys.argv[2])
        ka, kb = [key(r) for r in a], [key(r) for r in b]
        sm = difflib.SequenceMatcher(None, ka, kb, autojunk=False)
        for t, i1, i2, j1, j2 in sm.get_opcodes():
            if t != 'equal':
                print(t, [(r[0], r[1].split('@')[0], r[2], r[3], r[4]) for r in a[i1:i2]], '|',
                      [(r[0], r[1].split('@')[0], r[2], r[3], r[4]) for r in b[j1:j2]])
        print(len(a), len(b))
    else:
        for r in a:
            print(r)
