"""Separate Watcom's stack names from register conflicts, using observed compiler records.
The alias VA check is diagnostic only. Gate results come from untouched project tools."""
import local
local.route()
from globals_test import *
import hashlib, time
from concurrent.futures import ThreadPoolExecutor
import wcctrace, gate, symbols, compare
from stackslots import trace

def signature(seq):
    return hashlib.sha256(repr(seq).encode()).hexdigest()[:12]
def summary(lst):
    return [(v['id'],v['offset'],v['size'],v['savings'],v['flags']) for v in lst]
def observe(task):
    label,i=task
    src=path(label,i)
    folder=D/('t'+src.stem)
    rel=TU.removeprefix('src/')
    raw=trace.observe(src,folder,rel)
    (folder/'digest.txt').write_text(raw['sha256'])
    pos=next(j for j,(_,name) in enumerate(raw['publics']) if name==slots.PUB)
    a=raw['passes'][pos]
    got=slots.function_code(folder/'plain.obj')
    (folder/'stack.json').write_text(json.dumps(a))
    meta,reg=wcctrace.collect(src,rel,slots.PUB,folder,['sort'])
    assert slots.function_code(folder/'plain.obj')==got
    assert raw['sha256']==meta['sha256']
    rr=[z['before'] for z in reg['sort'] if 'before' in z]
    (folder/'reg.json').write_text(json.dumps(rr))
    unordered=a['rough'][0]
    nlate=len(a['before'])-len(a['rough_sorted'][-1])
    keys=[(k['id'],k['offset'],k['size'],k['loc']) for k in a['after'] if k['loc']<0 and not k['flags']&2]
    weighted=[(k['name'],k['savings']) for k in rr[0]]
    m=slots.metrics(got)
    info=dict(body=label,id=i,full_size=len(got),full_masked_bytes=m['bytes'],unaligned_insns=m['regions'],ebp_diff=m['ebp'],
              rough=len(unordered),late=nlate,final=len(a['before']),conflicts=len(rr[0]),
              class1=sum(k[0]=='class1' for k in weighted),rough_sig=signature(summary(unordered)),
              home_sig=signature(keys),code_sig=signature(got),other_regs_sig=signature([x for x in weighted if x[0]!='class1']))
    return info
def check(task):
    label,i=task
    f=path(label,i)
    folder=D/('t'+f.stem)
    m=compare.object_module(folder/'plain.obj')

    assert trace.digest(f)==(folder/'digest.txt').read_text()
    if not hasattr(check,'ctx'):check.ctx=gate.context(symbols.ledger())
    ctx=check.ctx
    c=gate.GateComparison(m,*ctx,compare.placements([],None,TU),TU)
    r=next(r for r in c.reports() if r['name']==slots.PUB)
    mask=slots.function_code(folder/'plain.obj')
    assert len(mask)==r['size']
    va=0
    sites=[]
    if i:
        exp,typ,alias,a,*_=rows[i-1]
        va=int(a,16)
        lo=r['offset']
        si=c.publics[slots.PUB][0]
        for fix in m.fixups:
            if fix.seg!=si or not lo<=fix.off<lo+r['size'] or m.target_name(fix)!='_'+alias:continue
            add=int.from_bytes(m.segments[si].data[fix.off:fix.off+4],'little')+int(fix.disp or 0)
            sites.append((fix.off-lo,va+add))
        assert sites,(label,i,alias)
        # Compare intended binding + OMF addends to PC when instruction addresses still align.
        assert all(va<=x<va+(12 if typ=='Point3D' else 4) for _,x in sites),sites
    matches=sum(ctx[0].u32_va(VA+o)==t for o,t in sites)
    if i and label=='near' and mask==slots.function_code(D/'tnear00/plain.obj'):
        assert matches==len(sites)
        assert sorted(o for o,_ in sites)==[int(z,16) for z in list(csv.DictReader((HERE/'global_access.csv').open()))[i-1]['pc_fixup_offsets'].split()]
    return dict(raw_gate=r['status'],resolved=len(r['resolved']),missing=len(r['missing']),alias_sites=len(sites),
                alias_matches_at_original_offsets=matches)
def isolated(job):
    label,i=job
    p=subprocess.run([sys.executable,__file__,'worker',label,str(i)],capture_output=True,text=True)
    if p.returncode:raise RuntimeError(p.stderr[-1800:])
    return json.loads(p.stdout)

def main():
    if 'worker' in sys.argv:
        print(json.dumps(observe((sys.argv[2],int(sys.argv[3])))))
        return
    data=list(csv.DictReader((D/'scores.csv').open()))
    tasks=[(r['body'],int(r['id'])) for r in data if r['body'] in ('near','ps') or
        r['body']=='src' and int(r['score'])<=7616 and int(r['id']) in (0,9,23,33,35) or
        r['body'] in ('roll','bank') and int(r['id']) in (0,2,10,23,24,29)]
    if 'check' not in sys.argv:
        with ThreadPoolExecutor(4) as pool:
            got=[]
            for j,item in enumerate(pool.map(isolated,tasks)):
                got.append(item)
                if j%10==0:print(j,item,flush=True)
                dump(D/'traced.csv',got)
    info=list(csv.DictReader((D/'traced.csv').open()))
    for r in info:r.update(check((r['body'],int(r['id']))))
    dump(D/'full.csv',info)
    for k in ['near','ps']:
        print(k,collections.Counter((x['rough'],x['late'],x['final'],x['conflicts'],x['class1'],x['ebp_diff'],x['unaligned_insns']) for x in info if x['body']==k))
if __name__=='__main__':main()
