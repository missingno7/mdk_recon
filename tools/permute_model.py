"""Conditional WCC386 proposals. Only the normal gate can establish STRICT."""
from collections import Counter
import csv
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile

import capstone
import parked
from permute_edits import Edit, bounds, clean, line_info, references
from permute_plan import groups, orders

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'research'))
from regalloc1 import model

MASK = dict(zip('eax edx ecx ebx esi edi'.split(),
                (0x1000003,0x80000c0,0x4000030,0x200000c,0x10000100,0x20000200)))
MASK.update(zip('ax dx cx bx si di al ah dl dh cl ch bl bh'.split(),
                (3,192,48,12,256,512,2,1,128,64,32,16,8,4)))


def blockers(rows):
    """Translate the two census families to v3 queue rows. Preserve aliases."""
    import symbols
    from permute import source_name
    publics = {v['va']:symbols.external(n,v) for n,v in symbols.load().items()
               if v.get('va') and v['kind']=='func'}
    paths = {}
    for path in (ROOT/'src').rglob('*.c'):
        paths.setdefault(path.stem,[]).append(path)
    for row in rows:
        if row['family'] not in ('register allocation','stack-slot home order'):
            continue
        path, = paths[row['TU']]
        alias = row['name']
        public = publics.get(row['va'],alias)
        if public!=alias:
            src = path.read_text('latin1')
            try:
                bounds(src,source_name(src,public))
            except ValueError:
                public = alias
        yield dict(TU=path.relative_to(ROOT).as_posix(),name=public,alias=alias,va=row['va'])


def listed(target, path=ROOT/'candidates/regmatch1/results.csv', alias='', va=''):
    keys = {k for n in (target,alias) if n for k in (n,n.rstrip('_'),n+'_')}
    if va:
        keys.update((va.lower(),hex(int(va,16)),va.lower().lstrip('0')))
    try:
        with path.open(encoding='utf-8-sig', newline='') as f:
            return any(any(v.strip() in keys or v.strip().lower() in keys for v in row)
                       for row in csv.reader(f))
    except FileNotFoundError:
        return False


def assembly(data, start):
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    md.skipdata = True
    return [(a, (m+' '+op).rstrip()) for a,_,m,op in md.disasm_lite(data[start:], start)]


def frame_end(seq):
    if [op for _,op in seq[:2]]!=['push ebp','mov ebp, esp']:
        return 0
    end = 2
    while end<len(seq) and re.fullmatch(r'push e(?:[abcd]x|si|di)',seq[end][1]):
        end += 1
    return end


def divergence(got, want, start=0):
    """First observable decision in oracle order. Exact local permutations
    take precedence over a later register mismatch. Never reward lost alignment.
    """
    if got == want:
        return dict(kind='equal', position=len(want))
    g,w = assembly(got,start),assembly(want,start)
    ge,we = frame_end(g),frame_end(w)
    for i,((a,x),(b,y)) in enumerate(zip(g,w)):
        if x == y:
            continue
        if i<max(ge,we):
            # A different save set is a consequence of allocation. Do not
            # infer a scratch request or a scheduling tie from these pushes.
            d = model.first_divergence(g[ge:],w[we:])
            return dict(d or dict(kind='unknown',got=g[i],want=w[i]),position=b,unaligned=True)
        for n in range(2,min(9,len(g)-i,len(w)-i)+1):
            if sorted(t for _,t in g[i:i+n]) == sorted(t for _,t in w[i:i+n]):
                return dict(kind='schedule',position=b,got=g[i],want=w[i],window=n)
        d = model.first_divergence(g[i:i+1],w[i:i+1])
        if d:
            if d['kind']=='register' and re.fullmatch(r'mov '+d['old']+r', (0x[\da-f]+|\d+)',x):
                d['kind']='scratch'
            return dict(d,position=b)
        # No comparable decision at the break. Seek a later aligned anchor
        # only to generate hypotheses, keeping the score at the break.
        d = model.first_divergence(g[i:],w[i:])
        return dict(d or dict(kind='unknown',got=g[i],want=w[i]),position=b,unaligned=True)
    return dict(kind='unknown',position=w[len(g)][0] if len(g)<len(w) else len(want))


