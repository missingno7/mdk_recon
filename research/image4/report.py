from audit import *
from bisect import bisect_left
import json
out=image.OUT
live=lane/'live'
missing=set(undefined((live/'image.log').read_text(encoding='latin1')))
assert set(lsites)-{int(r['linked'],16) for r in refs if r['mode']=='HIGHLOW'}=={0x493d20,0x493fdc,0x493fe8}
assert not tally['unresolved'] and len(fields)==4*len(refs)
assert len(o.data)==len(l.data) and not pe.census(o)[1] and not pe.census(l)[1]
assert o.section_bytes('.idata')==l.section_bytes('.idata')
assert all(vars(s)==vars(l.section(s.name)) for s in o.sections)
countref=Counter(r['external'] for r in refs)
extra_starts={b:(n,t,k,c) for b,n,t,k,c in extra}
# Exclusive explanations for mismatches in fixed-offset view. The complete reference
# table also includes unchanged fields, and both ends of each displacement.
causes={
'stub':'WLINK default DOS text and e_lfanew shift the PE header 16 bytes',
'clock':'link timestamp',
'entry':'CRT entry follows moved startup member',
'directory':'relocation block sizes and pad counts',
'GOG':'D58 distributed opcode change',
'redirect':'play/nocd.c changes verify_cd destination',
'end label':'play/decoder_end.asm follows appended game units',
'shadow':'st4 precedes movie archive and wins duplicate definitions',
'clip':'clip600 dword alignment versus observed paragraph',
'late':'six appended game objects move themselves and intervening code',
'crt':'early VGA and decoder, appended code and play helper move runtime',
'swap':'late password_shift defers tolower past eight runtime members',
'movie':'OMF _TEXT before CRT, context first in COFF .text, input tables before setup',
'thunk':'net AUTO length change moves transfer start',
'data':'scattered st3 initializers, missing words, late strikean and alignment',
'decoder':'decoder _DATA joins initial Watcom data instead of following COFF data',
'const':'shift after decoder and overlay data, late game constants and duplicated DROP',
'sdk':'DX3 .rdata follows shifted XI/YI in same GUID order',
'mvedata':'movie storage split across st4, COFF .data and decoder _DATA',
'rtdata':'runtime contributions follow changed game data and movie order',
'globals':'st1/st2 shared pools and packed state appended and internally reordered, loading and streamer inverted',
'scratch':'st4 FP scratch missing between abortcon and bni',
'stream':'stream_light appended in st4, outside state_scale/timer interval',
'common':'movie BSS emitted by st4 before CRT instead of after',
'rtbss':'runtime BSS follows movie and duplicate overlay storage',
'gap':'alignment, unclaimed zeros and section fill',
'unknown':'missing x87 bias pair after allocenm, owner unproven',
'blocks':'rebuilt page headers, ABSOLUTE entries and file tail',
'sequence':'earlier shifted pages or entries change stream position of stationary sites',
'fixorder':'decoder assembler fixup sequence within code and data differs',
}
def movement(r):
    a,b,n,m,t,key,kind=r
    if a<0x490000:
        if 'clip600' in t:return 'clip'
        if 0x47aff7<=a<0x47b69f:return 'swap'
        if kind=='runtime':return 'crt'
        if 'mve_' in t or kind=='SDK':return 'movie'
        return 'thunk' if kind=='thunk' else 'late'
    if a<0x49c000:
        if 'mve_decode' in t:return 'decoder'
        if kind=='GUID':return 'sdk'
        if 'mve_' in t or t=='play/st4.c':return 'mvedata'
        if kind=='runtime':return 'rtdata'
        if key.startswith('CONST') or kind=='literal':return 'const'
        return 'data'
    if a<0x501474:return 'scratch'
    if a<0x57f870:return 'globals'
    if a<0x599974:return 'stream'
    return 'rtbss' if kind=='runtime' else 'common'
