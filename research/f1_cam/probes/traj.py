import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prep, sim
from gen import gen
def show(o_or_body, edits=None):
    body = gen(o_or_body) if isinstance(o_or_body, dict) else o_or_body
    m, want, info = prep.prep(body)
    p = m.p
    order, f, a = m.run()
    pre = {sim.key(n): i for i, n in enumerate(p['before'])}
    post = {sim.key(n): i for i, n in enumerate(order)}
    print(info, 'N', len(order), 'newest', len(m.newest), 'L0', len(m.L0), 'fresh1', len(m.fresh1), 'frame', hex(f))
    sizes = ''.join({1: '.', 4: '-', 8: 'D', 12: 'T'}[n['size']] for n in p['before'])
    for i in range(0, len(sizes), 100): print('   ', i, sizes[i:i+100])
    rows = []
    for k, loc in a.items():
        n = m.B[k]
        rows.append((post[k], pre[k], k, hex(0x14-loc), hex(0x14-want[k]) if k in want else '-', n['sym'], hex(n['usage']), n['block'], p['intervals'].get(str(n['id']))))
    for r in sorted(rows): print('   post %3d pre %3d %-10s got %-5s want %-5s sym %s us %s blk %s %s' % r)
    return m, want
if __name__ == '__main__':
    V = json.load(open(sys.argv[1]))
    show(V[int(sys.argv[2])])
