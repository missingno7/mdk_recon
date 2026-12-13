"""Static cross-check of Ghidra sites and the indirect scheduling callback."""
from pathlib import Path
import hashlib
import json
import capstone
import pefile

here = Path(__file__).parent
binary = Path('build/wt1/WCCD386.DLL')
assert hashlib.sha256(binary.read_bytes()).hexdigest() == json.loads((here/'tiny.json').read_text())['meta']['dll']
image = pefile.PE(str(binary)).get_memory_mapped_image()
md = capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
groups = {'driver': [0x55629,0x5562e,0x7f8e4,0x7f914,0x7f919,0x7f8c3],
          'schedule': [0x7f5b8,0x7f66d,0x7f710],
          'savings': [0x68994,0x68ec5,0x52808,0x5288b,0x70d60,0x70d6e,0x70d73],
          'allocation': [0x70868,0x70915,0x7095a,0x70973,0x70a42,0x70320,0x7076c,0x5276c],
          'scratch': [0x7df6c,0x7dfd0,0x7dfdc,0x7dfe8,0x7e076,0x7e07b],
          'symbols': [0x18580,0x183e8,0x9930]}
sites = {}
for group, addresses in groups.items():
    sites[group] = {}
    for address in addresses:
        op = next(md.disasm(image[address:address+16],address,count=1))
        sites[group][hex(address)] = dict(instruction=(op.mnemonic+' '+op.op_str).strip(),encoding=op.bytes.hex())
(here/'rvas.json').write_text(json.dumps(sites,indent=2)+'\n')
