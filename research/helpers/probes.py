"""Build isolated C controls. The generated definitions also feed the full lane tests."""
from census import *
import compare
spec={
    'cross':('const Point3D *a','const Point3D *b','Point3D *out'),
    'dot':('const Point3D *a','const Point3D *b','float *out'),
    'planedist':('const Point3D *a','const Plane3D *b','float *out'),
    'vecmult34':('const float *m','const Point3D *a','Point3D *out'),
    'vecmult34_nt':('const float *m','const Point3D *a','Point3D *out')}
forms=['direct','rows','columns','products','wide','extended','pairs','staged','reverse','reg','partial','pairwide','cascade','finish','cascade64']
linkages=['macro','static __inline','__inline','ordinary']
def body(k,form):
    # 'wide' promotes both inputs to double before multiplication. 'extended'
    # stores float products in doubles. 'pairs' groups finished expressions.
    typ='double' if form in ('wide','extended','pairwide','cascade64') else ('register float' if form=='reg' else 'float')
    def mul(a,b):return ('(double)' if form=='wide' else '')+a+' * '+b
    axes='xyz'
    lines=[]
    def decl(terms):
        lines.append(typ+' '+', '.join(terms)+';')
    def sets(dst,src,op='='):
        for d,s in zip(dst,src,strict=True):lines.append(f'{d} {op} {s};')
    xyz=list(axes)
    out=['out->'+i for i in axes]
    if k=='cross':
        pos=[mul('a->'+x,'b->'+y) for x,y in zip('yzx','zxy')]
        neg=[mul('a->'+x,'b->'+y) for x,y in zip('zxy','yzx')]
        if form=='direct':sets(out,[x+' - '+y for x,y in zip(pos,neg)])
        elif form=='rows':
            decl(xyz)
            sets(xyz,[x+' - '+y for x,y in zip(pos,neg)])
            sets(out,xyz)
        elif form=='columns':
            decl(xyz)
            sets(xyz,pos)
            sets(xyz,neg,'-=')
            sets(out,xyz)
        else:
            p,q=['yz','zx','xy'],['zy','xz','yx']
            decl(p);decl(q)
            if form in ('staged','reg','pairwide'):decl(xyz)
            sets(p,pos);sets(q,neg)
            if form in ('staged','reg','pairwide'):
                sets(xyz,[x+' - '+y for x,y in zip(p,q)])
                sets(out,xyz)
            elif form in ('reverse','pairs','partial'):
                sets(p,q,'-=')
                sets(out,p)
            else:sets(out,[x+' - '+y for x,y in zip(p,q)])
    elif k in ('dot','planedist'):
        plane=k=='planedist'
        t=[mul('a->'+x,'b->'+y) for x,y in zip(axes,'ABC' if plane else axes)]
        if form not in ('direct','rows'):
            decl(xyz);sets(xyz,t)
            t=xyz
        x,y,z=t
        if not plane:
            expr=f'({y} + {x}) + {z}' if form in ('reg','staged','reverse','pairwide') else f'({x} + {y}) + {z}'
            if form=='partial':expr=f'{z} + ({y} + {x})'
        elif form=='direct':expr=f'(({x} + {y}) + {z}) + b->D'
        elif form=='pairs':
            lines.insert(1,typ+' xz, yd;')
            sets(['yd','xz'],['y + b->D','x + z'])
            expr='xz + yd'
        elif form in ('columns','reg','reverse','pairwide'):expr=f'({z} + {x}) + ({y} + b->D)'
        elif form=='partial':expr=f'({y} + b->D) + ({z} + {x})'
        else:expr=f'({x} + {z}) + ({y} + b->D)'
        sets(['*out'],[expr])
    else:
        trans=k=='vecmult34'
        cols=[[mul('a->'+x,'m['+str(4*i+j)+']') for i in range(3)] for j,x in enumerate(axes)]
        last=['m['+str(4*i+3)+']' for i in range(3)]
        if form in ('direct','rows'):
            sums=[' + '.join(row) for row in zip(*(cols+([last] if trans else [])))]
            if form=='rows':decl(xyz);sets(xyz,sums);sums=xyz
            sets(out,sums)
        elif form in ('cascade','cascade64','finish'):
            xx,yy,zz,acc,res=[[x+str(i) for i in range(3)] for x in ('x','y','z','xy','xyz')]
            for col in (xx,yy,zz,acc,res):decl(col)
            if trans and form!='finish':decl(xyz)
            sets(xx,cols[0]);sets(yy,cols[1])
            sets(acc,[y+' + '+x for x,y in zip(xx,yy)])
            sets(zz,cols[2]);sets(res,[z+' + '+p for z,p in zip(zz,acc)])
            if trans:
                sums=[p+' + '+q for p,q in zip(res,last)]
                if form!='finish':
                    sets(xyz,sums);sums=xyz
                for i in (0,2,1):sets([out[i]],[sums[i]])
            else:sets(out,res)
        elif form in ('staged','reg','reverse','partial','pairwide'):
            xx,yy,zz=[[x+str(i) for i in range(3)] for x in axes]
            decl(xx);decl(yy);decl(zz)
            if form!='partial':decl(xyz)
            sets(xx,cols[0]);sets(yy,cols[1])
            if form=='partial':
                xyz=xx
                sets(xyz,yy,'+=')
            else:
                sets(xyz,[x+' + '+y for x,y in zip(yy,xx) if form=='reverse'] or
                         [x+' + '+y for x,y in zip(xx,yy)])
            sets(zz,cols[2])
            if trans:
                sets(xyz,zz,'+=')
                for i in (0,2,1):sets([out[i]],[xyz[i]+' + '+last[i]])
            else:sets(out,[x+' + '+y for x,y in zip(xyz,zz)])
        else:
            if form!='columns':
                n=[[x+str(i) for i in range(3)] for x in axes]
                for col in n:decl(col)
                if form!='pairs':decl(xyz)
                for col,terms in zip(n,cols):sets(col,terms)
                cols=n
                if form=='pairs':
                    sets(n[0],n[1],'+=')
                    sets(n[0],n[2],'+=')
                    xyz=n[0]
                else:
                    sets(xyz,[x+' + '+y for x,y in zip(n[0],n[1])])
                    sets(xyz,n[2],'+=')
            else:
                decl(xyz)
                sets(xyz,cols[0]);sets(xyz,cols[1],'+=');sets(xyz,cols[2],'+=')
            if trans:sets(xyz,last,'+=')
            sets(out if form=='direct' or not trans else [out[i] for i in (0,2,1)],
                 xyz if not trans else [xyz[i] for i in (0,2,1)])
    return lines
