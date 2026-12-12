"""Diagnostic only. Measure against locked PE operands, using unproven pilot identities."""
import csv, re, ast, collections, struct
from probe import *
from layout_model import *
from controls import phase
from solve import solve
import pe

CHUNKS=dict(chunks=4,trailanim=4,traildim=12,slime=20,slimedim=60,bubble=8,bubdim=24,
            wmibtex=4,unusedchunks=426,processing_chunk=4,slimeuv=1280,blituv=2048,
            bubuv=128,trailuv=128,slimemat=280,bubmat=112,trailmat=56,blitmat=448,nblits=4)
# Explicit sized event inventories from the candidate declarations.
OBJECTS={'palloc/abortcon':dict(selection=4,saved_palette=4),'palloc/chunks':CHUNKS,
    'palloc/allocenm':dict(tripnts=144),'pmem/mem':dict(initialized=4,options=4,guard=4,heap=68),
    'pgif/loadmats':dict(materials=24,fallback_material=4),'psnd/3d_sound':dict(sound=7888,lastmode=4)}
INITS='saved_palette processing_chunk tripnts initialized options guard lastmode'.split()
LOCALS=['tripnts','lastmode']
def definitions(tu):
    return [dict(name=n,size=sz,align=1 if n=='unusedchunks' else 4,
                 kind='data' if n in INITS else 'bss',local=n in LOCALS)
            for n,sz in OBJECTS.get(tu,{}).items()]

def pool(tu,src,rel):
    # Source string inventory. Account for macros, right-to-left call arguments and
    # per-function materialized FP widths separately. These are annotated inputs.
    strings=list(dict.fromkeys(ast.literal_eval(s) for s in re.findall(r'"(?:\\.|[^"\\\n])*"',src)))
    path='..\\mdksrc\\'
    if path in strings:
        strings.remove(path)
        strings.insert({'pmem/mdkfopen':4,'palloc/chunks':9,'pgif/gifread':1}.get(tu,0),path+str(rel))
    if tu=='pmem/mem':
        kind=strings.index('Level')
        vals=strings[kind:kind+3]
        del strings[kind:kind+3]
        strings[kind+7:kind+7]=vals
    seq=[dict(name=s,kind='string',init=(tu=='pmem/mem' and i==0)) for i,s in enumerate(strings)]
    def floats(at,sizes,values):
        assert len(values)==len(sizes)
        seq[at:at]=[dict(name='fp%d'%i,kind='fp',size=size,value=values[i]) for i,size in enumerate(sizes)]
    if tu=='palloc/allocenm':
        floats(4,[8],[0.5])
    if tu=='palloc/chunks':
        floats(len(seq),[8]*8,[1/32768,0.00002,-0.5,0.5,1/16384,14/16384,0.333333,14/16384])
    if tu=='psnd/3d_sound':
        floats(2,[4,8,8,8,4,8,8,8]+[4,8,8,8,8,8,4,4,4,8,8,8],
               [30,1100,0.25,3,32767,20,250,1/230,30,1100,0.25,3,4,2,280,1/384,400,0.75,1.3,32767])
    return seq

def placements(lane,stem):
    path=ROOT/'candidates'/lane/('functions.csv' if lane=='pmem' else 'results.csv')
    with path.open() as f:
        return {r.get('public') or r['name']+'_':int(r['va'],16) for r in csv.DictReader(f)
                if Path(r['tu']).stem==stem}

def segment_bases(lane,rel):
    data=json.loads((ROOT/'candidates'/lane/'bindings.json').read_text())['symbols']
    prefix='src/'+rel.as_posix()+'::segment:'
    bases={n[len(prefix):]:int(d['va'],16) for n,d in data.items() if n.startswith(prefix)}
    if rel.stem=='loadmats':
        bases['_BSS']=int(data['_materials']['va'],16)
    if rel.stem=='chunks':
        bases['_TEXT']=0x404b00
    return bases

def sites(m,placements,img,inventory,relocs,bases):
    """Keep only whole extents with all non-fixup bytes equal and HIGHLOW at field."""
    code=m.segments[1]
    funcs=sorted((o,n) for n,i,o,_ in m.publics if i==1 and n in placements)
    fields=[]
    skipped=[]
    matched=[]
    pubs={n:(m.segments[i].name,o) for n,i,o,l in m.publics if i!=1}
    for k,(o,n) in enumerate(funcs):
        va=placements[n]
        length=funcs[k+1][0]-o if k+1<len(funcs) else code.size-o
        if length!=inventory.get(va):
            skipped.append([n,'extent',length,inventory.get(va)])
            continue
        oracle=img.read_va(va,length)
        fixups=[f for f in m.fixups if f.seg==1 and o<=f.off<o+length]
        mask={j-o for f in fixups for j in range(f.off,f.off+f.size())}
        if any(oracle[j]!=code.data[o+j] for j in range(length) if j not in mask):
            skipped.append([n,'body'])
            continue
        matched.append(n)
        for f in fixups:
            field=va+f.off-o
            t=m.target_name(f)
            if f.self_rel or f.size()!=4 or field not in relocs:
                continue
            if t.startswith('seg:'):
                seg=t[4:]
                symbol=0
            elif t in pubs:
                seg,symbol=pubs[t]
            else:
                continue
            if seg not in bases:
                continue
            add=int.from_bytes(code.data[f.off:f.off+4],'little',signed=True)+f.disp
            target=img.u32_va(field)
            fields.append(dict(function=n,field=field,segment=seg,target=target,rel=target-bases[seg],
                               reference=t,addend=add,candidate_rel=symbol+add,
                               agrees=target==bases[seg]+symbol+add))
    return fields,matched,skipped

