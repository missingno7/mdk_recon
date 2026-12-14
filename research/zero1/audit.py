"""Read-only proof diagnostics. No batch locks, updates or verifier changes."""
from pathlib import Path
import sys,os,csv,json,copy
from collections import defaultdict,Counter
sys.path.insert(0,'tools')
os.environ['MDK_SCRATCH']='build/z1'
import symbols,gate,promote,object_data as od,common,compare
p=Path('build/z1')
out=Path('research/zero1')
read=common.load_json
hx=lambda v: '' if v is None else f'{v:08x}'
def write(name,items):
 with (out/(name+'.csv')).open('w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=items[0]);w.writeheader();w.writerows(items)
def hits(b):
 x=-1
 while True:
  x=pool.find(b,x+1)
  if x<0:return
  yield origin+x
base=read(p/'current_prior-base.json')
assert base==promote.baseline()
st=symbols.ledger()
cat=symbols.load()
img,funcs,db=ctx=gate.context(st,cat)
ac=symbols.amend(cat,read(out/'amend.json'),img,funcs,st)
actx=img,funcs,symbols.bindings(img,funcs,st,catalog=ac)
strict=read(p/'current_prior-rows.json')
d39=read(p/'current_prior-d39.json')['placements']
pool=img.section_bytes('DGROUP')
origin=img.image_base+img.section('DGROUP').rva
targets=defaultdict(dict)
for line in Path('research/strict5/zero_targets.txt').read_text().splitlines():
 v,n,t,z=line.split()
 targets[t][int(v,16)]=(n,int(z))
obs=[];fields=[];inbound=[];segments=[];others=[];dry=[];diagnostics={};bss=[];stamps={}
for t,wanted in targets.items():
 raw=read(p/(t+'.json'))
 scope=read(p/(t+'_tu.json'))
 tu=scope['tu']
 mod,stamp=build=gate.compile_checked(Path(tu),tu,None)
 assert all(scope[k]==stamp[k] for k in ('profile','options','source_sha256','preprocessed_sha256'))
 assert raw['source_sha256']==stamp['source_sha256'] and scope['options']==raw['options']
 stamps[tu]=stamp
 before={r['va']:r for r in scope['rows'] if r['va'] in wanted}
 plain={r['va']:r for r in raw['rows'] if r['va'] in wanted}
 assert wanted.keys()==before.keys()==plain.keys()
 all_at={r['name']:v for v,r in before.items()}
 at={n:v for n,v in all_at.items() if before[v]['status']=='RELOC_NORMALIZED'}
 extra={'optload':{'load_menu_':0x429100},'ddraw':{'init_direct_draw_':0x473ebc},'setupob':{'setup_one_ob_':0x430cf0}}.get(t,{})
 anchors={**db.data_maps.get(tu,{}),**extra,**all_at}
 sets=[{n:v} for n,v in all_at.items()]
 if len(at)>1:sets.append(at)
 for tag,ct,catalog in [('current',ctx,cat),('amended',actx,ac)]:
  for subset in sets:
   reviewed={n:v for n,v in {**extra,**all_at}.items() if n not in subset and n not in db.data_maps.get(tu,{})}
   diag={}
   try:
    proposed,rs,draft=promote.prepare(copy.deepcopy(st),tu,build,subset,ct,catalog,False,reviewed,diag)
   except ValueError as e:
    result=str(e)
   else:
    result='PASSED prepare'
    print('CHECK SUCCESS',tu,subset,flush=True)
   dry.append(dict(tu=tu,catalog=tag,at={k:hx(v) for k,v in subset.items()},reviewed={k:hx(v) for k,v in reviewed.items()},result=result,rows=[{k:r.get(k) for k in ('name','status','problems','missing','data_errors')} for r in diag.get('rows',[]) if r['name'] in subset]))
 c=gate.GateComparison(mod,*actx,{**extra,**all_at},tu,data_map=anchors,claims=at)
 rows={r['name']:r for r in c.reports()}
 diagnostics[tu]=dict(excluded=c.excluded,errors=c.data_errors,records={mod.segments[i].name:r for i,r in c.obligations.items()},accepted_only=od.obligations(list(rows.values()),gate.accepted(rows.values())))
 for n,v in all_at.items():
  r=rows[n]
  assert r['size']==wanted[v][1]==funcs[v]['size']
  dif=[r['diff_base']+i for i,(a,b) in enumerate(zip(r['got'],r['want'])) if a!=b and i not in r['fields'] and r['diff_base']+i>=v]
  _,i,lo,hi=next(x for x in c.extents if x[0]==n)
  diff=od.different(c,i,lo,hi,v)
  if n in at:assert not diff
  missing=[]
  for m in before[v]['missing']:
   a,label=m.split(' ',1); site=int(a,16)
   f=next(f for f in c.fx[i] if f.off==site-v+lo)
   dest=od.target(c,f)
   segment=mod.segments[dest[0]].name if dest else 'external'
   off=dest[1] if dest else ''
   addr=(img.u32_va(site)+site+4)&0xffffffff if f.self_rel else img.u32_va(site) if site in c.sites else None
   fields.append(dict(va=hx(v),name=n,field=a,label=label,segment=segment,offset=off,kind='REL32' if f.self_rel else 'HIGHLOW' if addr else 'NO HIGHLOW',primary=hx(addr),still_missing=m in r['missing']))
   missing.append(a+' '+label+'='+ (hx(addr) or 'invalid'))
  obs.append(dict(va=hx(v),listed=wanted[v][0],public=n,tu=tu,size=r['size'],raw=plain[v]['status'],scoped=before[v]['status'],body_diff_count=len(dif),first_body_diff=hx(next(iter(dif),None)),independent_DIFF=diff or '',unresolved=len(missing),fields=' | '.join(missing),joint_amended=r['status'],remaining=' | '.join(r['missing']),problems=' | '.join(r['problems']),dependencies=' | '.join(d['name']+'='+d['source'] for d in r['dependencies'] if d['source'] in ('placement','hypothesis','object-data','inventory-table'))))
 cand=defaultdict(list)
 for n,i,lo,hi in c.extents:
  v=anchors.get(n,c.placed[n])
  for f in c.fx[i]:
   if not lo<=f.off<hi:continue
   dest=od.target(c,f)
   if not dest:continue
   d,off=dest
   site=v+f.off-lo if v else None
   addr=img.u32_va(site) if site in c.sites else None
   exclusion=next((x['reason'] for x in c.excluded.get(n,[]) if x['site']==site),'')
   role='STRICT' if hx(v) in strict else 'RN claim' if n in at else 'other'
   entry=dict(tu=tu,segment=mod.segments[d].name,reader=n,va=hx(v),role=role,site=hx(site),offset=off,label=mod.target_name(f),primary=hx(addr),excluded=exclusion,independent_DIFF=(od.different(c,i,lo,hi,v) or '') if v else 'unplaced')
   inbound.append(entry)
   cand[d].append(entry)
 for i,s in enumerate(mod.segments):
  if not s or not s.size or not (od.initialized(s) or od.bss(s)):continue
  fields_i=cand[i]
  proposed={int(e['primary'],16)-e['offset'] for e in fields_i if e['primary'] and not e['excluded']}
  a=c.data_bases.get(i) or (next(iter(proposed)) if len(proposed)==1 else None)
  result='';h='';mh=[];overlap=[]
  if not a and od.initialized(s) and not c.fx[i]:
   hs=list(hits(bytes(s.data)))
   if len(hs)==1:a=hs[0]
  if a:
   if od.initialized(s):
    proof=c.evaluate(i,0,s.size,a)
    b=proof['got']
    result=proof['status']
    if b==img.read_va(a,s.size):
     h=common.sha256_bytes(b)
     mh=list(hits(b))
   else:
    result='zero, no HIGHLOW' if not any(img.read_va(a,s.size)) and not any(a-3<=v<a+s.size for v in c.sites) else 'failed'
   for owner,rec in st['tus'].items():
    for key,item in rec.get('data',{}).items():
     pos=int(item['va'],16)
     if a<pos+item['size'] and pos<a+s.size and (owner,key)!=(tu,s.name):overlap.append(owner+' '+key)
   for va,(owner,r) in strict.items():
    for site,name,dst in r['resolved']:
     if a<=dst<a+s.size:
      others.append(dict(tu=tu,segment=s.name,owner=owner,reader=r['name'],va=va,field=hx(site),symbol=name,target=hx(dst),offset=dst-a,foreign=tu!=owner))
  offsets=lambda role: ' '.join(map(str,sorted({e['offset'] for e in fields_i if not e['excluded'] and e['role']==role})))
  segments.append(dict(tu=tu,segment=s.name,size=s.size,base=hx(a),existing=s.name in st['tus'].get(tu,{}).get('data',{}),whole_buffer=result,sha256=h,hits=len(mh) if h else '',first_hits=' '.join(map(hx,mh[:4])),strict_offsets=offsets('STRICT'),rn_offsets=offsets('RN claim'),excluded=' '.join(sorted(set(e['reader'] for e in fields_i if e['excluded']))),own_confirmed=' '.join(c.data_sources.get(i,[])),overlap=' '.join(overlap),error=c.data_errors.get(s.name,'')))
  if od.bss(s):
   d=d39.get(tu,{})
   bss.append(dict(tu=tu,base=hx(a),size=s.size,errors=' | '.join(d.get('errors',[])),strict_starts=' '.join(map(str,sorted(set(e['offset'] for e in d.get('fields',[]) if e.get('anchor'))))),fields=len(d.get('fields',[])),publics=' '.join(f'{o}={n}' for n,j,o,l in mod.publics if j==i)))
 print(t,[(x['public'],x['joint_amended'],x['body_diff_count']) for x in obs if x['tu']==tu],c.data_errors,flush=True)
assert promote.baseline()==base
for name,data in [('obligations',obs),('fields',fields),('inbound',inbound),('segments',segments),('strict_refs',others),('bss',bss)]:write(name,data)
for name,data in [('dry_runs',dry),('diagnostics',diagnostics),('stamps',stamps)]:common.dump_json(out/(name+'.json'),data)
