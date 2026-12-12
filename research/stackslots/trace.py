"""Observe only the compiler launched here. Win64 Python / WOW64, WCC386 11.0 base.
Based on the debug loop and N_TEMP observations in rayman_recon/tools/cgtrace.py.
Hardware execution stops only. No compiler code, data or disk modifications.
"""
import argparse,ctypes as C,ctypes.wintypes as W,struct,time,subprocess,sys,os,json,hashlib
from pathlib import Path
from types import SimpleNamespace
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import cc,compare

DLL='81460d4c6b5eaf87540eb29225d113dc360977f580b4b3991fb8e1bed441b275'
EXE='506dc43c0fb7034e71a309729121ab2d89cebbdce22631a60e2e2f94b1a03e89'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

class Context(C.Structure):
    _fields_=[(s,W.DWORD) for s in 'ContextFlags Dr0 Dr1 Dr2 Dr3 Dr6 Dr7'.split()]+[
        ('FloatSave',C.c_byte*112)]+[(s,W.DWORD) for s in
        'SegGs SegFs SegEs SegDs Edi Esi Ebx Edx Ecx Eax Ebp Eip SegCs EFlags Esp SegSs'.split()]+[
        ('ExtendedRegisters',C.c_byte*512)]
K=C.WinDLL('kernel32',use_last_error=True)
K.WaitForDebugEvent.argtypes=[C.c_void_p,W.DWORD]
K.ContinueDebugEvent.argtypes=[W.DWORD,W.DWORD,W.DWORD]
K.Wow64GetThreadContext.argtypes=[W.HANDLE,C.POINTER(Context)]
K.Wow64SetThreadContext.argtypes=K.Wow64GetThreadContext.argtypes
K.ReadProcessMemory.argtypes=[W.HANDLE,C.c_void_p,C.c_void_p,C.c_size_t,C.c_void_p]
K.CloseHandle.argtypes=[W.HANDLE]
K.GetFinalPathNameByHandleW.argtypes=[W.HANDLE,W.LPWSTR,W.DWORD,W.DWORD]
def check(ok):
    if not ok: raise C.WinError(C.get_last_error())

class Trace:
    def __init__(self):
        self.base=None
        self.rows=[]
        self.points=(0x6dd82,0x6dd87,0x6ddea,0x730d6)
        self.rough=[]
        self.rough_sorted=[]
    def read(self,a,n):
        b=C.create_string_buffer(n)
        check(K.ReadProcessMemory(self.hp,a,b,n,None))
        return b.raw
    def u(self,a):
        return struct.unpack('<I',self.read(a,4))[0]
    def names(self,a):
        out=[]
        while a:
            if len(out)>20000:raise ValueError('bad list')
            b=self.read(a,44)
            nxt,cls,ty,size,conflict,off,sym,usage,refs,alias,loc,num,block,flags=struct.unpack('<IBB2xIIiIHHIiIHH',b)
            if cls!=2:raise ValueError('unexpected name class')
            out.append(dict(id=num,offset=off,type=ty,size=size,usage=usage,flags=flags,loc=loc,block=block,
                refs=refs,sym=sym,savings=self.u(conflict+20) if conflict else None))
            a=nxt
        return out
    def hit(self,c):
        point=c.Eip-self.base
        if point==self.points[3]:
            self.rough.append(self.names(c.Eax))
            c.Dr3=self.base+0x730db
        elif point==0x730db:
            self.rough_sorted.append(self.names(c.Eax))
            c.Dr3=self.base+self.points[3]
        elif point==self.points[0]:
            assert c.Ebx==self.base+0x65df0 and c.Edx==0
            proc=self.u(self.base+0x9eccc)
            self.rows.append(dict(initial=self.u(proc+0x38),bias=self.u(proc+0x3c),intervals={},single={},rough=self.rough,rough_sorted=self.rough_sorted,before=self.names(c.Eax),
                flip=bool(self.u(self.u(self.base+0x9eccc)+0x28)&2)))
            self.rough=[]
            self.rough_sorted=[]
        elif point==self.points[1]:
            self.rows[-1]['sorted']=self.names(c.Eax)
            c.Dr0=self.base+0x6ddb6
            c.Dr1=self.base+0x6e2a3
            c.Dr3=self.base+0x6e118
        elif point==0x6ddb6:
            h=self.u(self.base+0x9ec68)
            self.rows[-1]['references']=[n['refs'] for n in self.names(h)]
            c.Dr0=self.base+self.points[0]
        elif point==0x6e118:
            self.rows[-1]['single'][self.u(c.Ebx+36)]=bool(c.Eax&255)
        elif point==0x6e2a3:
            self.rows[-1]['intervals'][self.u(c.Ebx+36)]=struct.unpack('<ii',self.read(c.Esp+4,8))
        else:
            c.Dr3=self.base+self.points[3]
            c.Dr1=self.base+self.points[1]
            self.rows[-1]['frame']=self.u(self.u(self.base+0x9eccc)+0x38)
            self.rows[-1]['after']=self.names(self.u(self.base+0x9ec68))
    def context(self,thread):
        c=Context()
        c.ContextFlags=0x10013
        check(K.Wow64GetThreadContext(thread,C.byref(c)))
        return c
    def run(self,cmd,cwd,env,**kwargs):
        p=subprocess.Popen(cmd,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                           creationflags=2|0x08000000)
        threads={}
        start=time.monotonic()
        exited=False
        pending=None
        try:
            while not exited:
                if time.monotonic()-start>90:raise TimeoutError('compiler trace')
                ev=C.create_string_buffer(176)
                if not K.WaitForDebugEvent(ev,500):continue
                kind,pid,tid=struct.unpack_from('<III',ev)
                pending=pid,tid
                status=0x10002
                if kind==3:
                    file,self.hp,threads[tid]=struct.unpack_from('<QQQ',ev,16)
                    if file:K.CloseHandle(file)
                elif kind==2:threads[tid]=struct.unpack_from('<Q',ev,16)[0]
                elif kind==4:threads.pop(tid,None)
                elif kind==5:exited=True
                elif kind==6:
                    file,addr=struct.unpack_from('<QQ',ev,16)
                    if file:
                        path=C.create_unicode_buffer(1024)
                        K.GetFinalPathNameByHandleW(file,path,1024,0)
                        K.CloseHandle(file)
                        if Path(path.value).name.lower()=='wccd386.dll':
                            if digest(Path(path.value))!=DLL:raise ValueError('unexpected compiler DLL')
                            self.base=addr
                            c=self.context(threads[tid])
                            c.Dr0,c.Dr1,c.Dr2,c.Dr3=[addr+x for x in self.points]
                            c.Dr7=0x55
                            check(K.Wow64SetThreadContext(threads[tid],C.byref(c)))
                elif kind==1:
                    code=struct.unpack_from('<I',ev,16)[0]
                    addr=struct.unpack_from('<Q',ev,32)[0]
                    if code in (0x80000004,0x4000001e) and self.base and addr-self.base in self.points+(0x6e2a3,0x6e118,0x6ddb6,0x730db):
                        c=self.context(threads[tid])
                        self.hit(c)
                        c.Dr6=0
                        c.EFlags|=0x10000
                        check(K.Wow64SetThreadContext(threads[tid],C.byref(c)))
                    elif code not in (0x80000003,0x4000001f):
                        status=0x80010001
                check(K.ContinueDebugEvent(pid,tid,status))
                pending=None
            log=p.communicate(timeout=5)[0].decode(errors='replace')
            if not p.returncode:
                obj=Path(cwd)/'unit.obj'
                obj.replace(self.out)
                return subprocess.run(cmd,cwd=cwd,env=env,**kwargs)
            return subprocess.CompletedProcess(cmd,p.returncode,log,'')
        finally:
            if not exited:
                p.kill()
                if pending:K.ContinueDebugEvent(*pending,0x10002)
                for _ in range(100):
                    ev=C.create_string_buffer(176)
                    if K.WaitForDebugEvent(ev,100):
                        kind,pid,tid=struct.unpack_from('<III',ev)
                        K.ContinueDebugEvent(pid,tid,0x10002)
                        if kind==5:break
                p.wait(timeout=5)

