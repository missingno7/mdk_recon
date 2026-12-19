"""What would the allocator do if the name list of a traced body were slightly different?

  python research/f1_damp/whatif.py BODY [--single] [--pairs N]

Replays the three rough sorts, the home sort and the slot assignment of WCC386 11.0 (research/stackslots/predict.py)
from the traced lists of BODY, checks the replay against the trace, then applies hypothetical edits (delete a name
without a home, insert a temporary of 4 or 8 bytes at an ID position, add or drop late names) and reports the edits
whose predicted layout is closer to the original's. A lead only: the compiler decides.
"""
import argparse, sys, json, itertools, copy
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools')); sys.path.insert(0, str(ROOT/'research/stackslots')); sys.path.insert(0, str(ROOT/'research/f1_damp'))
import predict as P
import slots

K = lambda n: (n['id'], n['offset'], n['size'])

def shell(a, earlier):
    a = list(a); gap = len(a); up = 0
    while gap:
        gap = gap//2+up; up ^= 1
        if gap == 0: gap = 1
        while True:
            ch = False
            for i in range(len(a)-gap):
                j = i+gap
                if earlier(a[j], a[i]):
                    a[i], a[j] = a[j], a[i]; ch = True
            if not ch: break
        if gap == 1: break
    return a

class Model:
    def __init__(self, r):
        self.r = r
        self.rec = {K(n): dict(n) for n in r['before']}
        self.rflags = [{K(n): n['flags'] for n in s} for s in r['rough']]
        self.sav = [{K(n): n['savings'] for n in s} for s in r['rough_sorted']]
        self.in0 = [K(n) for n in r['rough'][0]]
        s0 = [K(n) for n in r['rough_sorted'][0]]
        self.splits = [K(n) for n in r['rough'][1][:len(r['rough'][1])-len(s0)]]
        s2 = [K(n) for n in r['rough_sorted'][2]]
        self.late = [K(n) for n in r['before'][:len(r['before'])-len(s2)]]
        self.refs = {K(n): x for n, x in zip(r['sorted'], r['references'])}
        self.after = {K(n): n['loc'] for n in r['after'] if n['loc'] < 0 and not n['flags'] & 2}
        self.intervals = {int(i): v for i, v in r['intervals'].items()}
        self.keep = {int(i): v for i, v in r['single'].items()}

    def rough(self, lst, p):
        sav, fl, idv = self.sav[p], self.rflags[p], getattr(self, 'idv', {})
        def earlier(x, y):
            fx, fy = fl.get(x, 0x11), fl.get(y, 0x11)
            if (fx ^ fy) & 256: return not fx & 256
            sx, sy = sav.get(x), sav.get(y)
            if sx is None: return sy is None and idv.get(x[0], x[0]) > idv.get(y[0], y[0])
            return sy is None or sx > sy
        return shell(lst, earlier)

    def normal(self):
        """Indices of in0 on the longest strictly descending chain of ids (the others are field entries made elsewhere)."""
        ids = [k[0] for k in self.in0]
        best, prev = [1]*len(ids), [-1]*len(ids)
        for i in range(len(ids)):
            for j in range(i):
                if ids[j] > ids[i] and best[j]+1 > best[i]: best[i], prev[i] = best[j]+1, j
        i = max(range(len(ids)), key=best.__getitem__)
        out = set()
        while i >= 0:
            out.add(i); i = prev[i]
        return out

    def layout_ids(self, newid, parents, late=None):
        """Layout if the declared variables in newid (id -> new id value) had been declared elsewhere."""
        if not hasattr(self, '_normal'): self._normal = self.normal()
        idv = dict(newid)
        moved = [k for k in self.in0 if k[0] in newid]
        rest = [(k, i in self._normal) for i, k in enumerate(self.in0) if k[0] not in newid]
        for k in sorted(moved, key=lambda k: newid[k[0]]):          # ascending: each goes before the first smaller normal entry
            x = newid[k[0]]
            pos = next((i for i, (e, nrm) in enumerate(rest) if nrm and idv.get(e[0], e[0]) < x), len(rest))
            rest.insert(pos, (k, True))
        in0 = [k for k, _ in rest]
        created = sorted(self.splits, key=lambda k: (idv.get(parents[k[0]], parents[k[0]]), k[0]))
        for n, k in enumerate(created): idv[k[0]] = 100000+n
        return self.layout(in0, list(reversed(created)), late, idv)

    def layout(self, in0=None, splits=None, late=None, idv=None):
        in0 = self.in0 if in0 is None else in0
        splits = self.splits if splits is None else splits
        late = self.late if late is None else late
        self.idv = idv or {}
        o = self.rough(in0, 0)
        o = self.rough(splits+o, 1)
        o = self.rough(o, 2)
        return self.homes(late+o)

    def homes(self, before):
        """Home sort and slot assignment of a given pre-sort list."""
        rec = self.rec
        def earlier(x, y):
            if x[2] != y[2]: return x[2] < y[2]
            return x[0] == y[0] and x[1] > y[1]
        order = shell(before, earlier)
        frame, slots_, alloc = 0, [], {}
        for k in order:
            n = rec[k]; num = k[0]
            if n['flags'] & 2 or n['usage'] & 0xc0 != 0x80: continue
            size = k[2]; refs = self.refs.get(k, 2)
            if n['usage'] & 10 or n['block'] == 65535:
                if not n['usage'] & 8 and (not refs or (refs == 1 and not self.keep.get(num, True))): continue
                local = False
            else:
                local = True
                start, end = self.intervals[num]
                if start == end: continue
                for cap, loc, ranges in slots_:
                    if size <= cap and all(start > b or end < a for a, b in ranges):
                        ranges.append((start, end)); alloc[k] = loc; break
                if k in alloc: continue
            frame += (size+3) & ~3
            alloc[k] = -frame
            if local: slots_.insert(0, (size, alloc[k], [(start, end)]))
        return alloc, frame, order, before

