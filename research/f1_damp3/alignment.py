"""Independent HIGHLOW check and header probe for the newly closed D39 interval."""
import collections
import local
local.route()
import cc,compare,object_data,pe,gate

# Cross-build starts from the next_damp_animpri row in research/data1/census.csv.
for name,base in [('mdkd3d',0x57ff70),('mdk3dfx',0x545390),('mdk95',0x54cb00)]:
    img=pe.load(name)
    refs=collections.defaultdict(list)
    for p,t in img.relocs():
        if t==3:
            refs[img.u32_va(p)].append(p)
    assert [len(refs[base+4*i]) for i in range(10)]==[39,6,41,8,8,43,9,3,3,6]
    first=min(v for v in refs if v>=base+40)
    ptr,=refs[first]
    print(name,'end %08x, keyboard %08x via %08x (%d uses), gap %d' %
          (base+40,first,ptr,len(refs[ptr]),first-base-40))
    assert first==(base+40+15)&~15 and len(refs[ptr])==40

def layout(m):
    return [(s.name,s.size,object_data.OMF_ALIGNMENT[s.align]) for s in m.segments if s and s.size]
for header in ['', '#include "win_types.h"', '#include <windows.h>',
               '#include <windows.h>\n#define DIRECTINPUT_VERSION 0x0300\n#include <dinput.h>']:
    f=local.LANE/'keyprobe.c'
    obj=f.with_suffix('.obj')
    f.write_text(header+'\n#include "keys.h"\nKeyState keyboard_state;\nKeyState *key_bits = &keyboard_state;\n')
    rc,log=cc.compile_one(f,obj,extra_include=['C:/tools/dx5sdk/INCLUDE'])
    print(header or 'control',layout(compare.object_module(obj)) if not rc else log[:400])
tu='src/share/winkeys.c'
a,b=[gate.compile_checked(p,tu,'base')[0] for p in (gate.tu_path(tu),local.ROOT/'candidates/f1_damp3/companion/winkeys.c')]
print('full unit',layout(a),layout(b))
def contents(m):
    return ([(s.name,bytes(s.data)) for s in m.segments if s],m.publics,
            [(u.seg,u.off,m.target_name(u),u.disp,u.self_rel,u.loc) for u in m.fixups])
assert contents(a)==contents(b)
assert layout(a)[-1]==('_BSS',32,4) and layout(b)[-1]==('_BSS',32,16)

