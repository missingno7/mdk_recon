"""Build the proposed map from scan.json and reviewed cuts. No canonical writes."""
from scan import *
from itertools import combinations
import hashlib,math

def read_bounds():
    cuts={}
    for line in (out/'bounds.txt').read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('#') or not line:continue
        rva,name,certainty,queue,note=line.split(None,4)
        cuts[0x400000+word(rva)]=dict(tu_name=name,confidence={'H':'high','M':'medium','L':'low'}[certainty],queue=queue,evidence=note)
    return cuts

def entries(seq):return ' '.join(map(hx,seq))
def counttags(seq):return ' '.join('%s=%s'%p for p in Counter(seq).most_common())
def inv(seq):
    return sum(a>b for a,b in combinations(seq,2))
def orderstats(seq):
    return dict(n=len(seq),pairs=math.comb(len(seq),2),inversions=inv(seq),
                descents=sum(a>b for a,b in zip(seq,seq[1:])))
def shifts(g,n):
    return counttags('%+x'%(f[n]-f['v']) for f in g if f[n])
def total(g):return sum(f['e']-f['v'] for f in g)
fs=json.loads((tmp/'scan.json').read_text())
ix=xref.Index()
img=ix.img
inventory=[f for f in ix.funcs.values() if f['kind'] in ('function','asm-candidate')]
assert [(f['v'],f['e'],f['k']) for f in fs]==[(word(f['va']),word(f['end']),f['kind']) for f in inventory]
cuts=read_bounds()
sibs=('mdk95','mdk3dfx')
images={'mdkd3d':img,**{n:pe.load(n) for n in sibs}}
demo=json.load(open('research/demo/sources.json'))
demo_stems={Path(k).stem for k,v in demo.items() if any('MDKDEMO' in p and val for p,val in v.items())}
summary=dict(input_hashes={n:hashlib.sha256(i.data).hexdigest() for n,i in images.items()},
 inventory_sha256=hashlib.sha256(Path('config/functions.json').read_bytes()).hexdigest(),
 kinds=Counter(f['k'] for f in fs),bytes=total(fs),eligible=sum(f['ok'] for f in fs))
groups={}
refusers=defaultdict(set)
callers=defaultdict(set)
byva={f['v']:f for f in fs}
pilots=defaultdict(list)
for p in ('palloc','psnd','pgif','pmem','popt','prdb'):
    file='results' if p in ('palloc','psnd','pgif') else 'functions'
    for r in rows('candidates/%s/%s.csv'%(p,file)):
        v=word(r['va'])
        name=Path(r['tu']).stem
        assert word(r['end'])==byva[v]['e']
        pilots[v].append((p,name))
def match(f,n):
    hits=f['hits'][n]
    return (hits[0] if len(hits)==1 and f['fixed']>=12 else None)
for f in fs:
    v=f['v']
    if v in cuts:
        meta=cuts[v]
        t=meta['tu_name']
        groups[t]=[]
    f['tu']=t
    groups[t].append(f)
    for p,name in pilots.get(v,()):assert name==t,(p,t,v,name)
    assert all(Path(path).stem==t for path in f['paths'])
    for a in f['refs']:refusers[a].add(t)
    for a in f['calls']:callers[a].add(v)
    f['fixed']=f['e']-v-4*len(set(f['rel']+f['branch']))
    for n in sibs:f[n]=match(f,n)
assert list(cuts)==[g[0]['v'] for g in groups.values()]
# A unique hit in one direction need not be unique in reverse.
summary['overlaps']={}
for n in sibs:
    ordered=sorted((f[n],f[n]+f['e']-f['v'],f['v']) for f in fs if f[n])
    reject=set()
    for j,(a,b,v) in enumerate(ordered):
        for c,d,w in ordered[j+1:]:
            if c>=b:break
            reject.update((v,w))
    summary['overlaps'][n]={hx(v):hx(byva[v][n]) for v in sorted(reject)}
    for v in reject:byva[v][n]=None
