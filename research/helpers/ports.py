"""Use port data and cooked demo images without modifying or executing them."""
from census import *
def ps1():
    p=Path('extracted/ps1')
    assert sha256_file(p/'MAIN.SYM')==load_json('research/ps1/summary.json')['sha256']
    assert sha256_file(p/'SCPS_100.52')=='a7355b4563998c188cc2070877dbfc57869cc1d83faf942975c68a2ad543b844'
    assert sha256_file(p/'wad/overlay.bin')==next(x['sha256'] for x in load_json('research/ps1/wad.json') if x['name']=='overlay.bin')
    syms=load_json('research/ps1/symbols.json')
    funcs=load_json('research/ps1/functions.json')
    maptext=(p/'TEST.MAP').read_text(encoding='latin-1')
    resident=(p/'SCPS_100.52').read_bytes()[2048:]
    ov=(p/'wad/overlay.bin').read_bytes()
    base=load_json('research/ps1/overlays.json')['definitions'][0]['base']
    mips=cs.Cs(cs.CS_ARCH_MIPS,cs.CS_MODE_MIPS32|cs.CS_MODE_LITTLE_ENDIAN)
    rows=[]; calls=[]
    for k in seeds:
        r,=[s for s in syms if s['name'].split('__')[0]=='inasm_MAT_'+k]
        sym=r['value']
        start=sym+(88 if k=='cross' else 124)
        end=start+392 if k=='cross' else min(t['value'] for t in syms if t['value']>sym)+124
        buf=resident[start-0x80010000:end-0x80010000]
        assert buf[-8:-4]==struct.pack('<I',0x03e00008)
        seq=list(mips.disasm_lite(buf,start))
        assert len(seq)*4==len(buf)
        aliases=' '.join(s['name'] for s in syms if s['value']==sym and s['kind']==2)
        test=re.search(r'(?im)^\s*([0-9a-f]{8})\s+'+re.escape(r['name'])+r'\s*$',maptext)[1]
        counts=[]
        for area,block,org in [('resident',resident,0x80010000),('overlay7',ov,base)]:
            n=0
            for i,(word,) in enumerate(struct.iter_unpack('<I',block)):
                if word>>26!=3 or ((word&0x3ffffff)<<2)+0x80000000!=start:continue
                owner=''
                if area=='overlay7':
                    owner=next((x['name'] for x in funcs if x['overlay']==7 and x['address']<=org+4*i<x['end']),'')
                calls.append(dict(kernel=k,target=va(start),region=area,offset=va(4*i),owner_by_SYM_relative=owner))
                n+=1
            counts.append(n)
        rows.append(dict(kernel=k,name=r['name'],names=aliases,sym_va=va(sym),test_map=test,disc_proposed=va(start),
                         span=len(buf),jal_word_resident=counts[0],jal_word_overlay7=counts[1],instructions=ins(seq)))
        print(k,counts,[c['owner_by_SYM_relative'].split('__')[0] for c in calls if c['kernel']==k and c['region']=='overlay7'])
    csvwrite(R/'ps1_symbols.csv',rows)
    csvwrite(R/'ps1_jal.csv',calls)
    selected=set(names[r['primary']] for r in table(R/'sites.csv'))|{'inasm_MAT_cross','xform_pnt','xform_pt3D2D','airstrike_anim','muse5_plane'}
    csvwrite(R/'ps1_functions.csv',[dict(va=va(r['address']),overlay=r['overlay'],file=r['source_file'],line=r['start_line'],
        size=r['size'],name=r['name'],returns=r['return_type'],params=', '.join(t['type']+' '+t['name']for t in r['params']))
        for r in funcs if r['name'].split('__')[0] in selected])
def mac():
    sys.path.insert(0,'research/mac')
    import pef
    _,_,_,code,_=pef.read_pef(pef.UPDATE)
    assert hashlib.sha256(code).hexdigest()==load_json('research/mac/pef.json')['update']['code_sha256']
    ppc=cs.Cs(cs.CS_ARCH_PPC,cs.CS_MODE_BIG_ENDIAN|cs.CS_MODE_32)
    funcs=table('research/mac/functions.csv')
    rows=[];calls=[]
    for k in seeds:
        if k.startswith('vec'):
            a,b=(0x6f66c,0x6f6dc) if k=='vecmult34' else (0x6f6dc,0x6f740)
            name=params='(unnamed)'
        else:
            r,=[r for r in funcs if r['name']=='inasm_MAT_'+k]
            a=int(r['addr'],16);b=a+int(r['size'])
            name,params=r['mangled'],r['params']
        seq=list(ppc.disasm_lite(code[a:b],a))
        assert seq[-1][2]=='blr'
        for i in range(0,len(code)-3,4):
            w=int.from_bytes(code[i:i+4],'big')
            if w&0xfc000003!=0x48000001:continue
            if (i+(w&0x3fffffc)-(0x4000000 if w&0x2000000 else 0))!=a:continue
            c=next((f['name'] for f in funcs if int(f['addr'],16)<=i<int(f['addr'],16)+int(f['size'])),'')
            calls.append(dict(kernel=k,target=va(a),bl=va(i),owner=c))
        ccnt=Counter(r['owner'] for r in calls if r['kernel']==k)
        print(k,ccnt)
        rows.append(dict(kernel=k,addr=va(a),end=va(b),name=name,params=params,bl_words=sum(ccnt.values()),instructions=ins(seq)))
    csvwrite(R/'mac.csv',rows)
    csvwrite(R/'mac_bl.csv',calls)
def demo():
    sys.path.insert(0,'research/demo')
    import images
    assert sha256_file(images.demo)==load_json('research/demo/executables.json')[images.demo.as_posix()]['sha256']
    base,code,*_=images.load(images.demo)
    assert not any(scan(code,base).values())
    frames=load_json('research/demo/MDKDEMO.frames.json')['frames']
    out=[];calls=[]
    for key,r in frames.items():
        a=int(key,16)
        seq=decode(code[a-base:a-base+r['span']],a)
        f=[j for j,t in enumerate(seq) if t[2].startswith('f')]
        q=''.join(dict(fmul='m',fld='l',fsubp='-',fsubrp='-',faddp='+',fstp='s',fadd='a').get(seq[j][2],'_') for j in f)
        for tag,pat in [('cross',r'(lmlm-s){3}'),('dot',r'lmlm\+lm\+s'),('distance_or_affine',r'lmlm\+lm\+(?:a|l\+)s')]:
            for hit in re.finditer(pat,q):
                sub=seq[f[hit.start()]:f[hit.end()-1]+1]
                out.append(dict(frame=va(a),site=va(sub[0][0]),family=tag,fp_pattern=hit[0],
                                calls_inside=sum(i[2]=='call' for i in sub),instructions=ins(sub)))
        for v,l,i,o in seq:
            if i=='call' and o in ['0x3b2a4','0x3b90c']:
                calls.append(dict(frame=va(a),call=va(v),target=o))
    csvwrite(R/'demo.csv',out)
    csvwrite(R/'demo_calls.csv',calls)
    print(Counter(r['family'] for r in out),Counter(r['target'] for r in calls))
if __name__=='__main__':ps1();mac();demo()
