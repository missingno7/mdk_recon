"""Static wrapper checks, platform imports and shared data references."""
from ports import *
p=pe.PE(Path('assets/gog/ddraw.dll').read_bytes())
assert hashlib.sha256(p.data).hexdigest()=='1ef57053031a7fd58bbbc9ff44093728d90a0e73a0e2e95ffa36475c57de49a2'
base=0x18000000
def instructions(img,a,b):
    return {v:m+' '+o for v,n,m,o in ix.md.disasm_lite(img.read_va(a,b-a),a)}
enum=instructions(p,base+0x1ef40,base+0x1f40d)
formats=instructions(p,base+0x5d10,base+0x5e7c)
getcaps=instructions(p,base+0x4320,base+0x4480)
result=[]
for slot,body,role in [(0x181335b8,0x1ef40,'EnumDevices'),(0x18133050,0x5d10,'EnumTextureFormats'),(0x18133028,0x4320,'GetCaps')]:
    v=p.u32_va(slot)
    assert instructions(p,v,v+5)[v]=='jmp '+hex(base+body)
    result.append(dict(va=hx(slot),instruction='via '+hx(v)+' to '+hx(base+body),meaning=role))
for address,desc in [
 (0x1ef9c,'v1 size'),(0x1efa1,'hardware descriptor'),(0x1efac,'blend mask'),(0x1efd0,'triangle texture blend'),
 (0x1f0b0,'triangle shade'),(0x1f0bb,'triangle texture'),(0x1f0c6,'triangle filter'),(0x1f0ea,'render depth'),
 (0x1f3df,'first description after push'),(0x1f3e4,'hardware argument'),(0x1f3f4,'device callback'),
 (0x5d3b,'16 bits'),(0x5d76,'565 red'),(0x5d7e,'565 green'),(0x5d92,'callback'),(0x5dbb,'555 red'),(0x5dc3,'555 green'),(0x5dd7,'callback'),
 (0x5df4,'RGB and alpha'),(0x5e00,'1555 red'),(0x5e08,'1555 green'),(0x5e14,'1555 alpha'),(0x5e1c,'callback'),
 (0x5e39,'RGB and alpha'),(0x5e45,'4444 red'),(0x5e4d,'4444 green'),(0x5e5d,'4444 alpha'),(0x5e65,'callback'),
 (0x4464,'Device.GetCaps triangle texture field, different path')]:
    result.append(dict(va=hx(base+address),instruction=(enum|formats|getcaps)[base+address],meaning=desc))
for a,x in [(0x1efac,0x1fff),(0x1f0b0,0x15aaa),(0x1f0bb,13),(0x1f0c6,0x700073f)]:
    assert enum[a+base].endswith(hex(x))
write('wrapper.csv',result)
assert f.u32_va(0x492c98)==256 and f.u32_va(0x492c0c)==0x46ef70
assert len(set(spans))==24
for a in games:
    if stem(a) in ['main/control','main/keys','main/input','share/wininput','share/winkeys']:
        assert basis[a]=='masked' and tags(M[a])[0]=='IDENTICAL'
    if stem(a)=='share/winsound' and a in P:
        v=M[a]
        offs=absfields(f,v,E[v])+relfields(f,v,E[v])
        assert masked(f,v,E[v],offs)==masked(sw,P[a],P[a]+E[v]-v,offs)
# Count E8 targets in the pre-runtime region that are not in the role map.
unknown=[k for k,n in si.items() if k<0x47d1a0 and n==5 and sw.text[k-lo]==232 and
         lo<=dest(sw,k+1,1)<0x47d1a0 and dest(sw,k+1,1) not in ss]
assert not unknown
imports=[]
for b,img,tab in [('D',d,ds),('F',f,fs),('S',sw,ss)]:
    vv=sorted(tab)
    for i,v in enumerate(vv):
        if img==sw and v>=0x47d1a0:continue
        end=E[v] if b=='F' else v+D[v]['size'] if b=='D' else min(vv[i+1],0x47d1a0)
        rr=set()
        for j in sub(img.sites,v,end):
            addr=img.u32_va(j)
            if addr in img.iat:rr.add((j,img.iat[addr]))
        for j in range(v,end-4):
            if img.text[j-lo] in [232,233] and (q:=dest(img,j+1,1)) in img.thunk:rr.add((j,img.thunk[q]))
        for j,item in sorted(rr):
            imports.append(dict(build=b,site=hx(j),function=nkey(tab[v]),api=item))