SUB = {'fwdX': -0x74, 'fwdY': -0x58, 'fine_lastd': -0x58, 'conv': -0x58, 'recX': -0x74, 'recY': -0x58}

def roles(model, got):
    """name key -> original EBP home. Dedicated names by the aligned code; names of shared slots by their interval."""
    import difflib
    want = slots.original()
    a, b = slots.dis(want), slots.dis(got)
    locs = sorted(set(model.after.values()))
    def cbase(d):
        c = [x for x in locs if x-20 <= d]
        return c[-1] if c else None
    use = {}
    for op, l, h, u, v in difflib.SequenceMatcher(None, [x[1] for x in a], [x[1] for x in b], autojunk=False).get_opcodes():
        if op != 'equal': continue
        for p, q in zip(a[l:h], b[u:v]):
            if p[2] is None or p[2] > -0x18: continue
            use.setdefault(cbase(q[2]), []).append(slots.base_of(p[2]))
    out = {}
    iv = model.intervals
    shared = [k for k in model.after if model.rec[k]['block'] != 65535 and not model.rec[k]['usage'] & 10 and k[2] == 4]
    fwd = sorted((k for k in shared if iv[k[0]][0] < 4000 and iv[k[0]][1]-iv[k[0]][0] >= 40), key=lambda k: iv[k[0]][0])
    if len(fwd) >= 3: out[fwd[1]], out[fwd[2]] = 'fwdX', 'fwdY'
    for k in shared:
        s0, e0 = iv[k[0]]
        if 9000 <= s0 < 9500 and e0-s0 > 100: out[k] = 'fine_lastd'
        if 9550 <= s0 < 9800 and e0-s0 <= 20: out[k] = 'conv'
    rec = sorted((k for k in shared if iv[k[0]][0] >= 9950 and iv[k[0]][1]-iv[k[0]][0] > 100), key=lambda k: iv[k[0]][0])
    if len(rec) >= 2: out[rec[0]], out[rec[1]] = 'recX', 'recY'
    for loc, acc in use.items():
        names = [k for k, v in model.after.items() if v == loc and k not in shared]
        if len(names) == 1:
            out[names[0]] = slots.ROLE[max(set(acc), key=acc.count)].split('(')[0]
    return out

HOME = {v.split('(')[0]: k for k, v in slots.ROLE.items()}
HOME.update(SUB)

ORIG_SLOTS = []
for _b in sorted(slots.ROLE, reverse=True):
    _n = slots.ROLE[_b].split('(')[0]
    ORIG_SLOTS.append(frozenset(k for k, v in SUB.items() if v == _b) if _n in ('S58', 'S74') else frozenset([_n]))

def order_distance(alloc, role):
    """Slots the original has that are not on the longest common subsequence with ours (slot = set of visible roles)."""
    at = {}
    for k, h in role.items():
        if k in alloc: at.setdefault(alloc[k], set()).add(h)
    seq = [frozenset(at[l]) for l in sorted(at, reverse=True)]
    n, m = len(seq), len(ORIG_SLOTS)
    prev = [0]*(m+1)
    for i in range(n):
        cur = [0]*(m+1)
        si = seq[i]
        for j in range(m):
            cur[j+1] = prev[j]+1 if si == ORIG_SLOTS[j] else (prev[j+1] if prev[j+1] > cur[j] else cur[j])
        prev = cur
    return m-prev[m]

