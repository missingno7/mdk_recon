"""Read-only oracle checks for the proposed identities and the rejected controls."""
from pathlib import Path
import json,sys,struct,collections
sys.path.insert(0,'tools')
import pe,capstone,symbols
img=pe.load()
sites=collections.defaultdict(list)
for s in sorted(img.reloc_sites()):sites[img.u32_va(s)].append(s)
cat=symbols.load()
for n,r in cat.items():
    if r['status']!='hypothesis':continue
    a=int(r['va'],16)
    assert r['witness']['site'] in sites[a]
    print(n,hex(a),*[hex(s) for s in sites[a]])
d=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
for start,end in [(0x401cc6,0x401d09),(0x41b625,0x41b668),(0x413a4f,0x413a75),
                  (0x472cac,0x472cca),(0x472e64,0x472e7e),(0x4123f3,0x412415)]:
    for ins in d.disasm(img.read_va(start,end-start),start):
        print('%08x'%ins.address,ins.mnemonic,ins.op_str)
for a in range(0x581e94,0x581e98):
    print(hex(a),'HIGHLOW targets',len(sites[a]),'literal count in code',img.section_bytes(img.sections[0].name).count(struct.pack('<I',a)))
for name,start,fmt in [('level_order',0x490030,'8i'),('haze_blend',0x490d1c,'24B'),
                       ('fall_intro_view',0x490d34,'3f'),('fall_world_up',0x490d40,'3f'),
                       ('mortar_frames',0x491e4c,'15i')]:
    raw=img.read_va(start,struct.calcsize('<'+fmt))
    print(name,hex(start),struct.unpack('<'+fmt,raw))
    for other in ('mdk95','mdk3dfx'):
        o=pe.load(other)
        section=o.section('DGROUP')
        blob=o.section_bytes(section.name)
        if blob.count(raw)==1:
            print(other,hex(o.image_base+section.rva+blob.index(raw)))
for other,base in [('mdkd3d',0x4d3a38),('mdk95',0x4a1e30),('mdk3dfx',0x4c4e88)]:
    o=pe.load(other)
    addrs=collections.Counter(o.u32_va(p) for p in o.reloc_sites())
    print(other,'x87',hex(base),addrs[base],hex(base+4),addrs[base+4])