def chunks(src,first,fields,img,inventory,relocs,bases,places,m):
    obs=collections.defaultdict(set)
    for r in fields:
        if r['segment']=='_BSS':
            obs[r['reference'][1:]].add(r['rel']-r['addend'])
    assert all(len(offsets)==1 for offsets in obs.values())
    observed={n:next(iter(offsets)) for n,offsets in obs.items()}
    prior={d['name'][1:]:int(d['inferred_pc_va'],16)-bases['_BSS']
           for d in csv.DictReader((ROOT/'candidates/palloc/bss.csv').open())}
    # GetBlit is size-DIFF. Separate PE-only evidence, no translated candidate fields.
    # At 404fa5 and 404fd7 the index is scaled by 256 (32 TexUVs per blit).
    extra={site:img.u32_va(site) for site in [0x404faf,0x404fde]}
    assert set(extra)<=relocs and len(set(extra.values()))==1
    observed['blituv']=extra[0x404faf]-bases['_BSS']
    assert prior==observed
    items=[dict(name=n,size=sz,offset=observed[n]) for n,sz in CHUNKS.items() if n!='processing_chunk']
    save('chunks.json',items)
    fixed=solve(items)
    assert fixed['status']=='names_or_slots_must_change'
    sparse=solve(items,slots=[0,1,2,3,4,5,6,7,30,31,32,55,56,57,58,80,81,82])
    assert sparse['status']=='fixed_names'
    ps1=[d for d in json.loads((ROOT/'research/ps1/globals.json').read_text()) if d['unit']==7 and d['name'] in CHUNKS]
    ps1names=[d['name'] for d in ps1]
    assert ps1names==list(CHUNKS)[:10]
    # The first nine PS1 BSS entries alone, restricted to relative *order*.
    subset=sorted((d for d in items if d['name'] in ps1names),key=lambda d:d['offset'])
    phases=[]
    for i in range(25):
        if sorted(subset,key=lambda d:key(d['name'],d['size'],i+ps1names.index(d['name'])))==subset:
            phases.append(i)
    aliases=dict(slimeuv='slime_uvs',bubmat='bubmats',bubuv='bubuvs',trailuv='trail_texcoords',
                 blitmat='blit_mat',nblits='blit_mat_count')
    # One early initialized object consumes the last slot of the previous group.
    alts={n:[v] for n,v in aliases.items()}
    alt=solve(items,first=first+1,alternatives=alts)
    assert alt['status']=='alternative_names'
    ordered=['processing_chunk']+[n for n in CHUNKS if n!='processing_chunk']
    events=[dict(name=aliases.get(n,n),size=CHUNKS[n],align=1 if n=='unusedchunks' else 4,
                 kind='data' if n=='processing_chunk' else 'bss') for n in ordered]
    predicted=layout(events,first)
    save('variant.json',dict(events=events,first=first))
    assert {d['name']:d['offset'] for d in predicted['_BSS']}=={aliases.get(n,n):o for n,o in prior.items()}
    # Permute lines only in a scratch copy. Keep all diagnostic line numbers.
    line='static chunk *processing_chunk = 0;\n'
    variant=src.replace(line,'').replace('static chunk *chunks;',line+'static chunk *chunks;')
    for n,v in aliases.items():
        variant=re.sub(r'\b'+n+r'\b',v,variant)
    vm=cc(variant,[],r'main\chunks.c','variant.obj')
    (WORK/'variant.c').write_text(variant)
    (WORK/'main/chunks.c').write_bytes((ROOT/'candidates/palloc/chunks.c').read_bytes())
    vf,matched,skipped=sites(vm,places,img,inventory,relocs,bases)
    assert vm.segments[1].data==m.segments[1].data
    assert {n[1:]:o for n,i,o,_ in vm.publics if vm.segments[i].name=='_BSS'}=={aliases.get(n,n):o for n,o in prior.items()}
    assert len(vf)==len(fields) and all(f['agrees'] for f in vf)
    save('variant_fields.json',vf)
    save('chunks_solution.json',dict(oracle_offsets_rederived=observed,blituv_manual_sites=extra,ps1_names=ps1names,ps1_relative_phases=phases,
        fixed=fixed,sparse_counterexample=sparse,alternative=alt,scratch_variant=dict(first=first,events=events,aliases=aliases,
        raw_text_equal=True,checked=len(vf),bss_fields=sum(r['segment']=='_BSS' for r in vf),excluded=skipped)))


