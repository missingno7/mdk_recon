from controls import *
from collections import Counter
import capstone
members=[json.loads(l) for l in (out/'members.jsonl').read_text().splitlines()]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def guids(pe,refs):
    found={}
    for header in ['d3d','ddraw','dinput','dsound']:
        source=(tools/'dx5sdk/include'/(header+'.h')).read_text('latin1')
        for k,t in re.findall(r'DEFINE_GUID\s*\(\s*(\w+)\s*,([^)]*)\)',source):
            nums=re.findall(r'0x[0-9A-Fa-f]+|\b\d+\b',t)
            if len(nums)!=11:continue
            val=struct.pack('<IHH8B',*(int(x,0) for x in nums))
            for s in pe.sections[:3]:
                j=s.get_data().find(val)
                if j>=0:
                    va=pe.OPTIONAL_HEADER.ImageBase+s.VirtualAddress+j
                    found[k]=dict(va=hex(va),refs=refs.get(va,[]))
    return found
def survey(n,p,c,b,sites):
    base=p.OPTIONAL_HEADER.ImageBase
    ep=base+p.OPTIONAL_HEADER.AddressOfEntryPoint
    def u(x):return struct.unpack('<I',p.get_data(x-base,4))[0]
    def rel(x):return (x+5+u(x+1))&0xffffffff
    end={'MDKD3D':0x4793c0,'MDK95':0x47d1a0,'MDK3DFX':0x474760}[n]
    refs={}
    for x in sites:refs.setdefault(u(x),[]).append(hex(x))
    frames=[b+m.start() for m in re.finditer(b'\x55\x89\xe5',c[:end-b])]
    calls={}
    for i,x in enumerate(c[:-4]):
        if x==232:calls.setdefault(rel(b+i),[]).append(b+i)
    def gamecalls(x):return [a for a in calls.get(x,[]) if a<end]
    def trace(x,length):return ['%x %s %s'%(a,m,o) for a,_,m,o in md.disasm_lite(c[x-b:x-b+length],x)]
    pubs={k:int(a,16) for r in members if r['version']=='11.0' and r['image']==n and r['lib'] in ('clib3r.lib','math387r.lib') for k,a in r['publics'].items()}
    assert rel(ep)==pubs['__WinMain'] and c[ep-b]==233
    crt=rel(ep)
    game=rel(crt+0x99)
    assert c[crt+0x99-b]==232 and game in frames
    startup=dict(entry=hex(ep),crt=hex(crt),WinMain=hex(game),entry_word=hex(u(ep+5)),crt_tail=trace(crt+0x84,0x26),calls=[])
    mod=next(m for m in omf.load(roots['11.0']/'lib386/nt/clib3r.lib') if m.name=='wmainwnt')
    for f in mod.fixups:
        if f.self_rel:
            dest=rel(crt+f.off-1); sym=mod.target_name(f)
            startup['calls'].append([sym,hex(dest),dest==pubs[sym] if sym in pubs else None])
    imps=[]
    for e in p.DIRECTORY_ENTRY_IMPORT:
        rows=[]
        for i in e.imports:
            x=i.address
            loc=[int(a,16) for a in refs.get(x,[])]
            thunks=[a-2 for a in loc if c[a-b-2:a-b]==b'\xff\x25']
            cs_calls=[a-3 for a in loc if c[a-b-3:a-b]==b'\x2e\xff\x15']
            r=dict(name=i.name.decode() if i.name else i.ordinal,hint=i.hint,iat=hex(x),thunk=list(map(hex,thunks)),cs_calls=list(map(hex,cs_calls)),ref_count=len(loc))
            if i.name==b'DirectInputCreateA':
                x,=thunks
                a,=gamecalls(x)
                assert c[a-b-12:a-b-7]==bytes.fromhex('6800030000')
                r.update(call=hex(a),context=trace(a-19,24))
            rows.append(r)
        imps.append(dict(dll=e.dll.decode(),ilt=hex(base+e.struct.OriginalFirstThunk),iat=hex(base+e.struct.FirstThunk),imports=rows))
    data=p.sections[2].get_data()
    exe=Path('assets/gog')/(n+'.EXE')
    report=dict(sha256=sha(exe),startup=startup,headers=info(p),imports=imps,guids=guids(p,refs),
        symbols=p.FILE_HEADER.NumberOfSymbols,directories={e.name:[hex(e.VirtualAddress),e.Size] for e in p.OPTIONAL_HEADER.DATA_DIRECTORY if e.Size},
        overlay=p.get_overlay_data_start_offset(),paths=sorted(set(x.decode() for x in re.findall(rb'\.\.\\mdksrc\\[\w\\]+\.c',data,re.I))),
        mangled_like=[x.decode() for x in re.findall(rb'W\?[\w]+[$][!-~]+',c+data)],
        other_strings=[x.decode() for x in re.findall(rb'[ -~]{4,}',data) if re.search(rb'miles|hmi|smack|bink|RAD |\.asm|\.cpp|SOUND|\.dll|glide',x,re.I)],
        game_scan_end=hex(end),frame_patterns=len(frames),frame_mod16=Counter(a%16 for a in frames),
        called_frames=len(set(frames)&calls.keys()),frame_gaps=sorted(((y-x,hex(x),hex(y)) for x,y in zip(frames,frames[1:])),reverse=True)[:5],
        helper_calls={k:[hex(pubs[k]),len(gamecalls(pubs[k]))] for k in ('__CHK','__STK','__GRO','__CHP','__FDA','__FDM','__FDD','__FDS','sqrt_','memset_')},
        literal_probe_occurrences={k:[hex(b+m.start()) for m in re.finditer(re.escape(primary[a-pb:z-pb]),c)] for k,(a,z) in ranges.items() if k in ('relativeOffset','absoluteOffset','sameString','distanceSquared')})
    marker=bytes.fromhex('56575583ec50')
    assert c.count(marker)==1
    raster=b+c.index(marker)
    delta=[j for j,(x,y) in enumerate(zip(primary[16:788],c[raster-b:raster-b+772])) if x!=y]
    assert [x-raster for x in sites if raster<=x<raster+772]==[12,131]
    assert all(12<=j<16 or 131<=j<135 for j in delta)
    report['frameless_raster']=dict(va=hex(raster),size=772,relocations=[12,131],different_from_d3d=delta,
                                   callers=list(map(hex,gamecalls(raster))),first=trace(raster,40))
    assert all(i['hint']==j and len(i['thunk'])==1 for e in imps for j,i in enumerate(e['imports'],1))
    all_thunks=sorted(int(i['thunk'][0],16) for e in imps for i in e['imports'])
    assert all_thunks==list(range(all_thunks[0],all_thunks[-1]+6,6))
    report['import_summary']=dict(start=hex(all_thunks[0]),end=hex(all_thunks[-1]+6),count=len(all_thunks),
                                  cs_calls=sum(len(i['cs_calls']) for e in imps for i in e['imports']))
    if n=='MDK95':
        entries=sorted(a for a,loc in refs.items() if 0x46edc0<=a<0x47a764 and any(not 0x46edc0<=int(x,16)<0x47a764 for x in loc))
        report['span_entries']=[dict(va=hex(x),pointer_sites=refs[x],first=trace(x,32)) for x in entries]
        report['span_end']=hex(0x47a764)
        assert len(entries)==24 and c[0x47a763-b:0x47a770-b]==b'\xc3'+bytes(12)
    return report
if __name__=='__main__':
    targets=list(images())
    _,_,primary,pb,_=targets[0]
    results={n:survey(n,*args) for n,*args in targets}
    save('images.json',results)
    for n,r in results.items():
        imp=[i for e in r['imports'] for i in e['imports']]
        print(n,r['frame_mod16'],r['called_frames'],len(imp),sum(len(i['thunk']) for i in imp),sum(len(i['cs_calls']) for i in imp))
        print(r['literal_probe_occurrences'],r['startup'])
        print({k:len(v['refs']) for k,v in r['guids'].items()})
        print([(i['name'],i['context']) for i in imp if 'context' in i])
