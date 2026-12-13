"""Static dispatch checks. All addresses are local to the specified image."""
import hashlib, json, struct, sys
from pathlib import Path
import capstone as cs
sys.path[:0]=["tools","research/mac","research/demo"]
import funcmap, pe, images, pef
out=Path('research/deadtests')
def read(name): return json.loads(Path('research',name).read_text())
def check(path,expected):
    b=path.read_bytes()
    assert hashlib.sha256(b).hexdigest()==expected
    return b
def listing(code,base,start,end,arch=cs.CS_ARCH_X86,mode=cs.CS_MODE_32):
    md=cs.Cs(arch,mode)
    rows=list(md.disasm_lite(code[start-base:end-base],start))
    assert sum(x[1] for x in rows)==end-start
    return {f'{a:08x}':(m+' '+v).strip() for a,l,m,v in rows}
ops=(56,186)
results={}
img=pe.load()
table=funcmap.inventory(img)[0x440bc8]["switch_ranges"][0][0]
pc=results['mdkd3d']={"table":hex(table),"dispatch":listing(img.read_va(0x441140,48),0x441140,0x441140,0x44116c)}
for op,end in zip(ops,[0x44230f,0x44328f]):
    site=table+(op-1)*4
    a=img.u32_va(site)
    assert site in img.reloc_sites()
    pc[op]=listing(img.read_va(a,end-a),a,a,end)

d=read('demo/executables.json')[images.demo.as_posix()]
check(images.demo,d['sha256'])
lo,code,base,data,fix=images.load(images.demo)
def one(a):
    x=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_32)
    return next(x.disasm_lite(code[a-lo:a-lo+15],a))
def trace(op):
    a=0x48000
    path={}
    while a!=0x4ded1:
        assert len(path)<80 and f'{a:08x}' not in path
        _,n,m,v=one(a)
        path[f'{a:08x}']=m+' '+v
        if m=='cmp':
            assert v.startswith("dword ptr [ebp - 0xb0], ")
            cmp=int(v.split(', ')[1],0)
            a+=n
        else:
            take={'je':op==cmp,'jb':op<cmp,'jbe':op<=cmp,'jmp':True}[m]
            a=int(v,0) if take else a+n
    return path
ptr=fix[0x4dee6]-base
msg=data[ptr:data.index(0,ptr)].decode()
assert 'Unknown command opcode' in msg
results['demo']=dict(sha256=d['sha256'],fetch=listing(code,lo,0x47fea,0x48000),
    paths={op:trace(op) for op in ops},default=listing(code,lo,0x4ded1,0x4def7),message=msg)

for kind,path,shift in [('update',pef.UPDATE,0),('cd',pef.OEM,-4)]:
    info,_,fix,code,data=pef.read_pef(path)
    assert info['sha256']==read('mac/pef.json')[kind]['sha256']
    def ppc(a,b):
        return listing(code,0,a+shift,b+shift,cs.CS_ARCH_PPC,cs.CS_MODE_BIG_ENDIAN|cs.CS_MODE_32)
    toc=info['toc']
    hit=results['mac_'+kind]=dict(sha256=info['sha256'],dispatch=ppc(0x1a800,0x1a820),
        loop=ppc(0x1a754,0x1a778),multiplier=struct.unpack_from('>d',data,toc-0x6668)[0])
    for op,start,end in [(56,0x1b548,0x1b594),(186,0x1bfa4,0x1bfe0)]:
        slot=toc-0x36ac+4*op
        assert fix[slot][:2]==('code',start+shift)
        hit[op]=dict(slot=hex(slot),target=hex(start+shift),code=ppc(start,end))
    assert hit[186]['code'][f'{0x1bfbc+shift:08x}']=='cmpwi r24, 0'

file=next(x for x in read('ps1/files.json') if x['path']=='SCPS_100.52')
exe=check(Path('extracted/ps1')/file['path'],file['sha256'])
base=file['exe']['base']-2048
def mips(a,b): return listing(exe,base,a,b,cs.CS_ARCH_MIPS,cs.CS_MODE_MIPS32)
f=next(x for x in read('ps1/functions.json') if x['name']=='tcmd_alien__FP10alien_data')
shift=180 # test the local return-shift run in research/ps1/REPORT.md
start,end=f['address']+shift,f['end']+shift
assert f['frame_size']==592 and end-start==47416
assert mips(start,start+4)[f'{start:08x}']=='addiu $sp, $sp, -0x250'
assert list(mips(end-8,end).values())==['jr $ra','addiu $sp, $sp, 0x250']
ps1=results['ps1']=dict(sha256=file['sha256'],sym_start=hex(f['address']),shift=shift,
    prologue=mips(start,start+48),epilogue=mips(end-48,end),dispatch=mips(0x80044af8,0x80044b5c))
lines=[r for r in read('ps1/lines.json') if r['unit']==f['unit'] and r['file']==f['source_file']]
for op,end in zip(ops,[0x800459b0,0x80045ecc]):
    slot=0x800c0000-0x5424+4*(op-1)
    a=struct.unpack_from('<I',exe,slot-base)[0]
    records=[dict(sym=hex(r['address']),disc=hex(r['address']+shift),line=r['line'])
             for r in lines if a<=r['address']+shift<=end]
    assert records[0]['disc']==hex(a) and records[-1]['disc']==hex(end)
    blocks=[dict(index=i,**b) for i,b in enumerate(f['blocks']) if a<=b['start']+shift<end]
    ps1[op]=dict(slot=hex(slot),target=hex(a),code=mips(a,end),events_including_next=records,blocks=blocks)
    print(op,hex(a),[r['line'] for r in records],len(blocks))
(out/'ports.json').write_text(json.dumps(results,indent=2))

