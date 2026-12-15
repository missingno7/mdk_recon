"""map D3D data addresses into the other builds through functions with identical masked bytes"""
import sys,json,re,pickle; sys.path.insert(0,'tools')
import pe
A=pe.load(); F=[(int(f['va'],16),f['size']) for f in json.load(open('config/functions.json'))['functions'] if f['size']>=20]
sa=A.reloc_sites()
def text(img):
    s=next(x for x in img.sections if 'TEXT' in str(getattr(x,'name',x)).upper() or getattr(x,'name','')=='AUTO') if 0 else None
def run(name):
    B=pe.load(name); sb=sorted(B.reloc_sites()); sbs=set(sb)
    lo=min(sb)&~0xfff; hi=max(v for v in sb if v<0x490000+0x10000)
    secs=[(0x401000,0)]
    # code range of B
    end=0x401000
    while True:
        try: B.read_va(end,0x1000); end+=0x1000
        except Exception: break
        if end>0x600000: break
    code=bytearray(B.read_va(0x401000,end-0x401000))
    for s in sb:
        if 0x401000<=s<end-4: code[s-0x401000:s-0x401000+4]=b'\0\0\0\0'
    code=bytes(code); M={}
    for va,size in F:
        raw=bytearray(A.read_va(va,size)); pos=[k for k in range(size) if va+k in sa]
        for k in pos: raw[k:k+4]=b'\0\0\0\0'
        # wildcard relative calls
        import capstone
        md=run.md; pat=b''; last=0; calls=[]
        for i in md.disasm(bytes(raw),va):
            if i.size==5 and raw[i.address-va] in (0xe8,0xe9): calls.append(i.address-va+1)
        out=bytearray(); k=0; cs=set(calls)
        parts=[]; p=0
        for c in calls: parts.append(re.escape(bytes(raw[p:c]))); p=c+4
        parts.append(re.escape(bytes(raw[p:]))); rx=re.compile(b'....'.join(parts),re.S)
        m=rx.search(code)
        if not m or rx.search(code,m.start()+1): continue
        bva=0x401000+m.start()
        for k in pos:
            if bva+k not in sbs: break
            a=int.from_bytes(A.read_va(va+k,4),'little'); b=int.from_bytes(B.read_va(bva+k,4),'little'); M.setdefault(a,{}).setdefault(b,0); M[a][b]+=1
    return M
import capstone; run.md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
if __name__=='__main__':
    R={n:run(n) for n in sys.argv[1:]}; pickle.dump(R,open('build/p4/xbuild.pkl','wb'))
    for n,m in R.items(): print(n,len(m),'ambiguous',sum(len(v)>1 for v in m.values()))
