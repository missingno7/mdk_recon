"""Factor the two source changes and the option. These diagnostics mask fixups, try.py resolves them."""
import local
local.route()
from source import D,slots,ps,near,full,make,body
import cc

def cases():
    direct=body(make())
    yield 'near',near
    yield 'shared',ps
    yield 'shared30',ps.replace('* 0.03333333333333333','/ 30.0')
    yield 'two',direct.replace('/ 30.0','* 0.03333333333333333')
    yield 'two30',direct

if __name__=='__main__':
    print('case flags size regions ebp bytes fdiv_offsets')
    for name,b in cases():
        src=D/(name+'.c')
        src.write_bytes(full(b))
        for opt in ('','-om','-on','-om -on'):
            obj=D/(name+opt.replace('-','').replace(' ','')+'.obj')
            rc,log=cc.compile_one(src,obj,cc.profile('base')['flags']+opt.split(),
                                  'wc110','wcc386',as_name='main/tr_damp.c')
            assert not rc,log
            code=slots.function_code(obj)
            m=slots.metrics(code)
            divs=[hex(i.address) for i in slots.MD.disasm(code,0) if 'div' in i.mnemonic]
            print(name,opt or 'base',m['size'],m['regions'],m['ebp'],m['bytes'],divs)