def distance(alloc, role):
    return sum(1 for k, h in role.items() if alloc.get(k, 0)-20 != HOME[h])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('body')
    ap.add_argument('--single', action='store_true')
    ap.add_argument('--pairs', type=int, default=0, help='combine the N best single edits pairwise')
    ap.add_argument('--top', type=int, default=25)
    a = ap.parse_args()
    r, got, work = slots.run(a.body)
    m = Model(r)
    alloc, frame, order, before = m.layout()
    ok = alloc == m.after and frame == r['frame'] and [K(n) for n in r['before']] == before
    role = roles(m, got)
    d0 = distance(alloc, role)
    print('replay equals trace:', ok, 'frame', frame, 'names', len(before), 'roles', len(role), 'wrong homes', d0)
    wrong = sorted(((h, k) for k, h in role.items() if alloc.get(k, 0)-20 != HOME[h]), key=lambda t: -HOME[t[0]])
    print('wrong:', ' '.join(f"{h}:{k[0]}@{'-%x' % -(alloc.get(k, 0)-20)}" for h, k in wrong))
    if not (a.single or a.pairs): return
    free = [k for k in m.in0 if k not in m.after and m.sav[2].get(k) is None and m.rec.get(k, {}).get('usage', 5) & 0xc0 != 0x80]
    edits = []
    for k in free: edits.append(('del', k))
    for i in range(len(m.late)): edits.append(('dellate', i))
    for i in range(len(m.in0)+1):
        for size in (4, 8): edits.append(('ins', i, size))
    for size in (2, 4, 8):
        for i in (0, len(m.late)): edits.append(('inslate', i, size))
    def apply(es):
        in0, late = list(m.in0), list(m.late)
        ins = []
        for e in es:
            if e[0] == 'del': in0.remove(e[1])
            elif e[0] == 'dellate': late[e[1]] = None
        for e in es:
            if e[0] == 'ins':
                i, size = e[1], e[2]
                hi = m.in0[i-1][0] if i else m.in0[0][0]+1
                lo = m.in0[i][0] if i < len(m.in0) else 0
                k = ((hi+lo)/2+0.001*len(ins), 0, size)
                m.rec[k] = dict(id=k[0], offset=0, size=size, usage=5, flags=0x11, block=0)
                ins.append((i, k))
            elif e[0] == 'inslate':
                k = (9000+len(ins), 0, e[2])
                m.rec[k] = dict(id=k[0], offset=0, size=e[2], usage=0, flags=0x11, block=0)
                late = late[:e[1]]+[k]+late[e[1]:] if e[1] else [k]+late
        for i, k in sorted(ins, key=lambda t: -t[0]):
            # position in the edited list: before the element that was at i
            if i < len(m.in0) and m.in0[i] in in0: in0.insert(in0.index(m.in0[i]), k)
            else: in0.append(k)
        late = [x for x in late if x is not None]
        al, fr, _, _ = m.layout(in0, None, late)
        return distance(al, role), fr
    res = []
    for e in edits:
        d, fr = apply([e])
        res.append((d, fr, [e]))
    res.sort(key=lambda t: t[0])
    def show(e):
        if e[0] == 'del': return f"del {e[1][0]}/{e[1][2]}"
        if e[0] == 'ins': return f"ins {e[2]}b before id {m.in0[e[1]][0] if e[1] < len(m.in0) else 'end'}"
        if e[0] == 'dellate': return f"del late#{e[1]}:{m.late[e[1]][0]}/{m.late[e[1]][2]}"
        return f"ins late {e[2]}b at {e[1]}"
    from collections import Counter
    print('single edits: distance histogram', sorted(Counter(d for d, _, _ in res).items())[:12])
    for d, fr, es in res[:a.top]:
        print(f'  {d:3d} frame {fr:#x}  '+'; '.join(show(e) for e in es))
    if a.pairs:
        best = [es[0] for _, _, es in res[:a.pairs]]
        res2 = []
        for x, y in itertools.combinations(best, 2):
            d, fr = apply([x, y])
            res2.append((d, fr, [x, y]))
        res2.sort(key=lambda t: t[0])
        print('pairs: distance histogram', sorted(Counter(d for d, _, _ in res2).items())[:12])
        for d, fr, es in res2[:a.top]:
            print(f'  {d:3d} frame {fr:#x}  '+'; '.join(show(e) for e in es))

if __name__ == '__main__':
    main()
