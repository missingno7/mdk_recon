import re,sys
import capstone
MD = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
NAMES={'[ebx]':'E.x','[ebx + 4]':'E.y','[ebx + 8]':'E.z','[ecx]':'S.x','[ecx + 4]':'S.y','[ecx + 8]':'S.z',
'[edx + 0xc]':'min.x','[edx + 0x10]':'min.y','[edx + 0x14]':'min.z','[edx + 0x18]':'max.x','[edx + 0x1c]':'max.y','[edx + 0x20]':'max.z',
'[edx + 4]':'id','[edx + 8]':'param','[edx]':'type'}
def compact(code, base=0):
    ins=[(i.address-base, i.mnemonic, i.op_str) for i in MD.disasm(code, base)]
    out=[]
    k=0
    def nm(s):
        s=s.replace('dword ptr ','').replace('qword ptr ','q')
        s=re.sub(r'\[0x[0-9a-f]+\]|\[0\]','[K]',s)
        for a,b in NAMES.items(): s=s.replace(a,b)
        s=re.sub(r'\b0x([0-9a-f]{2,})\b', lambda m: '+%x'%(int(m.group(1),16)-base) if int(m.group(1),16)>=base and base else m.group(0), s)
        return s
    while k<len(ins):
        a,m,o=ins[k]
        if m=='fld':
            # gather x87 expression until fnstsw/sahf/jcc
            j=k; expr=[]
            while j<len(ins) and ins[j][1].startswith('f') and ins[j][1]!='fnstsw':
                expr.append(ins[j][1]+' '+nm(ins[j][2])); j+=1
            if j+2<len(ins) and ins[j][1]=='fnstsw' and ins[j+1][1]=='sahf' and ins[j+2][1].startswith('j'):
                out.append((a,'F: '+'; '.join(expr)+' ; '+ins[j+2][1]+' '+nm(ins[j+2][2])))
                k=j+3; continue
            else:
                out.append((a,'F: '+'; '.join(expr))); k=j; continue
        out.append((a,m+' '+nm(o))); k+=1
    return out
if __name__=='__main__':
    L=open('build/f1_conn/orig.txt').read().splitlines()[1:]
    code=b''.join(bytes.fromhex(l.split()[1]) for l in L)
    for a,s in compact(code,0x41c550): print('+%03x %s'%(a,s))