summary.update(pilot_rows=sum(map(len,pilots.values())),pilot_entries=len(pilots),pilot_units=len(set(byva[v]['tu'] for v in pilots)),
 ps_links=sum(bool(f['ps']) for f in fs),ps_same=sum(f['ps']==f['tu'] for f in fs),demo_links=sum(bool(f['demo']) for f in fs),
 direct_paths=sum(bool(f['paths']) for f in fs),tu_count=len(cuts),confidence=Counter(m['confidence'] for m in cuts.values()))
# Verify whole cross-image runs (including any intervening bytes and relocation offsets).
def joinable(prev,f):
    if prev is None or any(prev[n]-prev['v']!=f[n]-f['v'] for n in sibs):return False
    size=f['v']-prev['e']
    if not size:return True
    def strip(i,v):
        b=bytearray(i.read_va(v,size))
        r=near(sites[i.name],v,v+size)
        for k in r:
            assert k+4<=size
            b[k:k+4]=bytes(4)
        return b,r
    return all(strip(img,prev['e'])==strip(images[n],f[n]-size) for n in sibs)
sites={n:sorted(i.reloc_sites()) for n,i in images.items()}
runs=[]
for f in fs:
    if not all(f[n] for n in sibs):continue
    if not runs or runs[-1][-1]['e']!=f['v']-f['gap'] or not joinable(runs[-1][-1],f):runs.append([])
    runs[-1].append(f)
write('shared_runs.csv',[dict(va=hx(g[0]['v']),end=hx(g[-1]['e']),n=len(g),bytes=total(g),tus=' '.join(dict.fromkeys(f['tu'] for f in g)),
    **{n:hx(g[0][n]) for n in sibs}) for g in runs])
summary['siblings']={n:dict(unique=sum(bool(f[n]) for f in fs),zero=sum(not f['hits'][n] for f in fs),
    multi=sum(len(f['hits'][n])>1 for f in fs),weak=sum(len(f['hits'][n])==1 and f['fixed']<12 for f in fs),overlap=len(summary['overlaps'][n]),
    bytes=total([f for f in fs if f[n]])) for n in sibs}
summary['both']=dict(n=sum(map(len,runs)),bytes=sum(map(total,runs)),runs=len(runs),multi_runs=sum(len(g)>1 for g in runs))
# Compare source strings in all three images, in storage order and first relocated code operand order.
pathrows=[]
summary['order']={}
for n,i in images.items():
    bypath=defaultdict(list)
    for a in sites[n]:
        if i.section_at_rva(a-i.image_base).name=='AUTO':bypath[i.u32_va(a)].append(a)
    local=[]
    for m in re.finditer(rb'\.\.\\mdksrc\\[a-zA-Z0-9_\\]+\.c\0',i.section_bytes('DGROUP'),re.I):
        addr=i.image_base+i.section('DGROUP').rva+m.start()
        p=m[0][:-1].decode().replace('\\','/').lower()
        refs=bypath[addr]
        local.append(dict(image=n,path=p,literal=hx(addr),first_operand=hx(refs[0]),n=len(refs),operands=entries(refs)))
    pathrows.extend(local)
    ordered=sorted(local,key=lambda r:r['first_operand'])
    stems=[Path(r['path']).stem for r in ordered]
    assert ordered==local
    mid=[s for s in stems if s not in ('optd3d','finish','texture','gfxtback')]
    summary['order'][n]=dict(all=orderstats(stems),main_share=orderstats(mid),upper=orderstats([s.upper() for s in mid]),
        no_traverse=orderstats([s for s in mid if s!='traverse']),sites=sum(r['n'] for r in local))
