"""Join the backend name-allocation return, optimizer decision and emitted code."""
from observe import *
import capstone
def sweep():
    table=[]
    for n in range(31,101):
        z=observe(Mul,n)
        vals=[int.from_bytes(bytes.fromhex(r['raw'])[16:20],'little') for r in z.rows]
        assert vals==[92,12,12,36]
        t=z.rows[2]
        assert t['temp']==t['alias'] and t['op']==z.rows[1]['op']
        assert t['check']==(t['low']==0)
        code=compare.object_module(z.out)
        row=dict(n=n,request=n+24,chunk=(n+31)&~3,temp=t['temp'],alias=t['alias'],low=t['low'],const=t['op'],
                 kind=t['real_type'],check=t['check'],changed=t.get('changed',False),other_low=z.rows[3]['low'],
                 size=next(o for name,_,o,_ in code.publics if name=='setup_all_ob_'),text=z.meta['text'],control=z.meta['omf_control'])
        table.append(row)
        if n in [36,37,40,41,42,43]:save(R/f'mul{n}.json',dict(meta=z.meta,events=z.rows))
    with (R/'scale.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,table[0]);w.writeheader();w.writerows(table)
    print('CheckMul taken at lengths', [a['n'] for a in table if a['check']])
def heap():
    observations={}
    for n in (40,41,42):
        z=observe(Heap,n)
        a=z.rows
        assert len(a)==785
        for r in a:r.update(offset=r['a']-a[0]['a'])
        t=a[76]
        assert (t['size'],t['caller'],t['path'])==(n+24,'0x3abb5',str(cwd(n)/setup))
        sig=lambda rows:sha(json.dumps([(r['caller'],r['size'],r['offset']) for r in rows]).encode())
        observations[n]=dict(meta=z.meta,count=len(a),prefix_hash=sig(a[:76]),prefix_n=76,first=a[0],
             around=a[75:78],offset_changes=[],before_alias=[(i,r) for i,r in enumerate(a) if (r['a']&0xffff)==(0x3400 if n==40 else 0x33fc)])
        if n==40:base=a
        assert [i for i,(l,r) in enumerate(zip(base,a)) if (l['size'],l['caller'])!=(r['size'],r['caller'])]==([] if n==40 else [76])
        delta=None
        for i,(l,r) in enumerate(zip(base,a)):
            x=r['offset']-l['offset']
            if x!=delta:
                delta=x
                observations[n]['offset_changes'].append([i,x])
        print(n,len(observations[n]['offset_changes']),observations[n]['before_alias'])
    save(R/'heap.json',observations)
def summary():
    m=capstone.Cs(3,4)
    result={}
    for n in (40,42):
        events=json.loads((B/f'reg{n}.json').read_text())
        result[n]=dict(first_sort=len(events['sort'][0]['before']),
           around_mul=[{k:v for k,v in row.items() if k in ('name','first','last','actual','savings','ir')} for row in events['reg'] if 1360<=row['first']<=1420],
           listing=[f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in m.disasm(text(compare.object_module(B/f'reg{n}.obj')),0x430cf0) if 0x430e35<=i.address<=0x430e88])
    save(R/'compare.json',result)
if __name__=='__main__':sweep();heap();summary()
