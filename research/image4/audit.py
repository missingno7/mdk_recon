from build import *
from image import *
import dx3sdk,runtime
w=lane/load_json(lane/'paths.json')['image']
work=lane/'p'
image.OUT=ROOT/'research/image4'
state=load_json(w/'recovery.json')
fs={int(f['va'],16):f for f in load_json(w/'config/functions.json')['functions']}
o=pe.load('mdkd3d')
db=symbols.bindings(o,fs,state,catalog=load_json(w/'config/symbols.json')['symbols'])
frozen=load_json(idata.RESEARCH/'inputs.json')['sources']
order=p.sources(ROOT,frozen)[:-1]
src=[t for t in order if t.startswith('src/')]
report=(work/'MDKD3D.MAP').read_text(encoding='latin1')
l=pe.PE((work/'MDKD3D.EXE').read_bytes())
undef=set(undefined((w/'image.log').read_text(encoding='latin1')))
# image.parse_map adapted for DX3 .rdata, overlay PUBDEFs and multiply defined names.
def parse_map(work, report, sources):
    """Join both MAP tables. Reconcile nonempty contributions and every PUBLIC."""
    import runtime
    _, archive, _ = runtime.extract()
    objects = {}
    for i, tu in enumerate(sources):
        p = work / f"u{i}.obj"
        if p.with_suffix(".views.obj").exists(): p=p.with_suffix(".views.obj")
        objects[tu] = coff.parse(p.read_bytes()) if "/movie/" in tu else omf.load(p)[0]
    modules, public = [], {}
    for line in report.split("Module          Segment")[0].splitlines():
        if match := re.fullmatch(r"Module: (.+?)\((.+)\)", line):
            lib, member = match.groups()
            if lib.endswith(".obj"):
                key = sources[int(lib.split(".")[0][1:])]
            elif lib == "movie.lib":
                key, = [k for k,m in objects.items() if m.name == member]
            else:
                key = Path(lib).stem+"/"+member
                if key in archive:
                    objects[key] = archive[key]
            modules.append((key,member))
        elif match := re.fullmatch(r"([0-9a-f]{8})[+* ] +(.+)", line):
            va, name = match.groups()
            require((key,name) not in public, "duplicate MAP symbol "+name)
            public[key,name] = int(va,16)
    require(set(objects) <= {k for k,n in modules}, "unselected object")
    require(len(set(modules)) == len(modules), "duplicate module")
    lines = report.split("Module          Segment")[1].splitlines()[3:]
    owner, bases, pieces = None, {}, []
    it = iter(modules)
    for line in lines:
        if not line:
            break
        fields = line.split()
        seg, cls, a, flags, n = fields[-5:]
        if not line[0].isspace():
            if line.startswith("LINKER MODULE"):
                owner = "linker"
                continue
            owner, member = next(it)
            require(fields[0] == member, f"misaligned MAP {owner} {line}")
            used = set()
        if owner == "linker":
            continue
        a, n = int(a,16), int(n,16)
        require(flags in ("!", "c!"), "MAP flags")
        if owner in objects:
            m = objects[owner]
            require(not m.unsupported and member == m.name, "unsupported "+owner)
            options = [i for i,s in enumerate(m.segments) if s and s.name.split("#")[0]==seg
                       and s.size==n and i not in used]
            require(options, f"{owner} {line}")
            i = options[0]
            used.add(i)
            seg = m.segments[i].name
        else:
            require((owner.startswith("dinput/") and seg == ".text") or (owner.startswith("dxguid/") and seg == ".rdata"), owner)
            i = 1
        bases[owner,i] = a
        if n and cls != "STACK":
            pieces.append((owner,i,seg,a,n))
    require(next(it,None) is None, "lost module")
    fixes = {}
    for t,m in objects.items():
        for i,s in enumerate(m.segments):
            if s and s.size and s.cls != "DWARF":
                require((t,i) in bases, f"missing {t} {i}")
        for name,i,off,local in m.publics:
            loc = (bases[t,i] if i else 0)+off
            if not local and (t,name) not in public and "redefinition of "+name+" ignored" in report: continue
            if not local or (t,name) in public:
                require(public.get((t,name))==loc, f"PUBLIC {t} {name} {hx(loc)}")
        for f in m.fixups:
            if m.segments[f.seg].cls == "DWARF":
                continue
            b = bases[t,f.seg] + f.off
            require(f.size()==4 and b not in fixes, f"fixup {b:x}")
            name = m.externs[f.target[1]] if f.target[0]&3==2 else ""
            fixes[b] = (name, f.self_rel, runtime.addend(m,f))
    return objects,public,bases,pieces,fixes,modules
objects,pub,bases,pieces,fx,modules=parse_map(work,report,order)
views=p.field_views(work/'u126.obj')
dups=re.findall(r'redefinition of (\S+) ignored',report)
for t,i,s,b,m in pieces:
    if t in src and s=='_BSS':
        d=state['tus'][t]['data']
        if s not in d:
            name,=[k for k,j,off,_ in objects[t].publics if i==j and off==0]
            d[s]=dict(size=m,va=hx(db[name]))
        if t=='src/main/mem.c': d[s]['size']=m