def score(row):
    start = row['va']-row.get('diff_base',row['va'])
    got = parked.masked(row)
    d = divergence(got,row['want'],start)
    if d['kind']=='home':
        ge,we = (frame_end(assembly(buf,start)) for buf in (got,row['want']))
        if ge and ge==we:
            d['saved'] = 4*(ge-2)
    return dict(d,extent=len(row['want']))


def trace_target(path, rel, name, mode, folder):
    """Run in a separate interpreter. trace.observe temporarily changes cc."""
    from stackslots import trace
    if mode!='home':
        trace.Trace = model.observer(mode)
    run = trace.observe(path,folder,rel or None)
    if len(run['passes'])!=len(run['publics']):
        raise ValueError('unaligned compiler passes')
    part = next(p for (_,n),p in zip(run['publics'],run['passes']) if n==name)
    return part if mode=='home' else part['events']


def forecast(d, events):
    """Counterfactuals on a single pass, conditional on earlier decisions."""
    if d['kind']=='home':
        from permute_trace import predictor, identity
        stack = predictor()
        homes = model.predict(dict(home=events))['homes']
        refs = {identity(n):count for n,count in
                zip(stack.homes(events),events['references'],strict=True)}
        owners = [[k for k,v in homes.items() if v==d['saved']-int(t[6:],0)]
                  for t in (d['old'],d['new'])]
        swaps = []
        before = events['before']
        for i,n in enumerate(before):
            key = "{id}@{offset}/{size}".format(**n)
            if key not in owners[0]:
                continue
            for j,m in enumerate(before):
                if m['size']!=n['size'] or j==i:
                    continue
                order = before.copy()
                order[i],order[j] = order[j],order[i]
                trial = dict(events,before=order)
                trial['references'] = [refs[identity(node)] for node in stack.homes(trial)]
                probe = model.predict(dict(home=trial))['homes']
                if probe.get(key)==d['saved']-int(d['new'][6:],0):
                    swaps.append([n['id'],m['id']])
        return dict(owners=owners,swaps=swaps[:16])
    if d['kind']=='schedule':
        ties = []
        for block in events:
            for step in block:
                ready = step['ready']
                if len(ready)>1 and model.schedule(ready)!=model.schedule(
                        [r[:4]+[-r[4]]+r[5:] for r in ready]):
                    ties.append(dict(ids=[r[4] for r in ready],lines=[r[5] for r in ready]))
        return dict(order_sensitive=ties[:8])
    old,new = (MASK[d[k]] for k in ('old','new'))
    if d['kind']=='scratch':
        hits = []
        for i,x in enumerate(model.scratch(events)):
            if x!=old:
                continue
            r = events[i]
            for action,mask in [('extend',r['exclude']|old),('shorten',r['exclude']&~new)]:
                changed = events[:i]+[dict(r,exclude=mask)]
                if list(model.scratch(changed))[-1]==new:
                    hits.append(dict(request=i,ir=r['ins'],action=action,mask=mask))
            for delta,prefix in [('remove',events[:max(0,i-1)]),('introduce',events[:i]+[r])]:
                if list(model.scratch(prefix+[r]))[-1]==new:
                    hits.append(dict(request=i,ir=r['ins'],action=delta))
        return dict(flips=hits)
    flips,ties = [],[]
    for r in events:
        if r.get('actual')!=old or new not in r['choices']:
            continue
        if model.colour(r)!=old:
            continue
        def recolour(mask):
            probe = dict(r,exclude=mask|r.get('reserved',0))
            probe.pop('range',None)
            return model.colour(probe)
        for action,mask in [('extend',r['exclude']|old),('shorten',r['exclude']&~new)]:
            if recolour(mask)==new:
                flips.append(dict(owner=r['name'],action=action,savings=r['savings']))
        # A tie can trade the two live colours only if the displaced leaf
        # would actually take the freed register with its reservations intact.
        if len(ties)<16 and recolour((r['exclude']|old)&~new)==new:
            for s in events:
                if (s.get('actual')==new and old in s['choices'] and r['name']!=s['name']
                        and r['savings']==s['savings'] and model.colour(s)==new):
                    ties.append([r['name'],s['name']])
                    if len(ties)==16:
                        break
    return dict(flips=flips,ties=ties[:16])