for r in refs:
    v=int(r['site'],16)
    dst=orig(int(r['target'],16))
    if r['binding'] in ['shadow','redirect','end label']:c=r['binding']
    elif r['mode']=='rel32' and (not dst or dst[0]==dst[1] or abs(orig(v)[1]-orig(v)[0])>abs(dst[1]-dst[0])):c=movement(orig(v))
    elif r['binding']=='boundary':c='rtdata'
    else:c=movement(dst) if dst else 'gap'
    r['cause']=c if r['changed'] else ''
save('references',refs)
sites={int(r['site'],16):r for r in refs}
def metric(a,b,n):
    x,y=view(o,a,n),view(l,b,n)
    d=count(x,y)
    rs=[sites[v] for v in range(a,a+n) if v in sites]
    p=int(a<=0x402945<a+n)
    rem=d-p-sum(r['changed'] for r in rs)
    assert rem==0,(a,b,rem)
    return dict(different=d,highlow=sum(r['mode']=='HIGHLOW' for r in rs),rel32=sum(r['mode']=='rel32' for r in rs),
                redirected=sum(r['binding'] in ('redirect','shadow','end label') for r in rs),GOG=p,unexplained=rem)
def row(a,b,n,t,k,group):
    r=dict(oracle=hx(a),linked=hx(b),delta=b-a,module=t,symbol=k,kind=group,section=region(o,a),
           oracle_size=n,linked_size=n,placement=movement(orig(a)) if a!=b else '')
    if a>=0x49c000:r.update(dict.fromkeys(metric_keys,''))
    else:r.update(metric(a,b,n))
    return r
metric_keys=list(metric(*pairs[0][:3]))
regions=[row(a,b,n,t,k,g) for a,b,n,m,t,k,g in pairs]
deltas(o,l,regions)
save('regions',regions)
func=[]
for a,f in fs.items():
    u,b,n,m,t,k,g=orig(a)
    assert a+f['size']<=u+n
    if g=='thunk':k=next(name for _,name,x in o.imports() if x==o.u32_va(a+2))
    if g=='runtime':k='/'.join(f.get('names',[])) or k
    func.append(row(a,b+a-u,f['size'],t,k,f['kind']))
save('functions',func)
# Reconcile the MAP, including hidden local definitions. The window is not a type size.
variables=[]
for t,i,s,b,m in pieces:
    if b<0x490000:continue
    names=[(off,k,local) for k,j,off,local in objects[t].publics if i==j] if t in objects else [(0,k,False) for z,k in pub if z==t]
    for off,k,local in sorted(names):
        end=min([z for z,name,_ in names if z>off and name not in aliases]+[m])
        y=b+off
        q=linked(y)
        ext=symbols.scoped(t if local else '',k)
        cat=db.get(ext)
        a=q[0]+y-q[1] if q else next((v for tt,kk,v,bb,nn,kkk in overlay if tt==t and k==kk),None)
        variables.append(dict(module=t,segment=s,name=k,local=int(local),linked=hx(y),window=end-off,oracle=hx(a),
                    catalog=hx(cat),status=db.status.get(ext,''),difference=y-a if a else '',
                    owner=aliases.get(k,('',0))[0],selected=int((t,k) in pub),consistent=int(cat==a) if cat else ''))
save('variables',variables)
catrows=[]
for k,a in sorted(db.items(),key=lambda z:z[1]):
    if not 0x490000<=a<0x59b000:continue
    q=orig(a)
    name=k.split('::')[-1]
    y=bound.get(name) if '::' not in k else None
    z=q[1]+a-q[0] if q else None
    catrows.append(dict(oracle=hx(a),section=region(o,a),name=k,status=db.status[k],unit=q[4] if q else '',
                        mapped=hx(z),public=hx(y),public_delta=y-a if y else '',mapped_delta=z-a if z else '',
                        relation='shadow' if y and y!=z else 'PUBLIC' if y else 'interior or local' if q else 'unpaired'))
