from libraries import *
import struct,os,subprocess
# Independently selected half-open intervals through final return, no padding.
ranges=dict(relativeOffset=(0x42ebb0,0x42ebc6),absoluteOffset=(0x42ebc8,0x42ebdc),
            distanceSquared=(0x417480,0x4174aa),sameString=(0x43a040,0x43a06d),
            putBuffer=(0x42ed14,0x42ed3e),applyIndex=(0x4240a0,0x4240c2),
            selectScale=(0x433adc,0x433b25),textWidth=(0x4159d4,0x415a1e),
            smallTextWidth=(0x415b8c,0x415bd6))
symbols=dict(putByte=0x42ec80,stageOne=0x424194,stageTwo=0x424224,setEnabled=0x431b00,scale=0x491cc4,font=0x574424,smallFont=0x574420)
def env(v):
    r=roots[v]
    return dict(SYSTEMROOT=os.environ['SYSTEMROOT'],WATCOM=str(r),INCLUDE=f'{r}/h;{r}/h/nt',PATH=str(r/'binnt'),TMP=str(scratch),TEMP=str(scratch))
def invoke(v,tool,args):
    cmd=[str(roots[v]/'binnt'/(tool+'.exe'))]+args
    r=subprocess.run(cmd,cwd=scratch,env=env(v),capture_output=True,timeout=12,input=b'')
    return r.returncode,(r.stdout+r.stderr).decode('latin1').strip()
def compile_c(v,tool,flags,src,obj='p.obj'):
    (scratch/obj).unlink(missing_ok=True)
    (scratch/'p.c').write_text(src)
    rc,msg=invoke(v,tool,flags.split()+['p.c','-fo='+obj])
    if rc or not (scratch/obj).exists():return None,f'{rc} {msg[:400]}'
    return omf.load(scratch/obj)[0],msg
default='-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi'


def probes():
    src=(out/'probes.c').read_text()
    chunks=src.strip().split('\n\n')
    assert len(chunks)==len(ranges)
    for k,c in zip(ranges,chunks):
        assert k in c
        yield k,c+'\n',ranges[k]
    yield 'offsetPair','\n\n'.join(chunks[:2])+'\n',(0x42ebb0,0x42ebdc)

def compare(m,a,b,code,base,sites,bindings=symbols):
    want=code[a-base:b-base]
    parts=[(i,s) for i,s in enumerate(m.segments) if s and s.cls=='CODE' and s.size]
    if len(parts)!=1:return dict(reason='code segments',count=len(parts))
    i,s=parts[0]
    assert all(s.covered)
    data=bytearray(s.data)
    abs_sites=[]
    unresolved=[]
    fixes=[]
    for f in m.fixups:
        if f.seg!=i:continue
        assert f.size()==4
        name=m.target_name(f)
        sym=name.removeprefix('W?').split('$')[0].strip('_')
        target=a if f.target[0]&3==0 and f.target[1]==i else bindings.get(sym)
        fixes.append([f.off,name,'rel' if f.self_rel else 'abs'])
        if target is None:
            unresolved.append(name)
            continue
        if not f.self_rel:abs_sites.append(a+f.off)
        val=target+f.disp+struct.unpack_from('<I',data,f.off)[0]-(a+f.off+4 if f.self_rel else 0)
        struct.pack_into('<I',data,f.off,val&0xffffffff)
    mismatch=next((j for j,(x,y) in enumerate(zip(data,want)) if x!=y),None)
    ok_sites=sorted(abs_sites)==[x for x in sites if a<=x<b]
    exact=not unresolved and ok_sites and data==want
    return dict(result='RELOC_NORMALIZED' if exact and fixes else 'STRICT' if exact else 'UNRESOLVED',
                bytes_equal_with_provisional_bindings=exact,generated=len(data),first_diff=mismatch,
                align_code=s.align,publics=[n for n,si,_,_ in m.publics if si==i],fixups=fixes,unbound=unresolved,sites_equal=ok_sites)

def configs():
    for v in versions:
        if v not in ('10.5','11.0/Updates','open1.4'):yield v,'wcc386',default
    for v in ['10.5-pck','10.6','11.0']:yield v,'wpp386',default
    for v in ['10.6','11.0']:
        for tool in ['wcc386','wpp386']:
            if v!='11.0' or tool!='wcc386':
                yield v,tool,default.replace('-oaxt','-oxt')
    for key,vals in [('-5r',['-3r','-4r','-6r','-3s','-4s','-5s','-6s']),
                     ('-of+',['','-of']),('-fpi',['-fpc','-fpi87','-fpi -fp3','-fpi -fp5','-fpi -fp6']),
                     ('-oaxt',['','-ot','-ox','-od','-os','-oxt','-oaxt -zp1','-oaxt -zp4','-oaxt -zp8','-oaxt -bm']),
                     ('-s -oaxt',['-oaxt','-ot'])]:
        for val in vals:yield '11.0','wcc386',' '.join(default.replace(key,val).split())

def run():
    name,pe,code,base,sites=next(images())
    inputs=list(probes())
    with (out/'probes.jsonl').open('w') as stream:
        for v,tool,flags in configs():
            line=''
            cases=inputs[:]
            if v=='11.0' and tool=='wcc386' and flags==default:
                initial=(out/'initial.c').read_text().strip().split('\n\n')
                for j in [1,2]:cases.append((inputs[j][0]+'_initial',initial[j]+'\n',inputs[j][2]))
                width=inputs[7][1]
                for label,variant in [
                    ('order',width.replace('    int width = 0;\n    unsigned offset;', '    unsigned offset;\n    int width = 0;')),
                    ('direct',width.replace('    unsigned char *glyph;\n','').replace('            glyph = font + offset;\n            width += glyph[2];','            width += font[offset + 2];'))]:
                    cases.append(('textWidth_'+label,variant,inputs[7][2]))
            for k,src,(a,b) in cases:
                r=dict(probe=k,source_sha256=hashlib.sha256(src.encode()).hexdigest(),version=v,compiler=tool,flags=flags,va=hex(a),size=b-a,
                       oracle_sha256=hashlib.sha256(code[a-base:b-base]).hexdigest(),result='UNRESOLVED')
                m,msg=compile_c(v,tool,flags,src)
                if msg:r['diagnostic']=msg[:300]
                if m:
                    r.update(compare(m,a,b,code,base,sites))
                    if v=='11.0' and tool=='wcc386' and flags==default and k=='putBuffer':
                        assert not compare(m,a,b,code,base,sites,dict(symbols,putByte=symbols['putByte']+1))['bytes_equal_with_provisional_bindings']
                line+=('!' if not m else '+' if r.get('bytes_equal_with_provisional_bindings') else '-')
                print(json.dumps(r,separators=(',',':')),file=stream)
            print(v,tool,flags,line,flush=True)
if __name__=='__main__':run()
