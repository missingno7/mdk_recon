"""Read-only cross-architecture feature extraction. Run from repository root with -B."""
import sys,json,collections as c,hashlib,struct,re,csv
from pathlib import Path
import capstone as cs
sys.path.insert(0,'tools')
import pe,psxsym
X=Path('research/crosswalk')
PS=Path('research/ps1')
J=lambda p: json.loads(p.read_bytes())
hex8=lambda x:f'{x:08x}'
def write(name,obj):
    (X/name).write_text(json.dumps(obj,indent=1)+'\n')
def rows(name,data):
    with (X/name).open('w',newline='') as h:
        out=csv.DictWriter(h,fieldnames=data[0])
        out.writeheader()
        out.writerows(data)
def strings(data,base):
    return {base+m.start():m[1].decode() for m in re.finditer(rb'([\x20-\x7e\t\r\n]{3,})\0',data)}
def psx():
    files={0:'SCPS_100.52',7:'wad/overlay.bin',8:'wad/movies.bin'}
    d={k:(Path('extracted/ps1')/f).read_bytes() for k,f in files.items()}
    hashes={r['name']:r['sha256'] for r in J(PS/'wad.json')}
    hashes['SCPS_100.52']='a7355b4563998c188cc2070877dbfc57869cc1d83faf942975c68a2ad543b844'
    assert d[0][0x80818:0x80820].hex()=='0b801c3cb47b9c27'
    for k,data in d.items():
        assert hashlib.sha256(data).hexdigest()==hashes[Path(files[k]).name]
        print(files[k],hashlib.sha256(data).hexdigest())
    bases={0:0x8000f800,7:0x800e5938,8:0x800e5938}
    st={k:strings(v,bases[k]) for k,v in d.items()}
    R=sorted(J(PS/'functions.json'),key=lambda f:(f['overlay'],f['address']))
    # First index with indicated END displacement. Begin at previous end displacement.
    runs={0:0,7:16,39:92,88:152,125:116,216:180,532:156,534:132,537:88,698:124}
    md=cs.Cs(cs.CS_ARCH_MIPS,cs.CS_MODE_MIPS32|cs.CS_MODE_LITTLE_ENDIAN)
    md.skipdata=True
    checks=[]; features=[]
    s=0
    for i,f in enumerate(R):
        ov=f['overlay']
        a=f['address']+(8 if ov else s)
        s=8 if ov else runs.get(i,s)
        b=f['end']+s
        body=d[ov][a-bases[ov]:b-bases[ov]]
        assert b-a==len(body)>0
        test=psxsym.probes(body,f)
        checks.append(dict(index=i,name=f['name'],overlay=ov,sym=hex8(f['address']),disc=hex8(a),disc_end=hex8(b),start_shift=a-f['address'],end_shift=s,**test))
        calls=[]; refs=[]; literals=[]; constants=[]; offsets=[]
        hi={}
        for va,sz,op,args in md.disasm_lite(body,a):
            w=struct.unpack_from('<I',body,va-a)[0]
            code=w>>26; rs=w>>21&31; rt=w>>16&31; rd=w>>11&31
            u=w&65535; n=u-65536 if u>=32768 else u
            if op in ('jal','j') and (op=='jal' or not a<=int(args,0)<b):
                calls.append([hex8(va),hex8(int(args,0))])
            if code in (9,13) or code in range(32,47):
                if rs==28 or (rs in hi and va-hi[rs][1]<=96):
                    v=(0x800b7bb4 if rs==28 else hi[rs][0])+(u if code==13 else n)
                    if 0x80010000<=v<=0x80200000:
                        refs.append([hex8(va),hex8(v),op])
                        lit=st[ov].get(v) or st[0].get(v)
                        if lit:literals.append([hex8(va),lit])
                    elif code in (9,13): constants.append(v&0xffffffff)
                elif code in (9,13) and rs==0:constants.append(n&0xffffffff if code==9 else u)
                elif code>=32 and rs!=29 and 0<=n<2048:offsets.append(n)
            if code in (10,11,12,14): constants.append(u)
            if code==0 and w:hi.pop(rd,None)
            if code in range(8,16) or code in range(32,40):hi.pop(rt,None)
            if code==15:
                hi[rt]=(u<<16,va)
                if u<0x8000:constants.append(u<<16)
        features.append(dict(index=i,name=f['name'],calls=calls,refs=refs,strings=literals,constants=sorted(set(constants)),offsets=sorted(set(offsets))))
    targets=c.Counter(t for f in features for _,t in f['calls'])
    for r in checks:r['target_sites']=targets[r['disc']]
    rows('anchors.csv',checks)
    write('ps1_features.json',features)
    print('probes',c.Counter((r['jr_ra'],r['frame_ok'],r['saves_ok']) for r in checks))
    print('exceptions',[(r['index'],r['name']) for r in checks if False in (r['jr_ra'],r['frame_ok'],r['saves_ok'])])
