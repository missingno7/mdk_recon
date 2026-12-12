from discs import *
def word(b,x):return struct.unpack_from('<H',b,x)[0]
def szdd(b):
 buf=bytearray(b' '*4096);p=4080;out=bytearray();j=14
 while j<len(b):
  flags=b[j];j+=1
  for i in range(8):
   if j>=len(b):break
   if flags&(1<<i):v=b[j];j+=1;pos=0;n=1
   else:pos=b[j]+16*(b[j+1]&240);n=(b[j+1]&15)+3;j+=2
   for h in range(n):
    if n>1:v=buf[(pos+h)%4096]
    out.append(v);buf[p]=v;p=(p+1)%4096
 assert len(out)==u(b,10)
 return bytes(out)
def members(k,b):
 if b.startswith(b'\x13]e\x8c'):
  j=u(b,41);dirs=[]
  for _ in range(word(b,49)):
   dirs.append(b[j+6:j+6+word(b,j+4)].decode('latin1'));j+=word(b,j+2)
  assert j==u(b,51)
  names=[]
  for _ in range(word(b,12)):
   names.append(dirs[word(b,j+1)]+'/'+b[j+30:j+30+b[j+29]].decode('latin1'));j+=word(b,j+23)
  assert j==u(b,51)+u(b,55)
  return 'InstallShield3',names
 if b.startswith(b'SZDD\x88\xf0\x27\x33'):
  raw=szdd(b)
  return 'SZDD',[k[:-1]+chr(b[9]),'MDK text hits %d'%len(re.findall(rb'mdk|m\.d\.k|shiny entertainment',raw,re.I))]
 if b.startswith(b'KWAJ'):return 'KWAJ (header only)',[b[:14].hex()]
 if k.lower().endswith('.pak') and 4<u(b,0)<len(b):
  names=[];j=4
  while j<u(b,0) and b[j]:
   e=b.index(b'\0',j);names.append(b[j:e].decode('ascii'));j=e+5
  return 'Toonstruck PAK',names
 if b'MSCF' in b:
  names=[]
  for m in re.finditer(rb'MSCF\0\0\0\0',b):
   j=m.start()+u(b,m.start()+16)
   for _ in range(word(b,m.start()+28)):
    e=b.index(b'\0',j+16);names.append(b[j+16:e].decode('latin1'));j=e+1
  if names:return 'CAB',names
 if b'-lh' in b:
  names=[]
  for m in re.finditer(rb'-lh[0-7d]-',b):
   j=m.start()-2
   if j>=0 and j+22<len(b) and b[j]>=22 and b[j+20] in (0,1) and sum(b[j+2:j+2+b[j]])%256==b[j+1]:
    names.append(b[j+22:j+22+b[j+21]].decode('latin1'))
  if names:return 'LHA',names
 return None
