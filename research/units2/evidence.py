"""Read the three locked PE images and the Mac update."""
import sys,csv,json,collections
sys.path[:0]=["tools","research/mac"]
import pe,capstone as c,pef
from common import sha256_bytes,load_json
md=c.Cs(c.CS_ARCH_X86,c.CS_MODE_32)
main=pe.load()
def dis(img,a,n):
    return list(md.disasm(img.read_va(a,n),a))
def show(ins):
    print(" ".join(f"{i.address:x} {i.mnemonic} {i.op_str}" for i in ins))
for name,p,w,g,s,r,l,f in [
 ("mdkd3d",0x4154dc,0x415540,0x415620,0x4162c0,0x416b4c,0x416d00,0x416f80),
 ("mdk95",0x41474c,0x4147b0,0x414890,0x4155c0,0x415e3c,0x416190,0x416410),
 ("mdk3dfx",0x414a80,0x414ae0,0x414bc0,0x4159a0,0x41622c,0x416580,0x416800)]:
    img=pe.load(name)
    print(name)
    for a,b in [(p,w),(w,g),(r,l if img.name=="mdkd3d" else l-416),(l,f)]:
        raw=img.read_va(a,b-a)
        n=len(raw.rstrip(b"\x00"))
        print(hex(a),hex(b),n,raw[-20:].hex())
    if name!="mdkd3d":
        extra=dis(img,l-416,416)
        show(extra[:6]+[i for i in extra if i.mnemonic in ("call","ret")]+extra[-8:])
    clip=0x4160c0 if name=="mdkd3d" else l-416
    for a,v,n in [(p,0x4154dc,90),(w,0x415540,212),(l,0x416d00,631),(s,0x4162c0,44),(r,0x416b4c,425),(g,0x415620,160),(f,0x416f80,192),(clip,0x4160c0,416)]:
        def fixed(img,a):
            raw=bytearray(img.read_va(a,n))
            for u in img.reloc_sites():
                if a<=u<a+n:raw[u-a:u-a+4]=bytes(4)
            for i in dis(img,a,n):
                if i.bytes[0]==232 and i.size==5:raw[i.address-a+1:i.address-a+5]=bytes(4)
            return raw
        assert fixed(img,a)==fixed(main,v),(name,hex(a))
    refs=collections.Counter(img.u32_va(v) for v in img.reloc_sites())
    slot,=[v for v in img.reloc_sites() if img.u32_va(v)==p]
    print("last FLIC slot",hex(slot),"refs after",[refs[slot+i] for i in range(4,20,4)])
    ins=dis(img,l,631)
    for j,i in enumerate(ins):
        if i.mnemonic=="call" and i.op_str==hex(s):
            show(ins[j-9:j+1] if name=="mdkd3d" else [i])
    show([i for i in ins if i.mnemonic=="ret"]+ins[-2:])
    show([i for i in dis(img,w,212) if i.mnemonic=="call"])
    if name=="mdkd3d":
        show(dis(img,s,44))
        show([i for i in ins if i.op_str in ("0x416ed6","0x416de3") or i.address in (0x416f09,0x416f0c)])
        auto=img.section("AUTO")
        base=auto.rva+img.image_base
        raw=img.section_bytes("AUTO")
        assert [base+i for i,x in enumerate(raw[:-4]) if x==233 and
                (base+i+5+int.from_bytes(raw[i+1:i+5],"little"))%2**32==0x402ab8]==[0x48420e]
        assert [v for v in img.reloc_sites() if img.u32_va(v)==0x48420e]==[0x492e00]
summary,_,_,code,_=pef.read_pef(pef.UPDATE)
assert summary["code_sha256"]==load_json("research/mac/pef.json")["update"]["code_sha256"]
ppc=c.Cs(c.CS_ARCH_PPC,c.CS_MODE_32|c.CS_MODE_BIG_ENDIAN)
show([i for i in ppc.disasm(code[0x65e5c:0x66260],0x65e5c) if i.mnemonic.startswith(("bl","stb"))])
print("PS1",[(f["name"],f["source_file"]) for f in load_json("research/ps1/functions.json") if any(t in f["name"].lower() for t in ("plot","pixel","gf_line","gfx_line","gf_reflect"))])
