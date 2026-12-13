"""Print selected compiler routines from the pinned DLL and record inputs for local reproduction."""
from experiment import *
import pefile, capstone
dll=base/'binnt/wccd386.dll'
pe=pefile.PE(str(dll))
baseva=pe.OPTIONAL_HEADER.ImageBase
assert baseva==0x69400000
data=pe.get_memory_mapped_image()
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
windows=[
 (0x46cb0,0x46dcf,'construct'),(0x46dd0,0x46e12,'initial line'),
 (0x45adc,0x45af9,'allocate'),(0x5f0e0,0x5f132,'sizes'),
 (0x5efdc,0x5f073,'split'),(0x46eb9,0x46f6a,'grow'),(0x500e0,0x500f5,'copy'),
 (0x73491,0x734a3,'write'),(0x764d1,0x7650c,'select'),
 (0x65efa,0x65f2d,'CPU 5'),(0x678e8,0x6790a,'alignment to mask'),
 (0x6793c,0x6795b,'enqueue'),(0x63484,0x63498,'fill count')]
for lo,hi,k in windows:
 print(k)
 for i in md.disasm(data[lo:hi],lo):
  print('%05x  %-7s %s'%(i.address,i.mnemonic,i.op_str))
  if k=='construct':assert '+ 0xb8]' not in i.op_str
files={str(x):sha(x.read_bytes()) for x in [exe,dll,vm/'tr_alcmd.c',archive/'tiny80.c']}
info=dict(profile=prof,sha256=files,base=hex(baseva),rvas={k:[hex(lo),hex(hi)] for lo,hi,k in windows})
(lane/'compiler.json').write_text(json.dumps(info,indent=2)+'\n')
