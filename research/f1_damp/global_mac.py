"""Verify the sampled accesses and base setup in each recorded PowerPC edition."""
from pathlib import Path
import hashlib, csv, json, struct, re
from globals_test import HERE, D, dump
mac=Path('research/mac')
def records(f):
    with open(f,newline='') as fp:return list(csv.DictReader(fp))
def s16(w):return (w&65535)-65536 if w&0x8000 else w&65535
def check(build,info):
    prefix='cd_' if build=='cd' else ''
    data=Path(info['file']).read_bytes()
    assert hashlib.sha256(data).hexdigest()==info['sha256']
    fn=next(k for k in records(mac/(prefix+'functions.csv')) if k['name']=='DAMP_ControlSnowBoard')
    off=info['sections'][0]['offset']+int(fn['addr'],16)
    code=data[off:off+int(fn['size'])]
    def inst(pc):
        w=struct.unpack_from('>I',code,pc)[0]
        return w>>26,(w>>21)&31,(w>>16)&31,s16(w)
    reloc={int(j['data_offset'],16):int(j['addend'],16) for j in records(mac/(prefix+'relocations.csv')) if j['target']=='data'}
    refs=[]
    for r in records(HERE/'global_access.csv'):
        pc=int(r['mac_pc'][1:],16)
        m=re.fullmatch(r'r(\d+)([+-][0-9a-f]+)',r['mac_base'])
        ra=int(m[1])
        delta=int(m[2],16)
        op,reg,base,disp=inst(pc)
        assert base==ra and disp==delta and op in (32,36,48,52),(r,inst(pc))
        if ra==2:
            init='direct'
            target=info['toc']
            mode='r2 relative'
        else:
            origin={28:0x34,29:0x3c,30:0x40,31:0x44,3:0x28 if pc==0x30 else 0x58}[ra]
            op0,rd,rb,d=inst(origin)
            assert op0 in (14,32) and rd==ra and rb==2
            init=f'+{origin:04x}'
            slot=info['toc']+d
            target=slot if op0==14 else reloc[slot]
            mode='addi' if op0==14 else 'lwz'
        refs.append(dict(id=r['id'],expression=r['expression'],base_setup=init,op=mode,
                         data_base=f'{target:08x}',example=r['mac_pc'],access=r['mac_base'],
                         data_address=f'{target+delta:08x}'))
    print(build,fn['addr'],len(refs),'samples confirmed')
    return refs
if __name__=='__main__':
    pef=json.loads((mac/'pef.json').read_text())
    a=check('update',pef['update'])
    b=check('cd',pef['cd'])
    assert a==b
    dump(HERE/'global_mac.csv',a)
