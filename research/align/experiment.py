"""Run from root with python -B. Compile only in build/align. Never launch an object."""
import csv,sys,os,re,subprocess,shutil,hashlib,json
from pathlib import Path
from collections import Counter
sys.path.insert(0,'tools')
import cc,compare

root=Path.cwd()
out=root/'build/align'
out.mkdir(parents=True,exist_ok=True)
os.environ['MDK_SCRATCH']=str(out)
lane=root/'research/align'
vm=root/'candidates/vm02'
archive=root/'build/vm02'
tu='src/main/tr_alcmd.c'
prof=cc.profile(cc.default_profile(tu))
assert prof['install']=='wc110'
ent,base=cc.install(prof['install'])
exe=base/ent['tools'][prof['tool']]
src=(vm/'tr_alcmd.c').read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(src)=='1687f48314dd93a0793b837c26f418552084aa5b3e3a51dec1880726425cd394'
def code(obj):return bytes(compare.object_module(obj).segments[1].data)
def save(file,rows):
 with (lane/file).open('w',newline='') as f:
  w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)

def run(name,source,folder='t',rel=r'main\tr_alcmd.c',extra=0,gdb=None):
 if type(source)==str:source=source.replace('\r\n','\n').replace('\n','\r\n').encode()
 d=out/folder
 (d/rel).parent.mkdir(parents=True,exist_ok=True)
 (d/rel).write_bytes(source)
 (out/(name+'.c')).write_bytes(source)
 env=dict(SYSTEMROOT=os.environ['SYSTEMROOT'],WATCOM=str(base),
          INCLUDE=';'.join([str(out),*(str(base/p) for p in ent['include']),str(root/'src/include')]),
          PATH=str(base/'BINNT'),TMP=str(out),TEMP=str(out))
 if extra:env['ALIGN_CONTROL']='a'*extra
 args=[str(exe),*prof['flags'],rel,'-fo=unit.obj']
 obj=d/'unit.obj'
 obj.unlink(missing_ok=True)
 if gdb is not None:
  script='set pagination off\nset confirm off\nset breakpoint pending on\n'
  script+=''.join('set environment '+k+' '+v+'\n' for k,v in env.items())
  script+='set args '+' '.join(args[1:])+'\ncatch load WCCD386\nrun\n'+gdb+'\ncontinue\n'
  (d/'trace.gdb').write_text(script)
  (out/(name+'.gdb')).write_text(script)
  args=['gdb','-q','-nx','-batch','-x','trace.gdb','--args',*args]
 info=dict(name=name,cwd=str(d),args=args,env_chars=1+sum(len(k)+len(v)+2 for k,v in env.items()),source_size=len(source),sha256=sha(source))
 with (out/'runs.jsonl').open('a') as f:print(json.dumps(info),file=f)
 with (out/(name+'.log')).open('wb') as log:
  r=subprocess.run(args,cwd=d,env=None if gdb is not None else env,stdout=log,stderr=subprocess.STDOUT,timeout=240)
 assert not r.returncode and obj.is_file(),(name,(out/(name+'.log')).read_text()[-800:])
 dest=out/(name+'.obj')
 shutil.copyfile(obj,dest)
 b=code(dest)
 return b,dict(**info,code_size=len(b),code_sha256=sha(b))

def bp(addr,body):
 return f'break *0x694{addr:05x}\ncommands\nsilent\n{body}\ncontinue\nend\n'
trace=bp(0x46cce,r'printf "A %x %x %d %d %d\n",$eax,$ecx,*(int*)($eax+0xb8),*(int*)0x6949ec50,$ebx')+bp(0x46ee0,r'printf "R %x %x\n",*(int*)0x6949ecc8,$eax')+bp(0x73491,r'printf "W %x\n",$eax')+bp(0x764f4,r'printf "E %x %x %d\n",*(int*)($esp+8),*(int*)(*(int*)($esp+8)+0xb0),$eax')+bp(0x63489,r'printf "P %x %x %x\n",$eax,*(unsigned*)($ecx+8),*(unsigned char*)$ecx')

def controls():
 rows=[]
 for scope,s,old in [('tiny',(archive/'tiny80.c').read_bytes(),archive/'tiny80.obj'),('real',src,archive/'99.obj')]:
  for n,param in [('fixed',{}),('repeat',{}),('path',dict(folder='elsewhere')),('short',dict(rel='x.c')),('long',dict(rel=r'main\other\interpreter_long.c')),('env',dict(extra=8192)),('comment',{}),('lf',{})]:
   unit=s+b'/*'+b' '*8192+b'*/\r\n' if n=='comment' else s.replace(b'\r\n',b'\n') if n=='lf' else s
   b,row=run(scope+n,unit,**param)
   row['same_as_archive']=b==code(old)
   rows.append(row)
   print(row['name'],row['code_size'],row['same_as_archive'],flush=True)
 save('controls.csv',rows)
if __name__=='__main__':
 for mode in sys.argv[1:]:
  if mode=='controls':controls()
  else:
   key={'lf':'reallf','explicit':'wide_explicit'}.get(mode,mode)
   directory=archive if mode in ('99','tiny80') else out
   opts=dict(rel=r'main\other\interpreter_long.c') if mode in ('tinylong','sm_subdir') else {}
   if mode=='sm_subdir':opts['folder']='elsewhere'
   s=(directory/(key+'.c')).read_bytes()
   script=trace
   if mode=='sm_pairs81':script+=bp(0x67952,r'printf "Q %x %x\n",*(unsigned*)($esp+8),*(unsigned char*)$esp')
   b,info=run('trace'+mode,s,gdb=script,**opts)
   assert b==code(directory/(key+'.obj'))
   print(info['name'],info['code_sha256'],flush=True)