write('paths.csv',pathrows)
# Look for prefix references outside canonical extents, without attributing their bytes.
gaps=[];edges=Counter();pilot_edges=Counter()
fns=[];prev=None
incoming=defaultdict(list)
for a in ix.sites:incoming[img.u32_va(a)].append(a)
for f in fs:
    v=f['v'];t=f['tu'];g=groups[t];new=v in cuts
    if prev:
        size=v-prev['e']
        p=prev['pad']
        kind=('zero16' if f['zero'] and v%16==0 and size<=15 else 'gap' if size else 'owned_pad' if p else 'adjacent')
        if v<0x4793c0:edges['cut' if new else 'inside',kind]+=1
        if pilots.get(prev['v']) and pilots.get(v):
            pilot_edges['cut' if new else 'inside',kind]+=1
    else:size=f['gap'];kind='stub'
    if new or size or v%16==0:
        targets=[(a,b) for b in range(v-size,v) for a in incoming.get(b,())] if 0<size<2048 else []
        # First paragraph after the previous extent, only if later code references this gap.
        hint=min((b for a,b in targets if v<=a<g[-1]['e']),default=v)
        f['base']=hint if hint%16==0 else v
        gaps.append(dict(va=hx(v),tu=t,cut=int(new),relation=kind,gap_bytes=size,prior_owned_pad=prev['pad'] if prev else '',
            refs_into_gap=' '.join(hx(a)+'>'+hx(b) for a,b in targets),proposed_start=hx(f['base']) if new else ''))
    ps=f['ps']
    local=callers[v]
    isolated=bool(local) and all(byva[x]['tu']==t for x in local) and not f['pointers']
    f['local']=isolated
    fns.append(dict(va=hx(v),end=hx(f['e']),bytes=f['e']-v,kind=f['k'],eligible=int(f['ok']),tu_name=t,
        confidence=cuts[g[0]['v']]['confidence'],direct_path=' '.join(f['paths']),pilot=' '.join(k for k,_ in pilots.get(v,())),
        ps1_stem=ps,ps1_name=f['name'],ps1_confidence=f['conf'],crosswalk_stem=f['stem'],working_label=f['label'],
        demo_va=f['demo'],demo_confidence=f['dc'],direct_calls=len(f['calls']),indirect_calls=f['ind'],fp_insns=f['fp'],
        local_only=int(isolated),callers=entries(sorted(local)),ptr_refs=f['pointers'],fixed_bytes=f['fixed'],
        **{n:hx(f[n]) if f[n] else '' for n in sibs},**{n+'_hits':len(f['hits'][n]) for n in sibs},
        literals=entries(map(int,f['strings'])),dg_bss=entries(f['refs'])))
    prev=f
write('boundaries.csv',gaps)
summary['alignment']={'all':{' '.join(k):v for k,v in edges.items()},'pilot':{' '.join(k):v for k,v in pilot_edges.items()}}


# Segment proxies. Do not assign exclusive ownership from a reference.
from statistics import median_low
series=defaultdict(list)
units=[];pool=[];strings=defaultdict(set)
for t,g in groups.items():
    first=g[0];meta=cuts[first['v']]
    paths=sorted({p for f in g for p in f['paths']})
    private={a for f in g for a in f['refs'] if len(refusers[a])==1}
    literals={int(a):s for f in g for a,s in f['strings'].items() if re.search('[a-zA-Z]{3}',s)}
    for a,s in literals.items():strings[s].add((a,t))
    row=dict(tu_name=t)
    for k,a,b in [('data',0x490000,0x492f18),('const',0x492f18,0x499a58),('bss',0x49c000,0x59b000),
                  ('literal',0x492f18,0x499a58),('dg_all',0x490000,0x49c000),('bss_all',0x49c000,0x59b000)]:
        source=literals if k=='literal' else private if not k.endswith('_all') else {x for f in g for x in f['refs']}
        vals=sorted(x for x in source if a<=x<b)
        if vals and first['v']<0x4793c0:series[k].append(median_low(vals))
        row[k+'_n']=len(vals)
        row[k+'_median']=hx(median_low(vals)) if vals else ''
        row[k+'_range']=hx(vals[0])+'..'+hx(vals[-1]) if vals else ''
    pool.append(row)
    assert len(paths)<=1
    n=len(g);size=total(g)
    leaf=sum(not f['calls'] and not f['ind'] for f in g)
    fp=sum(f['fp'] for f in g)
    big=max(f['e']-f['v'] for f in g)
    indirect=sum(f['ind'] for f in g)
    score=round(4*(1-leaf/n)+math.log2(1+big/128)+min(3,fp*20/size)+min(2,indirect*1000/size))
    units.append(dict(tu_name=t,path=' '.join(paths),first_va=hx(first['v']),end_va=hx(g[-1]['e']),n_functions=n,bytes=size,
        object_start_hint=hx(first['base']),internal_gap_bytes=g[-1]['e']-first['v']-size,
        evidence=meta['evidence'],confidence=meta['confidence'],path_functions=entries(f['v'] for f in g if f['paths']),
        ps1_stems=counttags(f['ps'] for f in g if f['ps']),dos_same_stem=int(t in demo_stems),dos_links=sum(bool(f['demo']) for f in g),
        local_only=sum(f['local'] for f in g),leaf=leaf,fp=fp,indirect=indirect,largest=big,score=score,queue=meta['queue'],
        **{n+'_deltas':shifts(g,n) for n in sibs},both=sum(bool(f['mdk95'] and f['mdk3dfx']) for f in g)))
