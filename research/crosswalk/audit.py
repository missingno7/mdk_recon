"""Independent output constraints, controls and reproducible summary."""
from publish import *
import struct
def review():
    img=pe.load('mdkd3d')
    for file in ('config/functions.json','research/ps1/functions.json','research/ps1/globals.json','research/ps1/types.json','research/ps1/lines.json','extracted/ps1/MAIN.SYM'):
        print(file,hashlib.sha256(Path(file).read_bytes()).hexdigest())
    fac=lambda k:read('crosswalk/'+k)
    names=fac('names');data=fac('globals');turows=fac('tu_order')
    assert len(set(r['pc_va'] for r in names+data))==len(names)+len(data)
    assert len(set(r['c_name'] for r in names+data))==len(names)+len(data)
    sig=J(X/'ps1_signatures.json')
    for r in names:
        a=r['pc_va']; i=sig[a]['ps1_index']
        assert C[a]['kind']=='function' and C[a]['end']==r['pc_extent_end'] and m[i]==a
        assert F[i]['name']==r['ps1_name_mangled'] and r['c_name']==B(i)
        assert r['evidence'] and (len(adj(i))>=2 or i in win or i in strong or i in extra_sig)
        assert A[i]['jr_ra']=='True'
    for r in data:
        assert '00490000'<=r['pc_va']<'0059b000'
        assert any(g['name']==r['c_name'] and hex8(g['address'])==r['ps1_sym_va'] for g in G)
    db=J(X/'symbols_proposed.json')
    assert db['oracle']=='mdkd3d'
    proposed=db['symbols']
    assert len(proposed)==len({r['va'] for r in proposed.values()})
    assert all(r['status']=='proposed' and r['evidence'] for r in proposed.values())
    for table,kind in [(names,'func'),(data,'data')]:
        assert {r['pc_va'] for r in table if r['confidence']=='high'}=={r['va'] for r in proposed.values() if r['kind']==kind}
        print(kind,len(table),c.Counter(r['confidence']for r in table))
    for group in {t['pc_tu_path'] for t in turows if t['pc_tu_path']}:
        addrs=[t['pc_va']for t in turows if t['pc_tu_path']==group]
        assert addrs==sorted(set(addrs))
    for r in fac('graph'):
        assert r['pc_sites'] and r['ps1_sites']
        if r['kind'].startswith('direct'):
            for v in r['pc_sites'].split():
                a=int(v,16); ins=next(cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_32).disasm_lite(img.read_va(a,8),a))
                assert ins[2] in ('call','jmp') and int(ins[3],16)==int(r['pc_target'],16)
    for r in fac('field_sites'):
        assert r['pc_va']<=r['pc_site']<C[r['pc_va']]['code_end']
    tt=J(X/'structs.json')
    for t in tt:
        assert len(t['pc_observed_offsets'])==len({r['name']for r in t['pc_observed_offsets']})
        for r in t['pc_observed_offsets']:
            if t['pc_size']:assert 0<=r['pc_offset']<t['pc_size']
    print('structs',len(tt),'fields',c.Counter(r['basis'] for t in tt for r in t['pc_observed_offsets']))
    print('functions by TU',c.Counter(x['pc_tu_path']for x in names))
    print('literal paths with names',sum(r['pc_va'] in direct for r in names),'stem hypotheses',sum(bool(r['stem_hypothesis']) for r in turows))
    print('extent sums',sum(C[r['pc_va']]['size'] for r in names),sum(f['size'] for f in C.values()if f['kind']=='function'))
    print('PS target sites',sum(int(r['target_sites'])>0 for r in A),'PS starts with strings',sum(bool(f['strings']) for f in S))
    print('PS frame search')
    d=Path('extracted/ps1/SCPS_100.52').read_bytes()
    for r in A:
        if r['frame_ok']=='False':
            a=int(r['disc'],16)-0x8000f800
            alloc=next((v for v in range(0,128,4) if struct.unpack_from('<I',d,a+v)[0]>>16==0x27bd),None)
            print(r['name'],alloc, -struct.unpack_from('<h',d,a+alloc)[0],F[int(r['index'])]['frame_size'])
    print('probes',[(key,sum(r[key]=='True' for r in A),sum(bool(r[key]) for r in A))for key in ('jr_ra','frame_ok','saves_ok')])
    print('exceptions included',[(i,B(i)) for i in m if 'False' in A[i].values()])
    print('score controls')
    ps,pc=spectra(m)
    for lo,hi in [(0x800b7b00,0x800ba600),(0x800bc8dc,0x800e5900)]:
        starts={g['address']for g in G if lo<=g['address']<hi}
        print(hex(lo),len(starts),sorted([(sum(hex8(v+s) in ps for v in starts),s) for s in range(-256,257,4)],reverse=True)[:5])
    # Negative control. Rotate the actual placements by one in reviewed queue order.
    addrs=list(m.values())
    print('rotated control',len(edges(dict(zip(m,addrs[1:]+addrs[:1])))))
    linked={i:adj(i) for i in m}
    anchors=strong|set(extra_sig)|{112,114,134,266,281,290,291,420}
    for drop in m:
        reached=anchors-{drop}
        while True:
            expanded=reached|{j for i in reached for j in linked[i] if j!=drop}
            if expanded==reached:break
            reached=expanded
        assert not set(m)-reached-{drop}-set(win)
    print('anchor connectivity check OK')
    labels=J(Path('config/symbols.json'))['symbols'] if Path('config/symbols.json').exists() else {}
    overlap=[dict(pc_va=r['pc_va'],kind=q['kind'],working_label=k,working_status=q['status'],candidate=r['c_name'],confidence=r['confidence'])
             for r in names+data for k,q in labels.items() if q['va']==r['pc_va']]
    if overlap:rows('label_overlap.csv',overlap)
    print('working label overlaps',c.Counter(r['kind']for r in overlap),'identical keys',len(labels.keys()&proposed.keys()))
    print('same stem possible lines')
    events=J(PS/'lines.json')
    probes=[]
    for i,a in m.items():
        if not lines[a] or not tu(i):continue
        f=F[i]
        ops=[(h,j) for h,k in S[i]['calls'] for j in [660,661,663,656] if A[j]['disc']==k]
        for h,j in ops:
            v=int(h,16)-int(A[i]['start_shift'])
            ev=[t for t in events if t['file']==f['source_file'] and t['overlay']==f['overlay'] and f['address']<=t['address']<=v]
            if not ev:continue
            probes.append(dict(pc_va=a,name=B(i),pc_lines=' '.join(map(str,sorted(lines[a]))),ps1_call_disc=h,ps1_call_sym=hex8(v),
                               ps1_callee=B(j),ps1_preceding_line=ev[-1]['line'],ps1_event_sym=hex8(ev[-1]['address'])))
    rows('line_probes.csv',probes)
    print('line probes',len(probes),'proposals',len(proposed))
    # Every numeric read here comes from the respective image.
    assert struct.unpack('<dd',img.read_va(0x497158,16))==(.05,-.05)
    assert img.read_va(0x491e14,20)==struct.pack('<fiiff',1,1,4,1,1/30)
    assert (0x4f7e0//814,0x2a80//136,0x2f4//252,0x900//72,0x18d00//1588,0x9fc0//426)==(400,80,3,32,64,96)
    assert struct.unpack('<d',img.read_va(0x49486c,8))[0]==struct.unpack('<d',bytes.fromhex('112d4454fb211941'))[0]/65536
    for v in range(-1349,-1028,64):
        v&=0xffffffff
        assert v in S[971]['constants'] and v in P[m[971]]['constants']
        if v!=0xfffffbfb:
            assert sum(v in f['constants'] for f in S)==sum(v in f['constants'] for f in P.values())==1
    print('queue',len(M),'eligible',sum(C[a]['eligible']for a in m.values()),'mapped PS files',len(set(U(i)for i in m)))
    print('high static',sum('::' in k for k in proposed))
    print('OK')
if __name__=='__main__':review()