def main():
    img=pe.load('mdkd3d')
    relocs=img.reloc_sites()
    inventory={int(r['va'],16):r['size'] for r in json.loads((ROOT/'config/functions.json').read_text())['functions']}
    results={}
    refs={}
    for lane in ['palloc','pmem','pgif','psnd']:
        for f in sorted((ROOT/'candidates'/lane).glob('*.c')):
            stem=f.stem
            tu=lane+'/'+stem
            rel=Path('share' if lane=='pgif' or stem=='allocenm' else 'main')/f.name
            src=f.read_text()
            m=cc(f.read_bytes(),[],str(rel),lane+stem+'.obj')
            places=placements(lane,stem)
            bases=segment_bases(lane,rel)
            fields,matched,skipped=sites(m,places,img,inventory,relocs,bases)
            refs[tu]=fields
            first=phase(src.split('static chunk *chunks;')[0]) if stem=='chunks' else 0
            events=definitions(tu)+pool(tu,src,rel)
            if stem=='chunks':
                events.append(dict(name='tetrahedron',size=48,align=4,kind='const',local=True))
            model=layout(events,first)
            checks={}
            for seg,items in model.items():
                if seg=='_TEXT' and not items:
                    continue
                actual=next((s for s in m.segments[1:] if s.name==seg),None)
                size=actual.size if actual else 0
                expected=extent(items)
                if seg=='_TEXT':
                    size=min(o for n,i,o,_ in m.publics if i==1)
                if not size and not items:
                    continue
                assert size==expected,(tu,seg,size,expected)
                data=actual.data[:size]
                names={n[1:]:o for n,i,o,l in m.publics if m.segments[i].name==seg}
                for d in items:
                    if d['kind']=='string':
                        assert data[d['offset']:d['offset']+d['size']]==d['name'].encode()+b'\0',(tu,d)
                    elif d['kind']=='fp':
                        assert data[d['offset']:d['offset']+d['size']]==struct.pack('<d' if d['size']==8 else '<f',d['value']),(tu,d)
                    elif d['kind']!='fp' and not d.get('local'):
                        assert names[d['name']]==d['offset'],(tu,d)
                checks[seg]=dict(size=size,items=items)
                if seg!='_TEXT':
                    # Check all HIGHLOW targets in this proposed interval in placed
                    # extents, even when body or size differences prevent pairing.
                    hits=collections.defaultdict(list)
                    for va in places.values():
                        for site in range(va,va+inventory[va]):
                            if site in relocs:
                                off=img.u32_va(site)-bases[seg]
                                if 0<=off<size:
                                    hits[off].append(site)
                    checks[seg]['pe_sites_by_offset']=hits
                    if stem!='chunks' or seg!='_BSS':
                        inverse=[dict(name=d['name'],size=d['size'],align=d['align'],
                                      **({'offset':d['offset']} if d['offset'] in hits else {})) for d in items]
                        checks[seg]['inverse_witness']=solve(inverse,segment=seg).get('source')
                if seg!='_BSS':
                    resolved=bytearray(data)
                    for fix in m.fixups:
                        if m.segments[fix.seg].name!=seg or fix.off>=size:
                            continue
                        t=m.target_name(fix)
                        assert t=='seg:CONST' and fix.size()==4 and bases[seg]+fix.off in relocs
                        add=int.from_bytes(data[fix.off:fix.off+4],'little')+fix.disp
                        resolved[fix.off:fix.off+4]=(bases['CONST']+add).to_bytes(4,'little')
                    checks[seg]['bytes_equal']=resolved==img.read_va(bases[seg],size)
                    assert checks[seg]['bytes_equal'],(tu,seg)
            print(tu,len(fields),sum(not v['agrees'] for v in fields),len(matched),skipped,
                  [(s,c.get('bytes_equal')) for s,c in checks.items()])
            results[tu]=dict(source_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),bases=bases,
                segments=checks,functions=matched,excluded=skipped,fields=len(fields),
                disagreements=sum(not v['agrees'] for v in fields))
            if stem=='chunks':
                chunks(src,first,fields,img,inventory,relocs,bases,places,m)
    save('pilots.json',results)
    save('fields.json',refs)
    counters='largest totalBytes currentCount currentBytes maxBytes totalCount maxCount root'.split()
    split=[dict(name=n,size=4 if i<7 else 40,offset=i*4) for i,n in enumerate(counters)]
    assert all(d['offset'] in results['pmem/mem']['segments']['_BSS']['pe_sites_by_offset'] for d in split)
    assert solve(split)['status']=='incompatible_sizes_alignment_or_rank'
    save('mem_split.json',split)

if __name__=='__main__':
    main()

