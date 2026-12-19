"""Trace only the lane compiler invocations. Check the first sort, late names and whole object independently."""
from trace3 import *
import cc,on,whatif
from source import ready
from birth import birth
from variants import variants
def evaluate(f,folder,rel,pub):
    data=trace.observe(f,folder,rel)
    idx=next(i for i,(_,n) in enumerate(data['publics']) if n==pub)
    assert data['profile']['flags']==cc.profile(on.NAME)['flags']
    return data['passes'][idx]
if __name__=='__main__':
    on.setup()
    # stackslots.trace explicitly asks for 'base'. Supply the proposed options only in this tracer.
    prof=cc.profile
    cc.profile=lambda name=None:prof(on.NAME if name=='base' else name)
    try:
        r=evaluate(ready,D/'ob','main/tr_damp.c',slots.PUB)
        events=birth(ready,'on')[slots.PUB]
        src=dict(variants())['divide']
        f=D/'two.c'
        f.write_text(src)
        q=evaluate(f,D/'ot','main/probe.c','test_')
        small=birth(f,'two','main/probe.c')['test_']
    finally:
        cc.profile=prof
    for name,p,sites in [('probe',q,small),('ready',r,events)]:
        print(name,summary(p))
        early,late=info(p)
        calls={i:pcs[1] for i,sz,phase,pcs in sites if not phase and len(pcs)>1}
        for j,k in enumerate(early):
            pc=calls.get(k['id'])
            if pc in ['0x7885b','0x789f9','0x87c2c']:
                print('rough',j,'t'+str(k['id']),pc,'size',k['size'],'savings',k['savings'],'flags',hex(k['flags']))
    (base,),_=observe('ps',full(ps))
    print('delta from PS1 with reciprocal in dx',diff(base,r))
    model=whatif.Model(r)
    got=slots.function_code(D/'ob/plain.obj')
    assert got==slots.original()
    role=whatif.roles(model,got)
    print('visible',len(role),'wrong',whatif.distance(model.after,role))
    assert len(role)==51 and not whatif.distance(model.after,role)
    print('local addresses',sum(1 for _,_,d in slots.dis(got) if d is not None and d!=-20))
    # Also rebuild outside the observer with the original options list plus one switch.
    rc,log=cc.compile_one(ready,D/'independent.obj',prof('base')['flags']+['-on'],'wc110','wcc386',as_name='main/tr_damp.c')
    assert not rc,log
    def sections(obj):
        mod=trace.compare.object_module(obj)
        return [(s.name,bytes(s.data)) for s in mod.segments if s],mod.publics,[(u.seg,u.off,mod.target_name(u),u.disp) for u in mod.fixups]
    assert sections(D/'independent.obj')==sections(D/'ob/observed.obj')
    print('independent section bytes, publics and fixup sites/targets agree')