def observe(lane, entry):
    d = entry.record['decision']
    mode = dict(home='home',register='reg',scratch='rover',schedule='sched').get(d['kind'])
    if not mode or (mode=='home' and 'saved' not in d):
        return {}
    with tempfile.TemporaryDirectory(dir=lane.folder) as td:
        folder = Path(td)
        path = lane.source(folder,entry.text)
        run = subprocess.run([sys.executable,'-B',__file__,str(path),lane.tu.removeprefix('src/'),
                              lane.target,mode,str(folder)],capture_output=True,timeout=90,
                             input=json.dumps(d).encode())
        if run.returncode:
            return dict(error=run.stderr.decode(errors='replace')[-350:])
        from permute import object_key
        if object_key((folder/'plain.obj').read_bytes())!=entry.record['object']:
            return dict(error='trace object differs')
        return json.loads(run.stdout)


def literal_sites(lines, d):
    m = re.search(r', (0x[\da-f]+|\d+)$',d['got'][1])
    if not m:
        return []
    value = int(m[1],0)
    sites = []
    for off,_,line in lines:
        for t in re.findall(r'(?<![\w.])(?:0x[\da-fA-F]+|\d+(?:\.\d*)?)(?![\w.])',line):
            try:
                number = int(t,16) if t.startswith('0x') else float(t)
                if number==value or struct.unpack('<I',struct.pack('<f',number))[0]==value:
                    sites.append(off)
            except OverflowError:
                pass
    return sites


def lifetimes(lines, locals_, actions):
    """Move an independent read across a scalar constant store in either direction."""
    for (_,_,prev),(a,p,s),(b,q,t) in zip(lines,lines[1:],lines[2:]):
        if p!=q or not p or not prev.endswith((';','{','}')):
            continue
        read = r'(\w+) = (\w+)(?:->|\.)\w+;'
        constant = r'(\w+) = -?[\d.]+[fFuUlL]*;'
        for action,u,v in [('extend',s,t),('shorten',t,s)]:
            store,load = re.fullmatch(constant,u),re.fullmatch(read,v)
            if (action in actions and store and load and store[1] not in load.groups()
                    and {store[1],load[1]}<=locals_):
                yield Edit(action+' read',a,b+len(t),t+'\n'+p+s,(store[1],load[1]))
        store = re.fullmatch(constant,s)
        loop = re.match(r'for *\(((\w+) = (\w+)(?:->|\.)\w+), +',t)
        if not store or not loop or 'extend' not in actions:
            continue
        x,y,z = store[1],loop[2],loop[3]
        if x==y or x==z or not {x,y}<=locals_:
            continue
        yield Edit('extend loop read',a,b+loop.end(),loop[1]+';\n'+p+s+'\n'+p+'for (',(x,y))


def first_uses(src, lines, names, focus):
    # Independent adjacent definitions. Exclude unbraced control bodies,
    # nested expressions, writes through pointers and address-taken locals.
    assign = re.compile(r'(\w+) = ([A-Za-z_]\w*)(?:(?:->|\.)\w+)?;')
    for (_,_,prev),(a,p,s),(b,q,t) in zip(lines,lines[1:],lines[2:]):
        x,y = assign.fullmatch(s),assign.fullmatch(t)
        if not x or not y or p!=q or not prev.endswith((';','{','}')):
            continue
        pair = {x[1],y[1]}
        if len(pair)!=2 or not pair<=names or not pair & focus or pair & {x[2],y[2]}:
            continue
        if any(re.search(r'&\s*'+v+r'\b',src) for v in pair):
            continue
        yield Edit('first-use order',a,b+len(t),t+'\n'+p+s,(x[1],y[1]))