save('catalog',catrows)
ov=[]
for t,k,a,b,n,q in overlay:
    action='remove duplicate' if q else 'keep metadata' if k not in missing else 'recover storage'
    ov.append(dict(unit=t,symbol=k,oracle=hx(a),linked=hx(b),length=n,owner=q[4] if q else '',offset=a-q[0] if q else '',
                   W1027=int(k in dups),selected=int((t,k) in pub),uses=countref[k],action=action))
for k,(owner,delta) in aliases.items():
    assert bound[k]==bound[owner]+delta
    ov.append(dict(unit='play/views.c',symbol=k,oracle=hx(db.get(k)),linked=hx(bound[k]),length=0,owner=owner,offset=delta,
                   W1027=0,selected=1,uses=countref[k],action='keep alias' if k in missing else 'remove unused'))
for k,t in [('_set_file_pointer_thunk','play/decoder_end.asm'),('play_disc_present_','play/nocd.c')]:
    ov.append(dict(unit=t,symbol=k,oracle=hx(db.get(k)),linked=hx(bound[k]),length=0 if k.startswith('_') else 12,
                   owner='',offset='',W1027=0,selected=1,uses=countref[k],action='export decoder end' if k.startswith('_') else 'omit for historical link'))
save('overlay',ov)
save('undefined',[dict(symbol=k,working=int(k in missing),provider=next(t for t,x in pub if x==k),alias=aliases.get(k,('',0))[0],
                       catalog=hx(db.get(k)),uses=countref[k]) for k in sorted(undef)])
# Segment census. Record both emitted segment alignment and the gap before it.
def alignment(t,i):
    if t not in objects:return 16 if t.startswith('dinput/') else 8
    seg=objects[t].segments[i]
    return seg.align if objects[t].dialect=='coff' else {1:1,2:2,3:16,4:256,5:4}.get(seg.align,1)
aligned={b:alignment(t,i) for t,i,s,b,n in pieces}
contrib=[]
for t,i,s,b,n in pieces:
    rr=[r for r in regions if b<=int(r['linked'],16)<b+n]
    a=[int(r['oracle'],16) for r in rr]
    contrib.append(dict(module=t,index=i,segment=s,section=region(l,b),linked=hx(b),size=n,alignment=aligned[b],
               oracle_first=hx(min(a) if a else None),paired=sum(r['oracle_size'] for r in rr),
               deltas=' '.join(map(str,sorted(set(r['delta'] for r in rr)))),
               **{k:sum(r[k] or 0 for r in rr) if b<0x49c000 else '' for k in metric_keys}))
save('contributions',contrib)
unit=[]
def start(t,i):
    return min((r[i] for r in pairs if r[4]==t and r[0]<0x490000),default=None)
rank={t:j for j,t in enumerate(sorted([t for t,m in modules if start(t,0)],key=lambda t:start(t,0)))}
for j,(t,member) in enumerate(modules):
    rr=[r for r in regions if t==r['module'] and r['section']=='AUTO']
    row0=dict(module=t,map_rank=j,d34_rank=src.index(t) if t in frozen else '',input_rank=order.index(t) if t in order else '',
            auto_rank=rank.get(t,''),oracle=hx(start(t,0)),linked=hx(start(t,1) if t!='play/nocd.c' else bound['play_disc_present_']),
            paired_AUTO=sum(r['oracle_size'] for r in rr),**{k:sum(r[k] for r in rr) for k in metric_keys})
    unit.append(row0)
