"""Trace controls, replay each home sort, inspect the synthetic machine code."""
from lanes import *
from trace import observe
from predict import evaluate
def measure(source,label,rel):
    dest=B/('m_'+label)
    t=observe(source,dest,rel)
    path=dest/'trace.json'
    path.write_text(json.dumps(t))
    rows=evaluate(path)
    print(label,len(t['publics']),len(rows),sum(len(row['errors']) for row in rows))
    for row,r in zip(rows,t['passes']):
        row.update(label=label,rough_counts=[len(a) for a in r['rough']],intervals=r['intervals'],
                   dropped=[n for n,b in r['single'].items() if not b],
                   sequence=[n['id'] for n in r['sorted'] if n['usage']&128 and not n['flags']&2])
    md=capstone.Cs(3,4)
    mod=compare.object_module(dest/'plain.obj')
    buf=bytes(mod.segments[1].data)
    assert len(rows)==len(t['publics'])
    for row,(off,n) in zip(rows,t['publics']):
        ins=list(md.disasm(buf[off:off+40],0))
        if len(ins)<3 or ins[0].op_str!='ebp' or ins[1].op_str!='ebp, esp':continue
        i=2
        while i<len(ins) and ins[i].mnemonic=='push' and ins[i].op_str in ('eax','ebx','ecx','edx','edi','esi'):
            i+=1
        row['push_bytes']=(i-2)*4
        row['sub_esp']=int(ins[i].op_str[5:],0) if ins[i].mnemonic=='sub' and ins[i].op_str.startswith('esp, ') else 0
    if label=='probes':
        data=buf
        for i,((off,name),row,r) in enumerate(zip(t['publics'],rows,t['passes'])):
            end=t['publics'][i+1][0] if i+1<len(rows) else len(data)
            row['code']=[(x.mnemonic+' '+x.op_str).strip() for x in md.disasm(data[off:end],0)]
            row['rough']=[{n['id']:n['savings'] for n in l if n['savings'] is not None} for l in r['rough']]
            row['masters']=[{k:n[k] for k in ('id','type','size','flags','usage','block')} for n in r['before'] if not n['flags']&2]
    return rows

if __name__=='__main__':
    rows=measure(R/'probes.c','probes','probes.c')
    for s in lanes:
        for v in [s]+(['stack'] if s=='strikean' else [])+[s+'.final']:
            src=B/s/(v+'.c')
            if src.exists():rows.extend(measure(src,v,'main/'+s+'.c'))
    (R/'measurements.json').write_text(json.dumps(rows,indent=1))
    print('Rough sorts / correct',sum(r['rough_sorts'] for r in rows),sum(r['rough_correct'] for r in rows))
    print('Observed prologue matches',sum(r['frame']==r.get('sub_esp') for r in rows))
    print('passes, sorts correct, frames correct, homes, location errors')
    print(len(rows),sum(r['order_ok'] for r in rows),sum(r['observed_frame']==r['frame'] for r in rows),sum(r['homes'] for r in rows),sum(len(r['errors']) for r in rows))

    assert all(r['rough_sorts']==r['rough_correct'] and r['order_ok'] and not r['errors']
               and r['observed_frame']==r['frame']==r['sub_esp'] for r in rows)
