from images import *
import subprocess,os,sys,capstone as cs,tempfile
sys.path.insert(0,'tools')
import omf
wc=Path('C:/tools/watcom-10.6');cc=wc/'binnt/wcc386.exe'
md=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_32)
def ins(code):
 return [m+' '+v for a,l,m,v in md.disasm_lite(bytes(code),0)]
results=[]
loaded={p:load(p) for p in (demo,retail)}
for cpu,opt,fp in [(cpu,opt,'-fpi87') for cpu in ['-3r','-4r','-5r','-5s','-3s'] for opt in ['-od -of','-od','-of','-ot -of','-d2 -of','-d2 -od -of','-d2','-od -of+','-ox -of','-or -ot -of','-d1 -od -of']]+[('-5r','-od -of',fp) for fp in ['-fpc','-fpi','-fpi87 -fp3','-fpi87 -fp5']]:
 with tempfile.TemporaryDirectory(dir=root) as td:
  env=dict(SYSTEMROOT=os.environ['SYSTEMROOT'],WATCOM=str(wc),PATH=str(cc.parent),TMP=os.path.abspath(td),TEMP=os.path.abspath(td))
  flags=('-bt=dos -s '+cpu+' '+opt+' '+fp).split()
  r=subprocess.run([cc,*flags,r'..\probe.c','-fo=a.obj'],cwd=td,capture_output=True,env=env,timeout=10)
  if r.returncode:raise ValueError(r.stdout,r.stderr)
  m,=omf.parse_object((Path(td)/'a.obj').read_bytes())
  code=m.segments[1].data
  a,b,c,d=sorted(i for n,s,i,l in m.publics if s==1)
  data=dict(fixups=[dict(site=f.off,width=f.size(),target=m.target_name(f)) for f in m.fixups if f.seg==1 and f.off<b],flags=' '.join(flags),size=b,imports=m.externs,take=ins(code[:b]),sample=ins(code[b:c]),scale=ins(code[c:d]),blend=ins(code[d:]))
  for p,x,n in ((demo,0x15438,102),(retail,0x408158,75)):
   start,target,*_=loaded[p];want=target[x-start:x-start+n];take=code[:b]
   skip={i for f in m.fixups if f.seg==1 for i in range(f.off,f.off+f.size())}
   data[p.name]=dict(length=n,differing_offsets_outside_fixups=[i for i,(l,r) in enumerate(zip(take,want)) if i not in skip and l!=r],uncompared_tail=abs(b-n))
   z,n=(0x154a0,217) if p==demo else (0x4081a4,157)
   want=target[z-start:z-start+n]
   data[p.name]['blend']=dict(length=n,object_length=len(code)-d,fixups=[dict(site=f.off-d,width=f.size(),target=m.target_name(f)) for f in m.fixups if f.seg==1 and f.off>=d],differing_offsets_outside_fixups=[i for i,(l,r) in enumerate(zip(code[d:],want)) if i+d not in skip and l!=r])
  results.append(data)
  print(data['flags'],b,*[len(data[p.name]['differing_offsets_outside_fixups']) for p in (demo,retail)])
save('probes.json',dict(compiler=str(cc),sha256=sha(cc.read_bytes()),source=sha((root/'probe.c').read_bytes()),results=results))





