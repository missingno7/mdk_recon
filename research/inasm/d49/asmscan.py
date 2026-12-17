# instruction shapes of open functions never seen in accepted C functions
import json,sys,glob,re,collections
import pefile,capstone
p=[f for f in glob.glob('assets/**/*',recursive=True) if f.upper().endswith('MDKD3D.EXE')][0]
pe=pefile.PE(p,fast_load=True); b=pe.OPTIONAL_HEADER.ImageBase
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
F={f['va']:f for f in json.load(open('config/functions.json'))['functions']}
r=json.load(open('recovery.json')); acc=set()
for t,v in r['tus'].items():
  if t.endswith('.c'):
    for f in v['functions'].values(): acc.add(f['va'][-8:])
inl=set(json.load(open('config/inline_routines.json'))['functions'])
O="004026d0 0042b468 0046fae0 0046fa3c 004709d8 0047070c 0046f6b8 0042e654 0043daf4 0040d6c0 00467a70 00401cb8 0042fb18 00468db8 00463a94 0041b0c0 004174d0 00433b50 0041c550 0046ac4c 0043731c".split()
def dis(va):
  f=F[va]; n=int(f['code_end'],16)-int(va,16)
  return list(md.disasm(pe.get_data(int(va,16)-b,n),int(va,16)))
R8='al|bl|cl|dl|ah|bh|ch|dh';R16='ax|bx|cx|dx|si|di|bp|sp';R32='eax|ebx|ecx|edx|esi|edi'
def sh(i):
  s=i.mnemonic+' '+i.op_str
  if i.mnemonic[0]=='j' or i.mnemonic=='call' and '[' not in s: return i.mnemonic
  s=re.sub(r'\b(%s)\b'%R32,'R',s); s=re.sub(r'\b(%s)\b'%R16,'W',s); s=re.sub(r'\b(%s)\b'%R8,'B',s)
  s=re.sub(r' ([+-]) (0x[0-9a-f]+|\d+)\]',r'+N]',s); s=re.sub(r'\[(0x[0-9a-f]+)\]','[G]',s); s=re.sub(r', (-?0x[0-9a-f]+|-?\d+)$',', N',s)
  return s
C1=collections.defaultdict(set);C2=collections.defaultdict(set);C3=collections.defaultdict(set)
for va in acc:
  if va in inl or va not in F: continue
  s=[sh(i) for i in dis(va)]
  for k,x in enumerate(s): C1[x].add(va); C2[tuple(s[k:k+2])].add(va); C3[tuple(s[k:k+3])].add(va)
print(len(acc))
for va in O:
  I=dis(va); s=[sh(i) for i in I]
  one=[(I[k],len(C1[s[k]])) for k in range(len(s)) if len(C1[s[k]])<=1]
  t3=sum(1 for k in range(len(s)-2) if len(C3[tuple(s[k:k+3])])==0)
  t2=sum(1 for k in range(len(s)-1) if len(C2[tuple(s[k:k+2])])==0)
  print('==',va,F[va].get('name',''),'n',len(s),'rare1',len(one),'new2',t2,'new3',t3,'%.0f%%'%(100*t3/len(s)))
  for i,c in one[:14]: print('     %x %s %s (%d)'%(i.address,i.mnemonic,i.op_str,c))
