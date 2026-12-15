"""Additional RVA sets for the wcctrace debugger, using a constant driver path."""
from probe import *
from struct import unpack_from
def observe(cls,n,which='cursor',*,require_equal=True,**kw):
    d=cwd(n)
    cfg=(setup,cursor,'base') if which=='cursor' else (alcmd,Path('src')/alcmd,'base-d2')
    arg,env=command(d,kw.pop('rel',cfg[0]),kw.pop('src',cfg[1]),cfg[2],**kw)
    for name,h in [('wcc386.exe',trace.EXE),('wccd386.dll',trace.DLL)]:
        cp=B/name
        if not cp.exists():shutil.copyfile(Path(arg[0]).parent/name,cp)
        assert trace.digest(cp)==h
    arg[0]=str(B/'wcc386.exe')
    z=cls()
    z.out=B/('obs'+cls.__name__+'.obj')
    r=trace.Trace.run(z,arg,d,env,capture_output=True,text=True,timeout=120)
    assert r.returncode==0,(r.stdout,r.stderr)
    same=(d/'unit.obj').read_bytes()==z.out.read_bytes()
    if require_equal:assert same
    z.meta=dict(cwd=n,which=which,command=arg,env=env,omf_control=same,text=sha(text(compare.object_module(z.out))))
    if not same:z.meta.update(control_text=sha(text(compare.object_module(d/'unit.obj'))))
    return z
class Mul(wt.watch('reg',None)):
    def __init__(self):
        super().__init__()
        self.points=(0x7db1c,0x7db24,0x7db29,0x7d94c)
    def hit(self,c):
        pc=c.Eip-self.base
        if pc==0x7db1c:
            a=c.Ebx
            op=self.u(c.Edx+0x4c)
            self.rows.append(dict(temp=hex(a),cls=self.u(a+4)&255,alias=hex(self.u(a+28)),low=self.u(a+28)&255,
                op=hex(op),real_type=self.u(op+28)&255,raw=self.read(op,36).hex(),check=False))
        elif pc==0x7db24:self.rows[-1]['check']=True
        elif pc==0x7db29:self.rows[-1]['changed']=c.Eax!=c.Edx
        else:self.rows[-1].update(cost=c.Eax,other=self.u(c.Esp))
class Heap(wt.watch('reg',None)):
    def __init__(self):
        super().__init__()
        self.points=(0x45aec,0x46cce,0x7db1c,0x7db24)
    def hit(self,c):
        pc=c.Eip-self.base
        if pc==0x45aec:
            if self.rows:
                prev=self.rows[-1]
                raw=self.read(prev['a'],min(prev['size'],512))
                pos=raw.lower().find(b'd:\\prog')
                if pos>=0:prev['path']=raw[pos:].split(b'\x00')[0].decode('ascii','replace')
            self.rows.append(dict(a=c.Eax,size=c.Edx,caller=hex(self.u(c.Esp+8)-self.base)))
        elif pc==0x7db1c:c.Dr0=0
if __name__=='__main__':
    for n in (40,41,42):
        t=observe(Mul,n)
        print(n,t.rows[:5])
        h=observe(Heap,n)
        save(B/f'heap{n}.json',h.rows)
        print(len(h.rows),[a for a in h.rows if 'path' in a][:4])
