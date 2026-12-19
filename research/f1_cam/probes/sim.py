"""Model of the WCC386 11.0 stack home assignment for one traced function, with list edits.
   Built on research/stackslots/predict.py (shell sort, comparators, allocation walk)."""
import sys, json, copy, os, re, subprocess
sys.path.insert(0, 'research/stackslots'); sys.path.insert(0, 'tools')
import predict as P
key = P.key

def load_trace(path, public='calc_camera_'):
    d = json.load(open(path))
    i = [k for k, (o, n) in enumerate(d['publics']) if n == public][0]
    return d['passes'][i]

class Model:
    def __init__(self, p):
        self.p = p
        self.L0 = [dict(n) for n in p['rough'][0]]
        self.sav = [{key(n): (n['savings'], n['flags']) for n in s} for s in p['rough_sorted']]
        self.fresh = []
        for k in range(1, len(p['rough'])):
            prev = {key(n) for n in p['rough'][k-1]}
            self.fresh.append([dict(n) for n in p['rough'][k] if key(n) not in prev])
        self.fresh1 = self.fresh[0] if self.fresh else []
        k1 = {key(n) for n in p['rough'][-1]}
        self.newest = [dict(n) for n in p['before'] if key(n) not in k1]
        self.B = {key(n): n for n in p['before']}
        self.refs = {key(n): r for n, r in zip(p['sorted'], p['references'])}
        self.loc = {key(n): n['loc'] for n in p['after'] if n['loc'] < 0 and not n['flags'] & 2}
    def run(self, L0=None, fresh1=None, newest=None, fresh=None):
        p = self.p
        L0 = self.L0 if L0 is None else L0; newest = self.newest if newest is None else newest
        fresh = list(self.fresh) if fresh is None else fresh
        if fresh1 is not None: fresh[0] = fresh1
        def withsav(l, k):
            out = []
            for n in l:
                m = dict(n); s = self.sav[k].get(key(n))
                if s is not None: m['savings'], m['flags'] = s
                else: m['savings'] = None
                out.append(m)
            return out
        cur = P.shell(withsav(L0, 0), P.rough)
        for k, f in enumerate(fresh): cur = P.shell(withsav(f + cur, k+1), P.rough)
        before = [dict(self.B.get(key(n), n)) for n in newest + cur]
        r = dict(p); r['before'] = before
        order = P.homes(r)
        r['references'] = [self.refs.get(key(n), 0) for n in order]
        return P.predict(r)
    def check(self):
        order, frame, alloc = self.run()
        return frame == self.p['frame'] and alloc == self.loc, frame, {k: (alloc.get(k), self.loc.get(k)) for k in alloc.keys() | self.loc.keys() if alloc.get(k) != self.loc.get(k)}

def dummy(size, idv, flags=0x11, usage=5, block=1):
    return dict(id=idv, offset=0, type=10 if size == 4 else 11, size=size, usage=usage, flags=flags, loc=2147483647, block=block, refs=0, sym=0, savings=None)

if __name__ == '__main__':
    m = Model(load_trace(sys.argv[1]))
    print(m.check()[:2], len(m.L0), [len(f) for f in m.fresh], len(m.newest))
