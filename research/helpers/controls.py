"""Narrow scheduling controls, ranked in duplicate functions, checked separately with try.py."""
from apply_lanes import *
import itertools
def render(body):
    yield 'baseline',body
    for where in ('    union {','    Point3D eye =','    Point3D point;','    Point3D2D projected','    TexUV uv[','    float cosine','    matdef **saved','    float radius;','    matdef *test_material;','\n    if (escape_key)'):
        s=body.replace('int i, color, row;','int color, row;')
        s=one(s,where,'    int i;\n'+where)
        yield 'declare i before '+where.strip(),s
    for decl in ['int row, color, i;','int i, row, color;','int color, i, row;','int row, i, color;']:
        yield decl,one(body,'int i, color, row;',decl)
    for (where,step,before) in itertools.product(('    Point3D point;','    int i,','    matdef *test_material;'),('++cursor','cursor++','cursor += 1'),(True,False)):
        s=one(body,where,'    Point3D2D *cursor;\n'+where)
        s=one(s,'    set_test_camera(&eye, &scratch.target);',('    cursor = projected;\n' if before else '')+'    set_test_camera(&eye, &scratch.target);'+('' if before else '\n    cursor = projected;'))
        s=one(s,'&projected[i]);','cursor);')
        s=one(s,'i < 512; ++i)','i < 512; ++i, '+step+')')
        yield f'cursor at {where.strip()}, {step}, before {before}',s
    for decl,where in itertools.product(('int angle;','int angle = 0;'),('    Point3D point;','    int i,','    matdef *test_material;')):
        s=one(body,where,'    '+decl+'\n'+where)
        s=one(s,'i * 10 + test_angle','angle + test_angle')
        s=one(s,'i < 512; ++i)','i < 512; ++i, angle += 10)')
        if '=' not in decl:s=one(s,'for (i = 0; i < 512;', 'for (angle = i = 0; i < 512;')
        yield f'angle after {where.strip()}, {decl}',s
    for scope in ('counter','radius','both'):
        s=body;decl=''
        if scope!='radius':
            s=one(s,'int i, color, row;','int color, row;')
            decl+='        int i;\n'
        if scope!='counter':
            s=one(s,'    float radius;\n','')
            s=one(s,'        sincos_deg(i * 10','        float radius;\n        sincos_deg(i * 10')
        s=one(s,'    for (i = 0; i < 512;', '    {\n'+decl+'    for (i = 0; i < 512;')
        s=one(s,'    saved_materials =','    }\n    saved_materials =')
        yield 'narrow scope '+scope,s
def muse(body):
    # Work with units that may move without moving an update across the read it depends on.
    yield 'baseline',body
    a,b=body.split('    damp_loc.pos = alien->pos;')
    b='    damp_loc.pos = alien->pos;'+b
    pre,tail=b.split('    last_pos.x -= 10;')
    src=pre.splitlines(True)
    groups=dict(player=''.join(src[:3]),anim=''.join(src[3:5]),tracking=src[5],stage=src[6],view=''.join(src[7:]))
    for perm in itertools.permutations(('anim','tracking','stage','view')):
        for mode in ('separate','chain','alias'):
            order=perm
            g=groups.copy()
            if mode=='chain':g['anim']='    damp_anim = damp_animlast = 100;\n'
            if mode=='alias':
                g['tracking']='    camera_alien = alien;\n'
                g['player']=g['player'].replace('alien->','camera_alien->')
                order=('tracking','player')+tuple(t for t in order if t!='tracking')
            else:order=('player',)+order
            s=a+''.join(g[t] for t in order)+'    last_pos.x -= 10;'+tail
            yield mode+' '+' '.join(order),s
def evaluate(stem,name,a,gen):
    d,src,tu,_=paths(stem)
    s=src.read_text()
    i=s.rindex('void '+name+'(')
    j=s.index('\n}',i)+2
    orig=s[i:j]
    ls={}
    for why,body in gen(orig):ls.setdefault(body,why)
    # Large functions are compiled in small batches to avoid WCC's segment limits.
    rows=[];best=None
    for base in range(0,len(ls),12):
        batch=list(ls.items())[base:base+12]
        text=s+'\n'+''.join(body.replace('void '+name+'(',f'void variant{n}(')+'\n\n' for n,(body,why) in enumerate(batch))
        src=copy(stem,'sched',text);obj=src.with_suffix('.obj')
        rc,log=cc.compile_one(src,obj,as_name=tu[4:])
        if rc:raise RuntimeError(log)
        mod=compare.object_module(obj)
        pubs=sorted((o,n[:-1],seg)for n,seg,o,_ in mod.publics if seg and compare.code(mod.segments[seg]))
        for ix,(o,n,si) in enumerate(pubs):
            if not n.startswith('variant'):continue
            body,why=batch[int(n[7:])]
            e=pubs[ix+1][0] if ix+1<len(pubs) else mod.segments[si].size
            code=bytes(mod.segments[si].data[o:e])
            raw=img.read_va(a,inventory[a]['size'])
            # Both sets of field positions are required. No fabricated targets.
            cand={f.off-o for f in mod.fixups if f.seg==si and o<=f.off<e}
            fields={v-a for v in img.reloc_sites() if a<=v<a+len(raw)}
            fields.update(v-a+1 for v,l,m,o2 in decode(raw,a) if m=='call' and l==5 and raw[v-a]==0xe8)
            outside={k+t for k in fields for t in range(4)}
            delta=[i for i,(x,y) in enumerate(zip(code,raw)) if i not in outside and x!=y]
            row=dict(stem=stem,trial=why,bytes=len(code),oracle=len(raw),different_fields=len(fields^cand),
                     different_nonfields=len(delta),first=hex(delta[0]) if delta else '',digest=hashlib.sha256(code).hexdigest())
            rows.append(row)
            score=(len(fields^cand),len(delta),abs(len(code)-len(raw)))
            if best is None or score<best[0]:best=(score,why,body)
    print(stem,len(rows),rows[0],best[:2],flush=True)
    csvwrite(R/(stem+'_controls.csv'),rows)
    if best[1]!='baseline':
        copy(stem,'verify',s[:i]+best[2]+s[j:])
        replay(stem,'verify')
if __name__=='__main__':
    evaluate('optd3d','render_d3d_test',0x476afc,render)
    evaluate('muse5','muse5_plane',0x4779e0,muse)