def observe(source,folder,rel):
    if C.sizeof(C.c_void_p)!=8 or C.sizeof(Context)!=716:raise ValueError('requires Win64 Python')
    profile=cc.profile('base')
    if profile['install']!='wc110': raise ValueError('wrong install')
    _,base=cc.install('wc110')
    if digest(base/'binnt/wcc386.exe')!=EXE or digest(base/'binnt/wccd386.dll')!=DLL:
        raise ValueError('wrong binary')
    previous=os.environ.get('MDK_SCRATCH')
    folder.mkdir(exist_ok=True,parents=True)
    observer=Trace()
    out=folder/'observed.obj'
    plain=folder/'plain.obj'
    before=digest(source)
    def build(obj):
        rc,log=cc.compile_one(source,obj,profile['flags'],'wc110','wcc386',as_name=rel)
        if rc:raise RuntimeError(log)
    observer.out=out.resolve()
    old=cc.subprocess
    try:
        os.environ['MDK_SCRATCH']=str(folder)
        cc.subprocess=SimpleNamespace(run=observer.run)
        build(plain)
    finally:
        cc.subprocess=old
        if previous is None:os.environ.pop('MDK_SCRATCH',None)
        else:os.environ['MDK_SCRATCH']=previous
    if before!=digest(source) or out.read_bytes()!=plain.read_bytes():raise ValueError('control mismatch')
    mod=compare.object_module(out)
    pubs=sorted((o,n) for n,i,o,_ in mod.publics if i and compare.code(mod.segments[i]))
    if not observer.rows or any('after' not in r for r in observer.rows):
        raise ValueError(f'no complete trace, DLL base {observer.base}, passes {len(observer.rows)}')
    return dict(source=source.name,sha256=before,dll=DLL,exe=EXE,profile=profile,omf=digest(out),
                publics=pubs,passes=observer.rows)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--out',type=Path,required=True,help='fresh scratch directory')
    parser.add_argument('--as-name',help='e.g. main/fan.c')
    args=parser.parse_args()
    args.out.mkdir(exist_ok=False,parents=True)
    data=observe(args.source,args.out,args.as_name)
    (args.out/'trace.json').write_text(json.dumps(data))
    print('Identical control OMF',data['omf'],'passes',len(data['passes']),'code publics',len(data['publics']))