save('modules',unit)
assert [t for t,_ in modules if t in src and '/movie/' not in t]==[t for t in src if '/movie/' not in t]
gaps4=[]
for sec in ['AUTO','DGROUP','.bss']:
    for side,img in enumerate([o,l]):
        pos=img.image_base+img.section(sec).rva
        stop=pos+img.section(sec).rawsize
        spans=[(r[side],r[2],r[4],r[5],aligned.get(r[1],1),'paired') for r in pairs if pos<=r[side]<stop]
        if side:spans.extend((b,n,t,k,aligned.get(b,1),c) for b,n,t,k,c in extra if pos<=b<stop)
        for a,n,t,k,al,c in sorted(spans)+[(stop,0,'end','',1,'end')]:
            assert pos<=a
            def span(v,size,kind):
                data=view(img,v,size)
                gaps4.append(dict(side='linked' if side else 'oracle',section=sec,start=hx(v),size=size,nonzero=sum(map(bool,data)),
                                  kind=kind,module=t,symbol=k,alignment=al))
            if a>pos:
                label='tail' if not n else 'alignment' if objcert.align(pos,al)==a else 'zero gap'
                if any(view(img,pos,a-pos)):
                    assert pos==0x4900f0 and a==0x4900f8
                    label='unowned words'
                span(pos,a-pos,label)
            if c in ['repeat','nocd']:span(a,n,c)
            pos=a+n
save('gaps',gaps4)
# Compare site identities with physical stream ranks, plus within-pair order.
rmap={int(r['site'],16):int(r['linked'],16) for r in refs if r['mode']=='HIGHLOW'}
assert rmap.keys()==osites.keys() and len(set(rmap.values()))==len(rmap)
rrank={v:j for j,v in enumerate(lsites)}
per=defaultdict(list)
for a in osites:per[orig(a)].append(a)
permuted=set()
for k,vs in per.items():
    expected=sorted(vs,key=lambda a:rrank[rmap[a]])
    permuted.update(a for a,d in zip(vs,expected) if a!=d)
relrows=[]
for j,(a,x) in enumerate(osites.items()):
    b=rmap[a]
    relrows.append(dict(oracle=hx(a),linked=hx(b),module=orig(a)[4],oracle_offset=x,linked_offset=lsites[b],
              oracle_rank=j,linked_rank=rrank[b],local_rank_changed=int(a in permuted)))
for b in lsites.keys()-set(rmap.values()):
    relrows.append(dict(oracle='',linked=hx(b),module=next(t for v,n,t,k,c in extra if v<=b<v+n),
                        oracle_offset='',linked_offset=lsites[b],oracle_rank='',linked_rank=rrank[b],local_rank_changed=''))
save('relocations',relrows)
def stream(img,slots,sites):
    return dict(blocks=slots.count('block header')//8,pads=slots.count('ABSOLUTE padding')//2,highlow=len(sites),
                directory=img.dirs[5][1],tail=slots.count('file fill'))
relstats=dict(oracle=stream(o,oslots,osites),linked=stream(l,lslots,lsites),intersection=len(osites.keys()&lsites.keys()),
              stationary=sum(a==b for a,b in rmap.items()),same_rank=sum(j==rrank[rmap[a]] for j,a in enumerate(osites)),
              same_offset=sum(osites[a]==lsites[b] for a,b in rmap.items()),local_rank_changed=Counter(orig(a)[4] for a in permuted))
# Disjoint, exhaustive file-offset runs sorted by cause. Correspondence has priority
# over placement when the same byte would fail even at its paired location.
labels,hfields=headers(o,l)
headers4={'DOS stub and offset':'stub','PE header shift':'stub','timestamp':'clock','entry point':'entry','PE sizes and offsets':'directory'}
def cause(sec,j):
    if sec=='headers':return headers4[labels[j]]
    if sec=='.reloc':
        v=oslots[j]
        if type(v)!=int:return 'blocks'
        if v in permuted and 'mve_decode' in orig(v)[4]:return 'fixorder'
        return 'sequence' if rmap[v]==v else movement(orig(v))
    a=0x400000+o.section(sec).rva+j
    if a==0x402945:return 'GOG'
    q=orig(a)
    if not q:return 'unknown' if 0x4900f0<=a<0x4900f8 else 'gap'
    b=q[1]+a-q[0]
    if a in fields and view(o,a,1)!=view(l,b,1):return fields[a]['cause']
    assert a!=b
    return movement(q)