def proposals(src, name, d, prediction, catalogue, plan=None, cap=128):
    """Project the decision to line and local candidates. Keep the mapping
    explicitly heuristic, since optimized IR names need not be source names.
    """
    actions = {r['action'] for r in prediction.get('flips',[])}
    tie = prediction.get('ties') or prediction.get('swaps')
    schedule = prediction.get('order_sensitive')
    if d['kind'] in ('equal','unknown') or not (actions or tie or schedule):
        return
    a,b = bounds(src,name)
    lines = [(off,pad,'' if '\\' in src[off:src.find('\n',off)+1] else s)
             for off,pad,s in line_info(src[a:b],a)]
    blocks = list(groups(src,name))
    names = {item[2] for *_,items in blocks for item in items}
    sites = literal_sites(lines,d) if d['kind']=='scratch' else []
    if schedule:
        start = src.count('\n',0,a)+1
        numbers = {n for step in schedule for n in step['lines']}
        sites = [off for i,(off,_,_) in enumerate(lines,start) if i in numbers]
    estimate = a+(b-a)*d['want'][0]//max(1,d['extent'])
    anchor = min(sites,key=lambda x:abs(x-estimate)) if sites else estimate
    near = sorted(((abs(off-anchor),off,references(s)&names) for off,_,s in lines
                   if s and not any(l<=off<r for l,r,_,_ in blocks)),key=lambda t:t[0])
    focus = set()
    for _,off,used in near:
        focus.update(used)
        if len(focus)>=2:
            break
    mapping = 'scheduler line' if schedule else 'literal'
    prediction.update(line=src.count('\n',0,anchor)+1,locals=sorted(focus),
                      mapping=mapping if sites else 'relative position')
    def touches(e):
        return bool(focus & references(clean(src[e.start:e.end]))) or e.start<=anchor<e.end
    def relevant_choice(e):
        if not (a<=e.start<e.end<=b and touches(e)):
            return False
        old,new = [re.findall(r'\b[A-Za-z_]\w*\b',clean(s))
                   for s in (src[e.start:e.end],e.replacement)]
        if old==new:
            return False
        if Counter(old)==Counter(new):
            return bool(schedule or tie or actions & {'extend','shorten'})
        return (len(new)>len(old) and 'introduce' in actions or
                len(new)<len(old) and 'remove' in actions)
    independent = {n for n in names if not re.search(r'&\s*'+n+r'\b',src[a:b])}
    for e in lifetimes(lines,independent,actions):
        if (e.start<=anchor<e.end if sites else touches(e)):
            yield (e,)
    if plan:
        for product in plan.products(cap):
            if all(relevant_choice(e) for e in product):
                yield product
    labels = set()
    if schedule or tie or actions & {'extend','shorten'}:
        for e in first_uses(src[a:b],lines,names,focus):
            yield (e,)
        labels.update(('statement order','swap updates','chain order','comparison order'))
    if 'extend' in actions:
        labels.add('lift scope')
    if 'shorten' in actions:
        labels.add('narrow scope')
    if 'introduce' in actions:
        labels.update(('capture value','reuse expression'))
    if 'remove' in actions:
        labels.update(('inline local','remove temporary','remove parameter copy'))
    for e in sorted(catalogue,key=lambda e:abs(e.start-anchor)):
        if (e.label in labels and touches(e) and
                '\\' not in src[e.start:src.find('\n',e.end)]):
            yield (e,)
    if tie:
        info = {d['kind']:True,'actual':d['got'][1],'expected':d['want'][1]}
        original = {l:[x[2] for x in items] for l,_,_,items in blocks}
        for e,_ in orders(src,name,info):
            moved = {x for x,y in zip(original[e.start],e.names) if x!=y}
            # Reverse at least one implicated priority pair, avoiding edits
            # that move unrelated declarations around the pair together.
            if moved & focus and any(
                    (original[e.start].index(x)-original[e.start].index(y))*
                    (e.names.index(x)-e.names.index(y))<0
                    for x in focus & moved for y in focus & moved if x!=y):
                yield (e,)


if __name__=='__main__':
    path,rel,name,mode,folder = sys.argv[1:]
    events = trace_target(Path(path),rel,name,mode,Path(folder))
    decision = json.loads(sys.stdin.read())
    print(json.dumps(forecast(decision,events)))
