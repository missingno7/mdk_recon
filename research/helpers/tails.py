"""Can a different, source-natural final sum avoid the affine spills? Diagnostic only."""
from probes import *
import itertools
def results():
    d=B/'tails'
    d.mkdir(exist_ok=True,parents=True)
    prefix=''.join('    '+s+'\n' for s in body('vecmult34','cascade64')[:-6])
    cases={}
    for bits,op,store,last in itertools.product(('float','double'),('sum+t','t+sum','compound','direct'),('xyz','xzy'),('float','double')):
        if op in ('compound','direct') and bits!=last:continue
        s=prefix.replace('double',bits).replace(bits+' x, y, z;',last+' x, y, z;')
        vals=[]
        for i,k in enumerate('xyz'):
            x='xyz'+str(i);t=f'm[{3+4*i}]'
            if op=='compound':
                s+=f'    {x} += {t};\n';vals.append(x)
            elif op=='direct':vals.append(f'{t} + {x}')
            else:
                expr=f'{t} + {x}' if op=='t+sum' else f'{x} + {t}'
                s+=f'    {k} = {expr};\n';vals.append(k)
        if op in ('compound','direct'):s=s.replace(f'    {last} x, y, z;\n','')
        for k in store:s+=f"    out->{k} = {vals['xyz'.index(k)]};\n"
        cases[f'a{len(cases)}']=('vecmult34',bits,op,store,last,s)
    for bits,op,store,last in itertools.product(('float','double'),('difference','negated','direct'),('xyz','xzy'),('float','double')):
        if op=='direct' and bits!=last:continue
        s=''.join('    '+l+'\n' for l in body('cross','staged')[:-6]).replace('float',bits).replace(bits+' x, y, z;',last+' x, y, z;')
        vals=[]
        for k,p,q in zip('xyz',('yz','zx','xy'),('zy','xz','yx')):
            if op=='direct':vals.append(f'{p} - {q}')
            else:
                expr=f'{p} - {q}' if op=='difference' else f'{q} - {p}'
                s+=f'    {k} = {expr};\n';vals.append(k if op=='difference' else '-'+k)
        if op=='direct':s=s.replace(f'    {last} x, y, z;\n','')
        for k in store:s+=f"    out->{k} = {vals['xyz'.index(k)]};\n"
        cases[f'c{len(cases)}']=('cross',bits,op,store,last,s)
    src=d/'ends.c'
    src.write_text(preamble+''.join(f"void {name}("+', '.join(spec[v[0]])+')\n{\n'+v[-1]+'}\n\n' for name,v in cases.items()))
    obj=d/'ends.obj'
    rc,log=cc.compile_one(src,obj)
    if rc:raise RuntimeError(log)
    mod=compare.object_module(obj)
    pubs=sorted((o,n[:-1],seg) for n,seg,o,_ in mod.publics if seg and compare.code(mod.segments[seg]))
    rows=[]
    for ix,(o,n,si) in enumerate(pubs):
        seg=mod.segments[si]
        e=pubs[ix+1][0] if ix+1<len(pubs) else seg.size
        code=bytes(seg.data[o:e]); dis=decode(code,o)
        k,bits,op,store,last,s=cases[n]
        a,sz=seeds[k]
        raw=img.read_va(a,sz); expected=decode(raw,a)
        fp=[t for t in dis if t[2].startswith('f')]
        count=0
        for t,u in zip(fp,expected):
            if t[2:]!=u[2:]:break
            count+=1
        rows.append(dict(name=n,kernel=k,temps=bits,operation=op,order=store,final=last,extent=e-o,
                         exact=raw in code,fp_prefix=count,body=s,disassembly=ins(dis)))
    csvwrite(R/'tails.csv',rows)
    for k in ('cross','vecmult34'):
        r=max((r for r in rows if r['kernel']==k),key=lambda r:r['fp_prefix'])
        print(k,r['name'],r['fp_prefix'],r['operation'],r['temps'],r['final'],r['disassembly'][-450:])
if __name__=='__main__':results()
