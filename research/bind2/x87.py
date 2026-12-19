from pools import dest,gate,cc
from pathlib import Path
import object_data
for order in (['inasm.h','inasm_pc.h'],['inasm_pc.h','inasm.h']):
    path=Path('build/bind2/x87.c')
    path.write_text(''.join('#include "'+h+'"\n' for h in order)+'float inasm_fistp_temp;\nunsigned fp_control;\n')
    m=gate.compile_checked(path,'src/main/x87.c',None)[0]
    print(order,[(s.size,object_data.OMF_ALIGNMENT[s.align]) for s in m.segments if s and s.name=='_BSS'],[(n,x) for n,i,x,l in m.publics if m.segments[i].name=='_BSS'])
