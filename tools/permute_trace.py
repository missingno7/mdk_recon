"""Optional declaration proposals from a baseline stackslots trace.

This is conditional replay. Hold the surviving names and savings fixed, permute
the first rough input, and carry the new order through the recorded passes.
Only the real compiler and project comparison can confirm the result.
"""
import importlib.util
import random
import time

from common import ROOT, load_json, sha256_bytes
from permute_edits import Edit, bare, bounds, decl, line_info


def predictor():
    path = ROOT/'research/stackslots/predict.py'
    spec = importlib.util.spec_from_file_location('stackslots_predict',path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def identity(n):
    return n['id'],n['offset'],n['size']


class Replay:
    def __init__(self,record,ids):
        self.p = predictor()
        self.r = r = record
        self.ids = ids
        if not r['rough']:
            raise ValueError('need a rough pass')
        base = r['rough'][0]
        self.indices = [i for i,n in enumerate(base) if n['id'] in ids and not n['flags']&2]
        if [base[i]['id'] for i in self.indices]!=sorted(ids,reverse=True):
            raise ValueError('map must name surviving masters in descending rough order')
        self.passes = []
        for prior,next_input in zip(r['rough_sorted'],r['rough'][1:]+[r['before']],strict=True):
            suffix = next_input[-len(prior):]
            index = {identity(n):n for n in suffix}
            if len(index)!=len(prior) or list(map(identity,prior))!=list(map(identity,suffix)):
                raise ValueError('cannot align trace passes')
            self.passes.append((next_input[:-len(prior)],index))
        order,frame,homes = self.p.predict(r)
        self.active = {identity(n) for n in order if self.p.key(n) in homes}
        self.locations = [homes[self.p.key(n)] for n in order if identity(n) in self.active]
        self.original = [identity(n) for n in order if identity(n) in self.active]
        observed = {self.p.key(n):n['loc'] for n in r['after'] if n['loc']<0 and not n['flags']&2}
        if (order!=r['sorted'] or frame!=r['frame'] or homes!=observed
                or self.replay(sorted(ids))!=self.original):
            raise ValueError('baseline replay failed')

    def replay(self,order,disturbance=None):
        mapping = dict(zip(order,sorted(self.ids),strict=True))
        def remap(n):
            return dict(n,id=mapping[n['id']]) if n['id'] in mapping else n
        current = self.r['rough'][0].copy()
        masters = {current[i]['id']:current[i] for i in self.indices}
        for i,k in zip(self.indices,reversed(order),strict=True):
            current[i] = masters[k]
        for i,(prefix,index) in enumerate(self.passes):
            # Sort by remapped ID but retain identity for pass-to-pass lookup.
            keyed = [dict(remap(n),origin=identity(n)) for n in current]
            ranked = self.p.shell(keyed,self.p.rough)
            if disturbance is not None:
                # Preserve earlier conflict ties where possible. Same stack
                # homes can still change which value gets a register.
                disturbance.append(sum(old['savings']
                                       for n,old in zip(ranked,self.r['rough_sorted'][i])
                                       if old['savings'] is not None and n['origin']!=identity(old)))
            current = prefix+[index[n['origin']] for n in ranked]
        final = [dict(remap(n),origin=identity(n)) for n in current]
        return [n['origin'] for n in self.p.homes(dict(self.r,before=final)) if n['origin'] in self.active]

    def sample(self,rng,trials,changes,saved,deadline=None):
        moves = {c['actual']+saved:c['expected']+saved for c in changes}
        goal = {n:moves.get(pos,pos) for n,pos in zip(self.original,self.locations)}
        pool = []
        seen = set()
        for i in range(trials):
            if deadline and time.perf_counter()>=deadline:
                break
            order = sorted(self.ids)
            if pool and i%3:
                order = list(rng.choice(pool)[2])
            if i%5==0:
                rng.shuffle(order)
            else:
                j,k = rng.sample(range(len(order)),2)
                order[j],order[k] = order[k],order[j]
            key = tuple(order)
            if key in seen:
                continue
            seen.add(key)
            disturbance = []
            predicted = self.replay(order,disturbance)
            if predicted == self.original:
                continue
            loss = sum(goal[n]!=pos for n,pos in zip(predicted,self.locations,strict=True)) if moves else 0
            pool.append((loss,(sum(disturbance),i),key))
            # Keep early parents to cross neutral changes. Once a predicted
            # solution appears, refine ties using the rough passes as well.
            if moves and any(x[0]==0 for x in pool):
                pool.sort()
            else:
                pool.sort(key=lambda x:(x[0],x[1][1]))
            del pool[12:]
            # A home-order tie can still produce different register assignments.
            if moves and all(x[0]==0 for x in pool) and len(pool)==12 and i>pool[0][1][1]+500:
                break
        pool.sort()
        return pool,len(seen)


def arrangements(src,name,table,orders):
    """Permute complete declarators. Preserve comments and __LINE__ positions."""
    a,b = bounds(src,name)
    slots = []
    items = {}
    for off,pad,s in line_info(src[a:b],a):
        if not s or s=='{':
            continue
        d = decl(s)
        if not d or len(pad)!=4:
            break
        typ,parts = d
        slots.append((off,off+len(s),len(parts)))
        for v in parts:
            if bare(v) in items:
                raise ValueError('duplicate declarator')
            items[bare(v)] = (typ,v)
    ids = {k:v for k,v in table.items() if k in items}
    if len(ids)!=len(table) or list(ids[k] for k in items if k in ids)!=sorted(ids.values()):
        raise ValueError('map must follow simple leading declarations')
    inverse = {v:k for k,v in ids.items()}
    for loss,_,order in orders:
        remaining = iter(order)
        changed = iter(items[inverse[next(remaining)] if k in ids else k] for k in items)
        out = src[a:b]
        edits = []
        for start,end,n in slots:
            chunks = []
            prev = None
            for _ in range(n):
                typ,v = next(changed)
                if typ==prev:
                    chunks[-1]+=', '+v
                else:
                    chunks.append(typ+' '+v)
                prev = typ
            edits.append((start-a,end-a,'; '.join(chunks)+';'))
        for start,end,text in reversed(edits):
            out = out[:start]+text+out[end:]
        yield Edit('trace order (predicted displaced homes %d)'%loss,a,b,out)


def guided(lane,args,start):
    trace = load_json(args.trace)
    mapping = load_json(args.home_ids)
    if len(mapping)<2 or len(set(mapping.values()))!=len(mapping):
        raise ValueError('supply at least two distinct master IDs')
    if trace['sha256'] not in {lane.inputs[lane.path.name],sha256_bytes(lane.src.encode('latin1'))}:
        raise ValueError('trace source differs')
    if trace['profile']!=lane.profile or len(trace['publics'])!=len(trace['passes']):
        raise ValueError('incompatible profile or ambiguous pass count')
    index = [n for _,n in trace['publics']].index(lane.target)
    model = Replay(trace['passes'][index],sorted(mapping.values()))
    deadline = start+args.seconds/2 if args.seconds else None
    orders,tried = model.sample(random.Random(args.seed),args.samples,lane.changes,args.saved_bytes,deadline)
    return list(arrangements(lane.src,lane.name,mapping,orders)),dict(
        sampled=tried,pass_index=index,losses=[x[0] for x in orders],homes=len(model.original))