ranges=defaultdict(list)
summary={}
for sec in ['headers']+[s.name for s in o.sections]:
    offset,size=(0,1024) if sec=='headers' else (o.section(sec).rawoff,o.section(sec).filesize)
    counts=Counter()
    for j in range(size):
        i=offset+j
        if o.data[i]==l.data[i]:continue
        c=cause(sec,j)
        counts[c]+=1
        runs=ranges[c]
        if runs and runs[-1][0]+runs[-1][1]==i:runs[-1][1]+=1
        else:runs.append([i,1])
    rr=[r for r in regions if r['section']==sec]
    summary[sec]=dict(offset=offset,size=size,different=sum(counts.values()),causes=counts,paired=sum(r['oracle_size'] for r in rr),
                      **{'paired_'+k:sum(r[k] or 0 for r in rr) for k in metric_keys})
assert sum(d['different'] for d in summary.values())==count(o.data,l.data)
dump_json(out/'causes.json',{k:dict(description=v,bytes=sum(n for x,n in ranges[k]),file_offset_length=ranges[k]) for k,v in causes.items()})
stats={}
for g in set(r['kind'] for r in func):
    rr=[r for r in func if r['kind']==g]
    stats[g]=dict(total=len(rr),same_va=sum(not r['delta'] for r in rr),equal=sum(not r['different'] for r in rr),
                  both=sum(not (r['different'] or r['delta']) for r in rr),different=sum(r['different'] for r in rr))
summary4=dict(paths=load_json(lane/'paths.json'),hashes=load_json(lane/'hashes.json'),oracle=sha256_bytes(o.data),
              linked=sha256_bytes(l.data),sections=summary,different=count(o.data,l.data),headers=hfields,bindings=tally,
              functions=stats,relocs=relstats,publics=len(pub),inputs=len(src),D34=len(frozen),undefined=len(undef),live=len(missing))
dump_json(out/'summary.json',summary4)
print('Raw differences',summary4['different'])
# Reverse WLINK's per-page groups of up to 256 records, keeping each group intact.
def unpack(sites):
    pages=defaultdict(list)
    for a in sites:pages[a>>12].append(a)
    for page,r in pages.items():
        first=len(r)%256 or 256
        pages[page]=sum([r[i:i+256] for i in range(first,len(r),256)][::-1],[])+r[:first]
    return pages
# Re-create the linked order from module/fixup order. SDK sites are section ordered.
orderfx=[]
for t,_ in modules:
    if t in objects:
        for f in objects[t].fixups:
            if not f.self_rel and objects[t].segments[f.seg].cls!='DWARF':
                orderfx.append(bases[t,f.seg]+f.off)
    elif t.startswith('dinput/'):
        orderfx.extend(sorted(v for v in fx if linked(v) and linked(v)[4]==t))
orderfx.extend(range(transfer+108*6+2,transfer,-6))
assert set(orderfx)==set(lsites) and len(orderfx)==len(lsites)
def pack(ordered):
    pages=defaultdict(list)
    for a in ordered:pages[a>>12].append(a)
    body=bytearray()
    for pg,values in sorted(pages.items()):
        entries=sum([values[i:i+256] for i in range(0,len(values),256)][::-1],[])
        body.extend(struct.pack('<II',(pg<<12)-0x400000,8+2*(len(entries)+(len(entries)%2))))
        for a in entries:body.extend(struct.pack('<H',0x3000+(a%4096)))
        if len(entries)%2:body.extend(bytes(2))
    return bytes(body)
pred=pack(orderfx)
print('prediction',len(pred),count(pred,l.section_bytes('.reloc')[:len(pred)]))
dat=unpack(osites)
# What survives after undoing page splits and matching identities within a module?
def own_order(pages,lookup):
    by=defaultdict(list)
    for vs in pages.values():
        for v in vs:
            q=lookup(v)
            if q:by[q[4],region(o,q[0])].append(v)
    return by