write('pools.csv',pool)
summary['data']={k:orderstats(v) for k,v in series.items()}
summary['literals']=dict(repeated=sum(len(z)>1 for z in strings.values()),across=sum(len({t for a,t in z})>1 for z in strings.values()),
   same_address_across=sum(len(z)>len({a for a,t in z}) for z in strings.values()))
write('repeat_strings.csv',[dict(text=s,locations=' '.join(hx(a)+'/'+t for a,t in sorted(z))) for s,z in sorted(strings.items()) if len(z)>1])
summary['helpers']=dict(local=sum(f['local'] for f in fs),all_called=sum(bool(callers[f['v']]) for f in fs))
summary['main_order']={}
for key,test in [('ps_same',lambda t:any(f['ps']==t for f in groups[t])),
                 ('ps_dos_path',lambda t:t in demo_stems or any(f['paths'] or f['ps']==t for f in groups[t]))]:
    names=[t for t,g in groups.items() if 0x402b40<=g[0]['v']<0x46e310 and test(t)]
    summary['main_order'][key]=dict(order=names,lower=orderstats(names),upper=orderstats([t.upper() for t in names]))
# Pack intact objects after sorting by estimated effort. Use contiguous chunks within each owner as milestones only.
def pack(items):
    dp=[(0,[])]
    for i in range(1,len(items)+1):
        choices=[]
        size=0
        for j in range(i-1,-1,-1):
            size+=items[j]['bytes']
            if size>8192 and i-j>1:break
            penalty=(size-6144)**2/4194304 + (50 if size<4096 else 0)
            choices.append((dp[j][0]+penalty,dp[j][1]+[items[j:i]]))
        dp.append(min(choices,key=lambda x:x[0]))
    return dp[-1][1]
lanes=[];steps=[];lookup={}
for queue in ['core','platform','render','asm','movie','special','vm']:
    group=sorted([u for u in units if u['queue']==queue],key=lambda u:(u['score'],u['largest']))
    batches=pack([u for u in group if u['bytes']<=8192])+[[u] for u in group if u['bytes']>8192]
    def weighted(batch):
        return round(sum(u['score']*u['bytes'] for u in batch)/sum(u['bytes'] for u in batch),2)
    small=[b for b in batches if sum(u['bytes'] for u in b)<4096]
    if len(small)>1 and sum(u['bytes'] for b in small for u in b)<=8192:
        batches=[b for b in batches if b not in small]+[sum(small,[])]
    for batch in sorted(batches,key=weighted):
        name=queue+'-%02d'%(1+sum(l['queue']==queue for l in lanes))
        members=[f for u in batch for f in groups[u['tu_name']]]
        for u in batch:
            u['lane']=name
            lookup[u['tu_name']]=name
        chunks=pack([dict(bytes=f['e']-f['v'],va=f['v']) for f in members]) if total(members)>8192 else []
        for j,chunk in enumerate(chunks):
            steps.append(dict(lane=name,step=j+1,first=hx(chunk[0]['va']),end=hx(byva[chunk[-1]['va']]['e']),
                              n=len(chunk),bytes=sum(r['bytes'] for r in chunk)))
        lanes.append(dict(lane=name,queue=queue,score=weighted(batch),tus=' '.join(u['tu_name'] for u in batch),
            n=len(members),bytes=total(members),leaf=sum(u['leaf'] for u in batch),largest=max(u['largest'] for u in batch),
            n_milestones=len(chunks),low_confidence=' '.join(u['tu_name'] for u in batch if u['confidence']=='low')))
