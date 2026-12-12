from run import *
def asm():
    (scratch/'span.asm').write_text((out/'span.asm').read_text())
    _,_,code,b,_=list(images())[1]
    expected=code[0x46ee4d-b:0x46ee6d-b]
    runner=tools/'nmlgcdos/msdos.exe'
    cases=[(roots[v]/'binnt/wasm.exe','-4r -q span.asm -fo=span.obj') for v in ['10.6','11.0']]
    cases+=[(tools/f'tasm-{v}/expanded/tasm32.exe','-ml -m5 span.asm span.obj') for v in ['4.0','5.0']]
    cases+=[(tools/'masm-5.10a/files/masm.exe','/Mx span.asm,span.obj,nul,nul;'),
            (tools/'masm-6.00/files/ml.exe','/c span.asm')]
    rows=[]
    for p,args in cases:
        obj=scratch/'span.obj'
        obj.unlink(missing_ok=True)
        cmd=[str(p)]+args.split()
        e=env('10.6' if '10.6' in str(p) else '11.0')
        if 'masm-' in str(p):
            cmd=[str(runner),'-e','-v5.00']+cmd
            e['PATH']=str(p.parent)
        x=subprocess.run(cmd,cwd=scratch,env=e,capture_output=True,timeout=10,input=b'')
        r=dict(path=str(p),sha256=sha(p),args=args,rc=x.returncode,output=(x.stdout+x.stderr).decode('latin1')[:500])
        if obj.exists() and x.returncode==0:
            try:
                m=omf.load(obj)[0]
                s,=[s for s in m.segments[1:] if s.size]
                r.update(code=s.data.hex(),equal=s.data==expected and all(s.covered) and not m.fixups)
            except Exception as exc:r.update(error=repr(exc))
        rows.append(r);print(ascii(r))
    save('assembler.json',dict(image='MDK95',start='0x46ee4d',end='0x46ee6d',runner=str(runner),runner_sha256=sha(runner),controls=rows))

def info(p):
    h=p.OPTIONAL_HEADER
    return dict(linker=[h.MajorLinkerVersion,h.MinorLinkerVersion],os=[h.MajorOperatingSystemVersion,h.MinorOperatingSystemVersion],
        subsystem=[h.Subsystem,h.MajorSubsystemVersion,h.MinorSubsystemVersion],
        stack=[h.SizeOfStackReserve,h.SizeOfStackCommit],heap=[h.SizeOfHeapReserve,h.SizeOfHeapCommit],
        characteristics=hex(p.FILE_HEADER.Characteristics),stub_sha256=hashlib.sha256(p.__data__[:128]).hexdigest(),
        sections=[[s.Name.rstrip(b'\0').decode(),hex(s.Characteristics),s.Misc_VirtualSize] for s in p.sections])

def emulator(p):
    ds=p.sections[[s.Name.rstrip(b'\0') for s in p.sections].index(b'DGROUP')]
    d=ds.get_data();base=p.OPTIONAL_HEADER.ImageBase
    hits={}
    for block in p.DIRECTORY_ENTRY_BASERELOC:
        for e in block.entries:
            j=e.rva-ds.VirtualAddress
            if e.type==3 and 2<=j<len(d)-3 and d[j-2:j]==b'\0\1':
                hits[struct.unpack_from('<I',d,j)[0]]=base+e.rva
    return [dict(code=hex(t),xi_ptr=hex(hits[t]),yi_ptr=hex(hits[t+1])) for t in hits if t+1 in hits and p.get_data(t-base,2)==b'\xc3\xc3']

def links():
    rows=[]
    for n,p,*_ in images():
        rows.append(dict(image=n,headers=info(p),emulator=emulator(p)))
    for v in ['9.5b','10.0','10.0a','10.5-pck','10.6','11.0']:
        for fp in (['-fpi','-fpi87'] if v=='11.0' else ['-fpi']):
            for lib in (['','kernel32'] if v=='11.0' else ['']):
                flags=default.replace('-fpi',fp)
                m,msg=compile_c(v,'wcc386',flags,list(probes())[2][1],'d.obj')
                w,warning=compile_c(v,'wcc386',flags,(out/'link.c').read_text(),'w.obj')
                assert w and m,(v,msg,warning)
                cmd='system nt_win option stack=80000 name mini.exe file w.obj,d.obj'+(' library '+lib if lib else '')
                f=scratch/'mini.exe'
                f.unlink(missing_ok=True)
                rc,msg=invoke(v,'wlink',cmd.split())
                r=dict(version=v,flags=flags,cmd=cmd,rc=rc,message=msg,defaultlibs=[x for x in m.comments if x.startswith('809f')],externs=m.externs[1:])
                if not rc:
                    p=pefile.PE(str(f))
                    r.update(headers=info(p),equal_headers=info(p)==rows[0]['headers'],emulator=emulator(p),entry=hex(p.OPTIONAL_HEADER.AddressOfEntryPoint))
                    p.close()
                rows.append(r)
                print(v,fp,lib,r.get('equal_headers'),r.get('emulator'),msg[:200] if rc else '')
    save('link.json',rows)

def additional():
    data={'packing':[],'directx':[]}
    for flag in ['','-zp1','-zp2','-zp4','-zp8']:
        m,msg=compile_c('11.0','wcc386',default+' '+flag,(out/'packing.c').read_text())
        d=m.segments[1].data
        assert d[:4]==bytes.fromhex('5589e5b8')
        data['packing'].append(dict(flag=flag,size=struct.unpack_from('<I',d,4)[0]))
    m,msg=compile_c('11.0','wcc386',default,(out/'dx.c').read_text())
    for libs in ['ddraw,dsound,dinput','ddraw,dsound,c:/tools/dx5sdk/lib/dinput.lib',','.join('c:/tools/dx5sdk/lib/'+x+'.lib' for x in ['ddraw','dsound','dinput'])]:
        cmd='system nt_win option stack=80000 name dx.exe file p.obj library '+libs
        f=scratch/'dx.exe'
        f.unlink(missing_ok=True)
        rc,text=invoke('11.0','wlink',cmd.split())
        result=dict(externs=m.externs[1:],cmd=cmd,rc=rc,message=text)
        if not rc:
            p=pefile.PE(str(f))
            c=p.sections[0].get_data()
            b=p.OPTIONAL_HEADER.ImageBase+p.sections[0].VirtualAddress
            result['imports']=[]
            for e in p.DIRECTORY_ENTRY_IMPORT:
                for i in e.imports:
                    if not i.name.startswith(b'Direct'):continue
                    thunk=c.index(b'\xff\x25'+struct.pack('<I',i.address))
                    calls=[hex(b+j) for j,x in enumerate(c[:-4]) if x==232 and j+5+struct.unpack_from('<i',c,j+1)[0]==thunk]
                    result['imports'].append(dict(name=i.name.decode(),dll=e.dll.decode(),hint=i.hint,thunk=hex(b+thunk),calls=calls))
            p.close()
        data['directx'].append(result)
    save('supplement.json',data)
if __name__=='__main__':
    asm()
    links()
    additional()