write('platform.csv',imports)


sy=json.load(open('config/symbols.json'))['symbols']
state=[]
for n in '''screen video_left video_top previous_video_left previous_video_top render_target
primary_surface back_surface direct_draw direct_draw2 double_buffered direct_draw_palette
camera scope_origin scope_size scope_overlay sky_viewport sky_mode g_sky_pixels g_sky_height
backdrop_origin_x backdrop_origin_y backdrop_surfaces sky_material materials light_luts
glass_rgba_or_stream_alpha palette_effect palette_rgb palette_remap texture_palette brightness
scene_count main_batch current_batch renderer_options device_caps texture_formats texture_resident
texture_slots texture_waiting_list keys g_timing frame_count'''.split():
    va=num(sy[n]['va'])
    for a in games:
        for j in fields[a][0]:
            if d.u32_va(a+j)!=va:continue
            v=M.get(a)
            state.append(dict(symbol=n,d3d=hx(va),function=nm(a),tu=stem(a),site=hx(a+j),
                fx_operand=hx(f.u32_va(v+j)) if v in identity else '',
                sw_operand=hx(sw.u32_va(P[a]+j)) if basis.get(a)=='masked' else ''))
write('state.csv',state)
print(len(state),'base references,',len(imports),'API references')


assert nkey(ss[0x437fc4])=='sind'
assert [struct.unpack('<d',sw.read_va(a,8))[0] for a in [0x498fbc,0x498fcc,0x498fd4]]==[360,256,64]
assert struct.unpack('<f',sw.read_va(0x498fc4,4))[0]==4
assert sw.u32_va(0x46ea3a)==0x5414d8 and sw.u32_va(0x46ea41)==0x54e630
assert sw.u32_va(0x46da58)==0x54e62f and dest(sw,0x40c976,1)==0x46e940
for v in [0x470083,0x470454,0x4706c9,0x470ab5]:
    assert instructions(f,v,v+14)[v].endswith('0xfffffbfc')

assert not [v for v in sg if lo<=v<0x47d1a0 and v not in ss]
vlist=sorted(ss)
sites={num(q['site']) for q in edges if q['build']=='S'}
for k,n in si.items():
    if k>=0x47d1a0 or n!=5 or sw.text[k-lo]!=232:continue
    tgt=dest(sw,k+1,1)
    if lo<=tgt<0x47d1a0 and tgt!=vlist[bisect.bisect_right(vlist,k)-1]:assert k in sites
assert rows(out/'edges.csv')==edges
index={r['function']:r for r in rows(out/'ports.csv')}
assert len(index)==len(keys)
for b,tab,col in [('D',ds,'d3d'),('F',fs,'fx'),('S',ss,'sw')]:
    for v,k in tab.items():assert index[nkey(k)][col]==hx(v)
byrole={r['function']:r for r in rows(out/'boundary.csv')}
assert set(byrole)=={n for n,r in index.items() if r['side']!='core'}
assert all(r['fx_class']=='IDENTICAL' and r['sw_basis']=='masked' for n,r in index.items() if n not in byrole)
for n,r in byrole.items():
    assert all(r.values()) and r['arguments']!='?'
    assert r['builds']==''.join(b for b,col in zip('DFS',['d3d','fx','sw']) if index[n][col])
    for part in r['called from'].split(' | '):
        group,names=part.split(' ',1)
        for b in group:
            assert {e['caller'] for e in edges if e['build']==b and e['callee']==n}==(set(names.split(', ')) if names!='-' else set())
features=rows(out/'features.csv')
for r in features:
    assert all(r.values())
    for col,tab in [('d3d functions',ds),('3dfx functions',fs)]:
        for v in re.findall(r'\b004[0-9a-f]{5}\b',r[col]):assert num(v) in tab
assert len(features)==33 and len(byrole)==442 and len(state)==681 and len(imports)==229
print('Checked %d feature rows, %d roles, %d edges, %d inventory rows'%(len(features),len(byrole),len(edges),len(index)))