transfer=idata.transfer(report)
pairs=pair(w,state,fs,objects,[r for r in pieces if not r[0].startswith(('play/','dxguid'))],transfer)
for t,i,s,b,m in pieces:
    if t.startswith('dxguid'):
        name,=[k for z,k in pub if z==t]
        a=db.get(name) or dx3sdk.GUIDS[name][1]
        pairs.append((a,b,m,m,t,name,'GUID'))
    if t.startswith('dinput'):
        name,=[k for z,k in pub if z==t]
        sdk=dx3sdk.build(name)
        assert sdk.payload==view(o,sdk.base,m)
        for v in sdk.sites:
            g=next((k for k,(a,raw) in sdk.guids.items() if a==o.u32_va(v)),'')
            fx[b+v-sdk.base]=(g,False,0)
aliases={alias:(owner,d) for owner,fields in views.items() for alias,d in fields}
lookup=intervals(pairs,0)
# Pair each distinct overlay storage object with the address proposed by the catalog.
# PE has no lengths for those symbols. Use PUBLIC windows less known compiler padding.
extra=[]
overlay=[]
for t,i,s,b,m in pieces:
    if not t.startswith('play/'): continue
    if s=='CONST':
        extra.append((b,5,t,'DROP','repeat'))
        pairs.extend([(0x4994bc,b+8,12,12,t,'date text','literal'),(0x4994c8,b+20,9,9,t,'time text','literal')])
        continue
    if s=='_TEXT':
        extra.append((b,m,t,'play_disc_present_','nocd'))
        continue
    starts=sorted((off,k) for k,j,off,_ in objects[t].publics if i==j and k not in aliases)
    for (off,k),(end,_) in zip(starts,starts[1:]+[(m,'')]):
        a=db.get(k,{'_board_airtime':0x4920d4,'_build_date':0x4923e4,'_build_time':0x4923e8}.get(k))
        n={'_save_name':9,'_null_uv':8}.get(k,end-off)
        known=lookup(a)
        if known:
            extra.append((b+off,n,t,k,'repeat'))
        else:
            pairs.append((a,b+off,n,n,t,k,'overlay'))
        overlay.append((t,k,a,b+off,n,known))
pairs.sort()
for idx in (0,1):
    rr=sorted(pairs,key=lambda r:r[idx])
    for q,r in zip(rr,rr[1:]):
        assert q[idx]+q[idx+2]<=r[idx],(q,r)
orig,linked=intervals(pairs,0),intervals(pairs,1)
oslots,osites=rel_entries(o)
lslots,lsites=rel_entries(l)
assert o.imports()==l.imports()
slots={a for _,_,a in o.imports()}
refs=[]
from collections import defaultdict
tally=Counter()
bound={name:b for (t,name),b in pub.items()}
def resolve(target,got,name,add):
    if target in slots and got==target:return 'IAT','import'
    if name=='__End_YI' and target==0x499c36 and got==bound[name]:return 'boundary','YI'
    if target==0x48e13c and name=='_set_file_pointer_thunk' and got==bound[name]:return 'end label','play/decoder_end.asm'
    if name=='play_disc_present_' and target==0x479160 and got==bound[name]:return 'redirect','play/nocd.c'
    for off in (add,0):
        base=(target-off)&0xffffffff
        dest=orig(base)
        if dest and (dest[1]+base-dest[0]+off)&0xffffffff==got:return 'mapped',dest[4]
    for t,k,a,b,n,known in overlay:
        if known and a==(target-add)&0xffffffff and b==(got-add)&0xffffffff:return 'shadow',t
    return 'unresolved',''
for a,b,n,m,t,key,kind in pairs:
    assert n==m
    if a>=0x49c000:continue
    for j in range(n):
        v,y=a+j,b+j
        if kind=='thunk' and v in osites:fx[y]=('',False,0)
        if y not in fx:
            assert v not in osites and y not in lsites,(hx(v),hx(y))
            continue
        name,rel,add=fx[y]
        assert (v in osites)==(y in lsites)==(not rel)
        target=(o.u32_va(v)+(v+4 if rel else 0))%2**32
        got=(l.u32_va(y)+(y+4 if rel else 0))%2**32
        status,dest=resolve(target,got,name,add)
        changed=count(view(o,v,4),view(l,y,4))
        refs.append(dict(site=hx(v),linked=hx(y),unit=t,symbol=key,mode='rel32' if rel else 'HIGHLOW',
                         external=name,addend=add,target=hx(target),actual=hx(got),destination=dest,
                         binding=status,changed=changed))
        tally[status]+=1
        if status=='unresolved':print('bad',refs[-1])
print(tally)
print('extra sites',[(hx(z),fx.get(z)) for z in lsites if not linked(z)])
print('missing sites',[hx(z) for z in osites if not orig(z)])
print('unpaired fixups',[hx(y) for y in fx if not linked(y)])
fields={int(r['site'],16)+j:r for r in refs for j in range(4)}
for a,b,n,m,t,key,kind in pairs:
    if a>=0x49c000:continue
    x,y=view(o,a,n),view(l,b,m)
    dif=[(hx(a+j),x[j],y[j]) for j in range(n) if x[j]!=y[j] and a+j not in fields]
    if dif:print('outside',t,key,len(dif),dif[:8])
