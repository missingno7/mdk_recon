"""Record Watcom temporary creation sites in the pinned compiler child.
Calls are candidate direct-call return addresses on the stack, filtered by compiler image."""
from trace3 import *
import struct
def birth(f,name,rel='main/tr_damp.c'):
 class Birth(wcctrace.watch('sort',None)):
  def __init__(self):
   trace.Trace.__init__(self)
   self.points=(0x48004,0x6dd82,0x730d6,0x47f94)
   self.events=[]
   self.passes=0
  def hit(self,c):
   k=c.Eip-self.base
   if k==0x6dd82:
    self.rows.append(dict(after=True,events=self.events))
    self.events=[]
    self.passes=0
   elif k==0x730d6:
    self.passes+=1
   elif k==0x48004:
    n=self.u(c.Eax+36)
    stack=struct.unpack('<64I',self.read(c.Esp,256))
    pc=[i-self.base for i in stack if 0x1000<i-self.base<0x90000 and self.read(i-5,1)==b'\xe8']
    self.events.append((n,self.u(c.Eax+8),self.passes,[hex(i) for i in pc[:7]]))
 orig=wcctrace.trace.Trace
 try:
  wcctrace.trace.Trace=Birth
  x=wcctrace.trace.observe(f,D/('b'+name),rel)
 finally:wcctrace.trace.Trace=orig
 assert len(x['publics'])==len(x['passes'])
 return {k[1]:p['events'] for k,p in zip(x['publics'],x['passes'])}
if __name__=='__main__':
 for name in sys.argv[1:]:
  test=name=='mini'
  data=birth(D/('tr'+name+'.c'),name,'main/probe.c' if test else 'main/tr_damp.c')
  (D/(name+'_sites.json')).write_text(json.dumps(data))
  ev=data['base_' if test else slots.PUB]
  for i,s,p,a in ev:
   if i >= (45 if test else 445):
    print(i,s,p,*a[:4])