def pc_code(md,code,a,spans):
    for start,end in spans:
        yield from md(code[start-a:end-a],start)
def pc():
    img=pe.load('mdkd3d')
    C=J(Path('config/functions.json'))
    assert C['sha256']==hashlib.sha256(img.data).hexdigest()
    md=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_32);md.skipdata=True
    sites=img.reloc_sites()
    raw=img.section_bytes('DGROUP')
    st={}
    for t in sites:
        v=img.u32_va(t)
        if 0x490000<=v<0x490000+len(raw):
            m=re.match(rb'([\x20-\x7e\t\r\n]{3,})\0',raw[v-0x490000:v-0x490000+512])
            if m:st[v]=m[1].decode()
    features={}
    spans=c.defaultdict(list)
    for r in C['spans']:
        if r['kind']=='function':spans[r['owner']].append((int(r['va'],16),int(r['end'],16)))
    for f in C['functions']:
        if f['kind']!='function': continue
        a=int(f['va'],16);b=int(f['code_end'],16)
        calls=[];refs=[];literals=[];constants=[];offs=[];paths=[]
        code=img.read_va(a,b-a)
        hist=[]
        for va,sz,op,args in pc_code(md.disasm_lite,code,a,spans[f['va']]):
            if op in ('call','jmp') and args.startswith('0x'):
                v=int(args,0)
                if op=='call' or not a<=v<b:calls.append([hex8(va),hex8(v)])
            else:
                for t in range(va,va+sz-3):
                    if t in sites:
                        v=struct.unpack_from('<I',code,t-a)[0]
                        refs.append([hex8(va),hex8(v),op+' '+args])
                        if v in st:
                            literals.append([hex8(va),st[v]])
                            if 'mdksrc' in st[v].lower(): paths.append([hex8(va),st[v]])
                if not op.startswith('j'):
                    m=re.search(r'(?:, |^)(-?0x[0-9a-f]+)$',args)
                    if m and va+sz-4 not in sites: constants.append(int(m[1],0)&0xffffffff)
                    m=re.search(r'\[e[abcds][ix] \+ (0x[0-9a-f]+)\]',args)
                    if m and int(m[1],16)<2048:offs.append(int(m[1],16))
            hist.append([va,op,args])
        windows=[]
        for site,path in paths:
            i=next(i for i,v in enumerate(hist) if v[0]==int(site,16))
            windows.append([site,path,[hex8(v)+' '+op+' '+args for v,op,args in hist[max(i-6,0):i+8]]])
        features[f['va']]=dict(size=f['size'],calls=calls,refs=refs,strings=literals,constants=sorted(set(constants)),offsets=sorted(set(offs)),paths=windows)
    write('pc_features.json',features)
    print('functions',len(features),'path sites',sum(len(f['paths']) for f in features.values()))
if __name__=='__main__':
    psx();pc()
