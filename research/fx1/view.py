from census import *
sw=pe.load('mdk95')
sw.text=sw.section_bytes('AUTO')
sw.sites=sorted(sw.reloc_sites())
sw.iat={v:dll.lower()+'!'+n for dll,n,v in sw.imports()}
sw.thunk={v-2:sw.iat[sw.u32_va(v)] for v in sw.sites if lo<=v<lo+len(sw.text) and sw.text[v-lo-2:v-lo]==b'\xff\x25' and sw.u32_va(v) in sw.iat}
def name(a):
    if not a:return '?'
    return label(a).rstrip('_') if a in games else '|'.join(D.get(a,{}).get('names',[])) or hx(a)
def display(a,b=None,img=f,keep='',prev=0):
    hist=[]
    for p,n,m,o in ix.md.disasm_lite(img.text[a-lo:(b or E[a])-lo],a):
        if m=='call' and o.startswith('0x'):
            destv=int(o,16)
            o=img.thunk.get(destv,name(Z.get(destv))+' '+o if img==f else o)
        s='%x %s %s'%(p,m,o)
        if re.search(keep,s):
            print(' | '.join(hist[-prev:]+[s]) if prev else s);hist=[]
        else:hist.append(m+' '+o)
if __name__=='__main__':pass
