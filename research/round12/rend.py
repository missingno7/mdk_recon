import sys,json,bisect,csv,re; sys.path.insert(0,'tools')
import pe,capstone
from collections import defaultdict
A=pe.load(); rows=list(csv.DictReader(open('research/tumap/functions.csv')))
F={int(r['va'],16):(int(r['bytes']),r['tu_name']) for r in rows}; sv=sorted(F)
R=json.load(open('recovery.json'))['tus']; nm={int(r['va'],16):(n,t) for t,e in R.items() for n,r in e['functions'].items()}
W=json.load(open('build/p4/work.json')); 
for v,w in W.items(): nm.setdefault(int(v,16),(w.get('name'),w.get('tu')))
S=json.load(open('config/symbols.json',encoding='utf-8')); S=S.get('symbols',S); dn={int(v['va'],16):(k,v.get('tu')) for k,v in S.items() if v['kind']=='data'}
own=[(int(d['va'],16),int(d['va'],16)+d['size'],t) for t,e in R.items() for k,d in e.get('data',{}).items()]
REN=re.compile(r'src/d3d/|main/ddraw|main/winvideo|share/window')
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def tu(va): return nm.get(va,(None,None))[1]
call=defaultdict(set); data=defaultdict(set); st=A.reloc_sites()
for va,(n,t) in F.items():
    me=tu(va) or t
    for i in md.disasm(A.read_va(va,n),va):
        if i.mnemonic in('call','jmp') and i.op_str.startswith('0x'):
            x=int(i.op_str,16)
            if x in nm and REN.search(nm[x][1] or '') and nm[x][1]!=me: call[me].add(nm[x][0])
    for s in range(va,va+n-3):
        if s in st:
            v=int.from_bytes(A.read_va(s,4),'little'); o=next((z for x,y,z in own if x<=v<y),None)
            if o and REN.search(o) and o!=me: data[me].add(dn.get(v,(hex(v),))[0])
neg='3d_sound interbsp intro loadmto mem optsound optutil soundset state_scale streamer d3d_init'.split()
pos='abortcon bni col_lut draw_tri loadmats readcfg muse5 cdcheck finish d3d_device d3d_execute window winkeys optdispl optload optmouse options optjoy optkey optmenu optperf message loadmto'.split()
for l,S_ in (('NEG',neg),('POS',pos)):
    for s in S_:
        k=next((t for t in R if t.endswith('/'+s+'.c')),s); print(l,k,'calls',sorted(call[k]),'data',sorted(data[k])[:12])
print(sorted(k for k in set(call)|set(data)))
print('=====')
# BSS start per file: contiguous runs of addresses referenced, owner = the file whose functions touch it, in code order
from collections import OrderedDict
refs=defaultdict(set)
for va,(n,t) in F.items():
    me=tu(va) or t
    for s in range(va,va+n-3):
        if s in st:
            v=int.from_bytes(A.read_va(s,4),'little')
            if 0x49c000<=v<0x59a000: refs[v].add(me)
order={}
for va in sv:
    me=tu(va) or F[va][1]; order.setdefault(me,len(order))
V=sorted(refs)
bss={t:(int(d['va'],16),d['size']) for t,e in R.items() for k,d in e.get('data',{}).items() if k=='_BSS'}
size={}
def alone(v): return next(iter(refs[v])) if len(refs[v])==1 else None
start={}
for a in V:
    t=alone(a)
    if t and t not in bss and t not in start and 0x57ec00<a<0x599a00: start[t]=a
for t,(a,s) in bss.items(): start[t]=a
ends=sorted((a+s) for a,s in bss.values())
HEAVY=lambda t:sorted((call[t]|data[t])-{'start_frame_','end_frame_','pumpEvents_'})
src=lambda t:open(t,encoding='latin1').read() if t.startswith('src/') else ''
for t,a in sorted(start.items(),key=lambda x:x[1]):
    prev=[v for v in V if v<a]; p=max(prev) if prev else 0; e=max([x for x in ends if x<=a],default=0); p=max(p+4 if p not in [] else 0,e) if p+4<=a else a
    dbl=bool(re.search(r'\bdouble\s+\w+\s*[;,=]',re.sub(r'(?s)/\*.*?\*/','',src(t)))); win='win' if re.search(r'win_api|win32_abi|ddraw_types',src(t)) else ''
    print(f'{t:26s}{a:x} {"NOT" if a%16 else ("YES+%d"%(a-p) if a>p else "any"):8s} double={int(dbl)} {win:4s}{HEAVY(t)[:5]}')
