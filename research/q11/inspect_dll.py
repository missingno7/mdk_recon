import pefile,capstone,sys,struct
pe=pefile.PE('C:/tools/watcom-11.0/binnt/wccd386.dll')
D=pe.get_memory_mapped_image()
base=pe.OPTIONAL_HEADER.ImageBase
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def dump(a,b):
    for i in md.disasm(D[a:b],a):
        print('%05x  %-7s %s'%(i.address,i.mnemonic,i.op_str))
def refs(a):
    s=struct.pack('<I',base+a)
    print(hex(a),[hex(i) for i in range(len(D)) if D.startswith(s,i)])
def calls(a):
    print(hex(a),[hex(i) for i in range(len(D)-5) if D[i]==232 and i+5+struct.unpack_from('<i',D,i+1)[0]==a])
if __name__=='__main__':
    for s in sys.argv[1:]:
        if s.startswith('r'):refs(int(s[1:],16))
        elif s.startswith('c'):calls(int(s[1:],16))
        else:dump(*(int(i,16) for i in s.split('-')))
