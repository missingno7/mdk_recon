from images import *
import subprocess,os,tempfile,sys
sys.path.insert(0,'tools');import omf
wc=Path('C:/tools/watcom-10.6');cc=wc/'binnt/wcc386.exe'
src=(root/'probe.c').read_text();target=load(demo)[1][0x54a0:0x5579]
pieces=['extern Node','int sample','float scale','typedef unsigned']
pos=[src.index(s) for s in pieces]
rows=[]
with tempfile.TemporaryDirectory(dir=root) as td:
 for i in range(8):
  s=src[:pos[0]]+''.join(src[pos[n]:pos[n+1]] for n in range(3) if (1<<n)&i)+src[pos[3]:]
  for j in ('','-or','-ot','-or -ot'):
   (Path(td)/'b.c').write_text(s)
   cmd=[cc,'-bt=dos','-5r','-d2','-of','-s','-fpi87',*j.split(),'b.c','-fo=b.obj']
   r=subprocess.run(cmd,cwd=td,env=dict(SYSTEMROOT=os.environ['SYSTEMROOT'],WATCOM=str(wc),PATH=str(cc.parent),TMP=os.path.abspath(td),TEMP=os.path.abspath(td)),capture_output=True,timeout=10)
   if r.returncode:raise ValueError(r.stdout,r.stderr)
   m,=omf.parse_object((Path(td)/'b.obj').read_bytes());x=next(x for n,seg,x,l in m.publics if n=='blend_');b=m.segments[1].data[x:]
   mask={k-x for f in m.fixups if f.seg==1 and f.off>=x for k in range(f.off,f.off+f.size())}
   diff=[idx for idx,(a,k) in enumerate(zip(b,target)) if idx not in mask and a!=k]
   rows.append(dict(peers=[n for n,seg,off,l in m.publics if off<x],flags=cmd[1:-2],length=len(b),masked=sorted(mask),differences=diff))
   print(i,j,len(b),len(diff))
save('context.json',rows)