aa=own_order(dat,orig)
bb=own_order(unpack(lsites),linked)
moved={str(k):sum(rmap[a]!=b for a,b in zip(vs,bb[k],strict=True)) for k,vs in aa.items() if [rmap[v] for v in vs]!=bb[k]}
print('moved',moved)
evidence={}
for key in ['mdkd3d','mdk95','mdk3dfx']:
    img=pe.load(key)
    raw=view(o,0x4900f0,8)
    sec=img.section('DGROUP')
    a=img.image_base+sec.rva+img.section_bytes(sec.name).find(raw)
    assert img.section_bytes(sec.name).count(raw)==1 and view(img,a-144,144)==view(o,0x490060,144)
    words=[v for v in sorted(img.reloc_sites()) if a<=img.u32_va(v)<a+8]
    print(key,hx(a),len(words),Counter(view(img,v-2,2).hex() for v in words),Counter(view(img,v+4,2).hex() for v in words))
    evidence[key]=dict(address=hx(a),words=struct.unpack('<ff',raw),sites=[hx(x) for x in words])
    assert all(img.u32_va(v)==a+4 and view(img,v-2,2)==bytes.fromhex('d805') and view(img,v+4,2)==bytes.fromhex('dd1d') for v in words)
assert pred==l.section_bytes('.reloc')[:l.dirs[5][1]]
assert pack(sorted(orderfx))!=pred
assert pack([v for vs in dat.values() for v in vs])==o.section_bytes('.reloc')[:o.dirs[5][1]]
assert all('mve_decode' in k for k in moved)
# Rejected control: change one reference target by one byte in the input to the classifier.
assert resolve(0x479160,0x47f901,'play_disc_present_',0)[0]=='unresolved'
assert resolve(0x490014,0x490005,'',0)[0]=='unresolved'
# Full independent replay of the saved run-length sets, including nonoverlap.
marked=bytearray(len(o.data))
for k,vs in load_json(out/'causes.json').items():
    for i,n in vs['file_offset_length']:
        assert not any(marked[i:i+n])
        marked[i:i+n]=bytes([1])*n
assert marked==bytes(a!=b for a,b in zip(o.data,l.data,strict=True))
clean=pe.PE((lane/'clean/clean.exe').read_bytes())
summary4.update(trials=load_json(lane/'trials.json'),bias=evidence,deserialized_order_differences=moved,
               clean_stream=stream(clean,*rel_entries(clean)),
               build_sha256={str(x.relative_to(lane)):sha256_file(x) for x in [w/'image.exe',work/'MDKD3D.EXE',live/'image.exe',lane/'clean/clean.exe']})
summary4['overlay_actions']=Counter(x['action'] for x in ov)
summary4['catalog_counts']=Counter(x['section'] for x in catrows)
summary4['dirty_vs_snapshot']=[t for t in src if sha256_file(w/t)!=summary4['hashes'][t]]
summary4['relocation_prediction_sha256']=sha256_bytes(pred)
dump_json(out/'summary.json',summary4)
print('Verified',len(marked),'bytes')
# Keep raw rank changes separate from changes after reversing WLINK page grouping.
position={b:j for key,vs in bb.items() for j,b in enumerate(vs)}
rank0={a:j for key,vs in aa.items() for j,a in enumerate(vs)}
for r in relrows:
    r['unit_section_before']=rank0.get(int(r['oracle'] or '0',16),'')
    r['unit_section_after']=position.get(int(r['linked'],16),'')
save('relocations',relrows)
assert len(dups)==32 and sum(x['W1027'] for x in ov)==32
assert {k for k in aliases if countref[k]}==missing.intersection(aliases)
assert all(x['consistent']!=0 for x in variables)
assert sum(x['different'] for x in func if x['kind']=='import thunk')==0
for name,rows in [('regions',regions),('functions',func),('contributions',contrib)]:
    for x in rows:
        x['after_fixup_mask']=x['GOG']+x['unexplained'] if x['GOG']!='' else ''
    save(name,rows)
