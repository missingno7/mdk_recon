"""Deterministic mixed TUs. No compiler outputs are used to make predictions."""
import random, string, collections, struct
from probe import *
from layout_model import *

def generate(seed, pack):
    r=random.Random(seed)
    src, events = [], []
    def add(s, **d):
        src.append(s)
        events.append(d)
    def variable(n,kind,local=False,static=False):
        ty,sz,al=r.choice([('char',1,1),('short',2,2),('int',4,4),
            ('double',8,8),('float',4,4),('char *',4,4),('struct X',5 if pack else 8,1 if pack else 4)])
        count=r.choice([1,1,1,2,3,5,6,7,9,13,16])
        init='={0}' if kind in ('data','const') else ''
        qual=('static ' if local or static else '')+('const ' if kind in ('const','zero_const') else '')
        if ty=='char *' and 'const' in qual:
            ty='int'
        decl=ty+' '+n+('['+str(count)+']' if count>1 else '')
        if not (local or static) and r.random()<0.25:
            add('extern '+qual+decl+';',name=n,kind='extern')
            add('int dummy'+n+'(int par);',kind='skip')
        add(qual+decl+init+';',name=n,size=sz*count,align=al,kind=kind,local=local)
    src.append('struct X { char c; int i; };')
    add('extern void sink(void *);',kind='skip')
    # Early declarations exercise first-declaration identity across multiple groups.
    for i in range(6):
        add('extern int pre%d;'%i,kind='extern',name='pre%d'%i)
    for i in range(r.randint(42,112)):
        n='s'+str(i)+'_'+''.join(r.choices(string.ascii_letters,k=r.randint(0,22)))
        op=r.randrange(16)
        if op==0:
            add('extern int '+n+';',kind='extern',name=n)
        elif op==1:
            add('typedef int '+n+';',kind='skip')
        elif op==2:
            val='str'+str(r.randrange(20))+'x'*r.randrange(3)
            add('char *'+n+'="'+val+'";',kind='data',name=n,size=4)
            events.append(dict(kind='string',name=val,init=True))
        elif op==3:
            add('void '+n+'(void){',kind='skip',count=2)
            loc=[]
            for j in range(r.randint(2,7)):
                v=n+'l'+str(j)
                variable(v,r.choice(['bss','bss','data']),True)
                loc.append(v)
            for v in loc:
                src.append('sink(&'+v+');')
            for j in range(r.randrange(4)):
                val='str'+str(r.randrange(20))
                add('sink("'+val+'");',kind='string',name=val)
            src.append('}')
        elif op==4:
            ty,size,suf=r.choice([('double',8,''),('float',4,'f')])
            add(ty+' '+n+'('+ty+' x){return x*2.7'+suf+';}',kind='skip',count=3,bss_align=size)
            events.append(dict(kind='fp',size=size,name=n+'fp'))
        else:
            variable(n,r.choice(['bss']*6+['data']*3+['zero_const','const']),static=bool(r.randrange(2)))
        if i in range(30,36):
            add('int pre%d;'%(i-30),name='pre%d'%(i-30),size=4)
    return '\n'.join(src),events

def check(src, events, pack):
    predicted=layout(events)
    aligns=segment_alignments(events,predicted)
    m=cc(src,['-zp1'] if pack else [])
    segs={s.name:s for s in m.segments[1:]}
    public={n[1:]:(m.segments[i].name,o) for n,i,o,_ in m.publics if n.startswith('_')}
    local=collections.defaultdict(list)
    for f in m.fixups:
        t=m.target_name(f)
        if t in ('seg:_DATA','seg:_BSS') and f.seg==1:
            local[t[4:]].append(int.from_bytes(m.segments[1].data[f.off:f.off+4],'little')+f.disp)
    errors=[]
    totals=collections.Counter()
    for seg,items in predicted.items():
        s=segs.get(seg)
        actual_size=s.size if s else 0
        if s and {3:16,5:4}.get(s.align)!=aligns[seg]:
            errors.append([seg,'segment_alignment',aligns[seg],s.align])
        if seg!='_TEXT' and extent(items)!=actual_size:
            errors.append([seg,'extent',extent(items),actual_size])
        for d in items:
            n,o=d['name'],d['offset']
            if seg=='CONST':
                expected=n.encode()+b'\0' if d['kind']=='string' else struct.pack('<f' if d['size']==4 else '<d',2.7)
                actual=bytes(s.data[o:o+len(expected)])
                good=expected==actual
                why=actual.hex()
            elif d.get('local'):
                why=local[seg].pop(0) if local[seg] else None
                good=why==o
            else:
                why=public.pop(n,None)
                good=why==(seg,o)
            cat=seg+('.local' if d.get('local') else '')
            totals[cat]+=1
            if not good:
                errors.append([cat,n,o,why])
        if local[seg]:
            errors.append([seg,'extra local addresses',local[seg]])
    if public:
        errors.append(['extra publics',public])
    return totals,errors

def main(count):
    summary={}
    for pack in (False,True):
        totals=collections.Counter()
        bad={}
        failed=collections.Counter()
        for i in range(count):
            seed=110000+i
            src,events=generate(seed,pack)
            counts,errors=check(src,events,pack)
            totals.update(counts)
            if errors:
                bad[seed]=errors
                failed.update(e[0] for e in errors)
                if len(bad)==1:
                    (WORK/('failure%d.c'%pack)).write_text(src)
        summary['zp1' if pack else 'base']=dict(first_seed=110000,tus=count,exact=count-len(bad),
            items=totals,errors=failed,counterexamples=bad)
        print(pack,count-len(bad),totals,failed,str(next(iter(bad.values()),''))[:360])
    save('accuracy.json',summary)

if __name__=='__main__':
    main(int(sys.argv[1]) if len(sys.argv)>1 else 120)