for r in fns:r['lane']=lookup[r['tu_name']]
for file,data in [('lanes',lanes),('milestones',steps),('tus',units),('functions',fns)]:write(file+'.csv',data)
assert len(lookup)==len(units) and sum(l['bytes'] for l in lanes)==summary['bytes']
summary['lanes']=dict(count=len(lanes),by_queue=Counter(l['queue'] for l in lanes),
    target=sum(4096<=l['bytes']<=8192 for l in lanes),oversize=sum(l['bytes']>8192 for l in lanes))
# Cross-check using *outgoing* E8 offsets of retained whole-body hits. Do not feed votes back.
import struct
def targets(i,f,va):
    for k in f['branch']:
        if i.read_va(va+k-1,1)==b'\xe8':
            yield va+k+4+struct.unpack('<i',i.read_va(va+k,4))[0]
votes=[];summary['call_targets']={}
for n in sibs:
    table=defaultdict(Counter)
    for f in fs:
        if f[n]:
            for a,b in zip(targets(img,f,f['v']),targets(images[n],f,f[n])):
                if a in byva:table[a][b]+=1
    counts=Counter()
    for a,c in sorted(table.items()):
        h=byva[a][n]
        outcome=('agree' if {h}==set(c) else 'conflict') if h else ('multiple' if len(c)>1 else 'inferred')
        counts[outcome]+=1
        votes.append(dict(image=n,va=hx(a),tu_name=byva[a]['tu'],body_hit=hx(h) if h else '',outcome=outcome,
                          targets=' '.join(hx(k)+'='+str(v) for k,v in c.most_common())))
    summary['call_targets'][n]=counts
write('call_targets.csv',votes)
def region(a,b):
    g=[f for f in fs if a<=f['v']<b]
    return dict(n=len(g),bytes=total(g),both=sum(bool(f['mdk95'] and f['mdk3dfx']) for f in g),
                **{n:sum(bool(f[n]) for f in g) for n in sibs},neither_raw=sum(not any(f['hits'].values()) for f in g))
summary['regions']={hx(a)+'-'+hx(b):region(a,b) for a,b in [
    (0x401010,0x402b40),(0x402b40,0x46e310),(0x46e310,0x4701d0),(0x4701d0,0x470dc0),
    (0x470dc0,0x474494),(0x474494,0x476ff0),(0x476ff0,0x4793c0),(0x485b80,0x48e13c)]}
summary['alignment']['pilot_zero_sizes']=Counter(f['gap'] for prev,f in zip(fs,fs[1:]) if pilots.get(prev['v']) and pilots.get(f['v']) and prev['tu']!=f['tu'])
summary['alignment']['internal_fill_bytes']=Counter(img.read_va(f['e']-f['pad'],f['pad']).hex() for f in fs if f['pad'] and f['v']<0x4793c0)
summary['alignment']['pilot_fill_bytes']=Counter(img.read_va(f['e']-f['pad'],f['pad']).hex() for f in fs if f['pad'] and pilots.get(f['v']))
for k in series:
    z=[r[k+'_range'].split('..') for r in pool if r[k+'_n'] and groups[r['tu_name']][0]['v']<0x4793c0]
    summary['data'][k]['adjacent_overlap_or_reversal']=sum(a[1]>=b[0] for a,b in zip(z,z[1:]))
# Test whether sibling placement respects the same 16-byte boundaries, holding the prefix size fixed.
for n in sibs:
    align=Counter()
    for f in fs:
        if f['v']>=0x4793c0 or not f[n]:continue
        if f['v'] in cuts:
            base=f[n]-(f['v']-f['base'])
            align['starts']+=1
            align['aligned']+=int(base%16==0)
        elif f['v']%16==0:
            align['internal_16']+=1
            align['internal_still_aligned']+=int(f[n]%16==0)
    summary['alignment'][n]=align
summary['alignment']['other_candidates']=[r['va'] for r in gaps if not r['cut'] and r['relation']=='adjacent'
    and r['va']<'004793c0' and all(byva[word(r['va'])][n] and byva[word(r['va'])][n]%16==0 for n in sibs)]
summary['main_order']['full_stem_test']=orderstats([t.upper() for t in groups if 0x402b40<=groups[t][0]['v']<0x46e310])
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')

print('Mapped',len(fs),'functions to',len(units),'units in',len(lanes),'lanes')
