from pathlib import Path
import sys,os,re,hashlib
R=Path('research/f1_damp3')
D=Path('build/f1_damp3')
assert Path(os.environ["MDK_SCRATCH"]).resolve()==D.resolve()
sys.path[:0]=[str(R.resolve()),'research/f1_damp','research/stackslots','tools']
import slots
import trace
TU='src/main/tr_damp.c'
file=Path(TU).read_bytes()
def body(t):
 return t.decode('latin1').replace('\r\n','\n').split('void DAMP_ControlSnowBoard(void)\n')[1].split('\n}',1)[0]+'\n}'
def full(b):
 return slots.splice(file.decode('latin1').replace('\r\n','\n'),b).replace('\n','\r\n' if b'\r\n' in file else '\n').encode('latin1')
def prior(s):
 return body(Path('candidates/f1_damp/near/0046ac4c'+s+'.c').read_bytes())
ps,near=prior('_ps1'),prior('')
if __name__=='__main__':
 assert full(body(file))==file
 for name,b in [('ps',ps),('near',near)]:
  p=D/(name+'.c')
  p.write_bytes(full(b))
  print(name,len(full(b)),hashlib.sha256(full(b)).hexdigest())
