"""Index all original PC references to named storage. Offsets in instructions and structures are hexadecimal."""
from globals_test import *
import capstone as cs
def main():
    u=bsearch.Unit(TU,path('ps',0),slots.PUB,VA)
    bases={1:'g_timing',4:'control',8:'camera',9:'damp_loc',31:'quit_game',32:'player'}
    sites={}
    with (HERE/'global_access.csv').open() as fp:
        for x in csv.DictReader(fp):
            n=int(x['id'])
            if n==33:continue # Includes the same sites as components 9..11.
            parent=bases[max(k for k in bases if k<=n)] if n<33 else x['expression']
            addr=int(x['pc_va'],16)
            base=u.names['_'+parent] if n<33 else addr
            for q in x['pc_fixup_offsets'].split():
                pc=int(q,16)
                assert pc not in sites
                sites[pc]=dict(id=n,expression=x['expression'],base=parent,base_va=f'{base:08x}',
                               member_offset=f'{addr-base:03x}',access_va=f'{u.goal[pc]:08x}')
    assert set(sites)=={o for o,t in u.goal.items() if t>=0x490000 and not 0x49758c<=t<0x497bc4}
    md=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_32)
    md.detail=True
    entries=[]
    for ins in md.disasm(u.img.read_va(VA,slots.SIZE),VA):
        off=ins.address-VA
        for pc in range(off,off+ins.size):
            if pc not in sites:continue
            if pc==off+ins.imm_offset:
                mode='address'
                width=ins.imm_size
                assert sites[pc]['expression']=='damp_loc.side'
            else:
                assert pc==off+ins.disp_offset
                op=next(o for o in ins.operands if o.type==cs.x86.X86_OP_MEM)
                assert op.mem.disp==u.goal[pc]
                # Capstone 5 reports x87 memory stores as reads.
                mode='write' if ins.mnemonic in ('fst','fstp','fistp') else {1:'read',2:'write',3:'read/write'}[op.access]
                width=op.size
            entries.append(dict(code_offset=f'{off:04x}',fixup_offset=f'{pc:04x}',**sites[pc],mode=mode,
                                width=width,instruction=ins.mnemonic+' '+ins.op_str))
    assert len(entries)==len(sites)==182
    print(len(entries),collections.Counter(x['mode'] for x in entries))
    dump(HERE/'global_sites.csv',entries)
if __name__=='__main__':main()
