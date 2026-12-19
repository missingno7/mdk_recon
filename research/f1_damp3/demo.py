"""Use calc_camera's OMF disassembler with a private short DOS compiler directory."""
from pathlib import Path
import sys, subprocess, os, re, json, collections, difflib
sys.path.insert(0,'research/f1_cam/probes/demo')
import h
d=Path('build/f1_damp3/d')
d.mkdir(exist_ok=True)
asm=Path('research/demo/MDKDEMO.asm.txt').read_text()
frames=json.load(open('research/demo/MDKDEMO.frames.json'))['frames']
for k,v in frames.items():
 if 0x36cf4<=int(k,16)<=0x3ace8:
  print(k,hex(v['frame']), ' '.join(hex(i)[2:]+(f'*{c}' if c>1 else '') for i,c in collections.Counter(v['calls']).items()))
for dest in (0x37d88,0x39f68,0x3a2b8):
 print('callers of',hex(dest), [k for k,v in frames.items() if dest in v['calls']])
for expr in [r'\b0xc9\b',r'\b0x40304000\b',r'\b0x3e4ccccd\b']:
 print(expr,len(re.findall(expr,asm)))
def compile_(src,name,va):
 (d/'a.c').write_text(src)
 env=dict(SYSTEMROOT=os.environ['SYSTEMROOT'],WATCOM=str(h.wc),PATH=str(h.cc.parent),TMP=str(d.resolve()),TEMP=str(d.resolve()),INCLUDE=str(h.wc/'H'))
 subprocess.run([str(h.cc),'-zq','-bt=dos','-s','-5r','-d2','-of','-fpi87','a.c','-fo=a.obj'],cwd=d,env=env,check=True)
 h.BASE=va
 return h.lines(h.omf.parse_object((d/'a.obj').read_bytes())[0],name)
def want(a,b):
 return [' '.join(l.split()[1:]) for l in asm.splitlines() if l.strip() and a<=int(l[:8],16)<b]
s=Path('research/f1_damp3/inertia.c').read_text()
a=want(0x39f68,0x3a056)
for t in [s,s.replace('*v -=','*v = *v -'),s.replace('0.0','0.f'),s.replace('friction * g_833d0','g_833d0 * friction').replace('fast_g_833d0 * friction','g_833d0 * fast_friction')]:
 b=[l for _,l in compile_(t,'lose_',0x39f68)]
 print('inertia',len(a),len(b),sum(max(h-l,v-u) for k,l,h,u,v in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if k!='equal'))
 if t==s:print('\n'.join(difflib.unified_diff(a,b,n=1))[:800])