def definition(k,form,link):
    lines=body(k,form)
    if link=='macro':
        args=[v[-1] if not v.endswith('out') else 'out' for v in spec[k]]
        # Do not let a macro formal capture a caller's variable or a struct member.
        names={v:'mat_'+v for line in lines if line.startswith(('float ','double ','register '))
               for v in re.findall(r'\w+',line)[1:] if v!='float'}
        def change(m):
            token=m[0]
            if token in args:return '('+token.upper()+'_PTR)'
            return names.get(token,token)
        mod=[re.sub(r'(?<!->)\b\w+\b',change,line) for line in lines]
        head='#define MAT_'+k+'('+', '.join(v.upper()+'_PTR' for v in args)+') {'
        return ' \\\n'.join([head]+['    '+l for l in mod])+ ' \\\n}\n'
    return ('' if link=='ordinary' else link+' ')+'void MAT_'+k+'('+', '.join(spec[k])+')\n{\n'+''.join('    '+l+'\n' for l in lines)+'}\n'
def synth(k,f,link):
    args='m, a, dst' if k.startswith('vec') else 'a, b, dst'
    x=('mat, &lhs, &res' if k.startswith('vec') else '&lhs, '+('&pln' if k=='planedist' else '&rhs')+', '+('&res' if k=='cross' else '&result'))
    return definition(k,f,link)+'\nvoid wrap_'+k+'('+', '.join(spec[k]).replace('*out','*dst')+')\n{\n    MAT_'+k+'('+args+');\n}\n\nvoid globals_'+k+'(void)\n{\n    MAT_'+k+'('+x+');\n}\n\n'
preamble='''typedef struct { float x, y, z; } Point3D;
typedef struct { float A, B, C, D; } Plane3D;
extern Point3D lhs, rhs, res;
extern Plane3D pln;
extern float mat[12], result;

'''
def probe():
    rows=[]; od=B/'probes';od.mkdir(parents=True,exist_ok=True)
    for i,link in enumerate(linkages):
        for f in forms:
            p=od/f'p{i}{f}.c'
            p.write_text(preamble+''.join(synth(k,f,link) for k in spec))
            obj=p.with_suffix('.obj')
            rc,log=cc.compile_one(p,obj,as_name='share/math.c')
            if rc:raise RuntimeError(log)
            mod=compare.object_module(obj)
            pubs=sorted((o,n[:-1],seg) for n,seg,o,_ in mod.publics if seg and compare.code(mod.segments[seg]))
            for ix,(o,n,si) in enumerate(pubs):
                seg=mod.segments[si]
                e=pubs[ix+1][0] if ix+1<len(pubs) else seg.size
                code=bytes(seg.data[o:e]); dis=decode(code,o)
                caller,k=n.split('_',1)
                a,sz=seeds[k]
                raw=img.read_va(a,sz)
                oracle=decode(raw,a)
                fp=[t for t in dis if t[2].startswith('f')]
                prefix=0
                for t,u in zip(fp,oracle):
                    if t[2:]!=u[2:]:break
                    prefix+=1
                rows.append(dict(source=p.name,sha=sha256_file(p),kernel=k,linkage=link,form=f,function=caller,
                    extent=e-o,calls=sum(t[2]=='call' for t in dis),fp=len(fp),fp_prefix=prefix,
                    exact=raw in code,shape_match=shape(oracle) in shape(fp),
                    deep5=any(t[3]=='st(5)' for t in fp),code_hash=hashlib.sha256(code).hexdigest(),
                    instructions=ins(dis)))
    csvwrite(R/'probes.csv',rows)
    for k in spec:
        best=max((r for r in rows if r['kernel']==k),key=lambda r:r['fp_prefix'])
        print(k,best['fp_prefix'],best['linkage'],best['form'],best['function'],best['instructions'][:440])
    print('exact',sum(r['exact'] for r in rows),'deep',sum(r['deep5'] for r in rows))
    print(Counter((r['linkage'],r['function'],r['calls']) for r in rows))
if __name__=='__main__':probe()
