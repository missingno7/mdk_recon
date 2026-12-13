import os,gate,symbols,object_data
st=symbols.ledger()
ctx=gate.context(st)
tu='src/main/tr_alcmd.c'
entry=st['tus'][tu]
for path in ('build/proof4','build/proof4/build/p4'):
    os.environ['MDK_SCRATCH']=path
    rows,stamp=gate.rebuild(gate.tu_path(tu),tu,entry['profile'],ctx,{},data_map={n:int(v,16) for n,v in entry.get('data_map',{}).items()})
    print(path, [k for k,v in stamp.items() if entry.get(k)!=v],len(gate.accepted(rows)))
    try:
        gate.check_records(tu,entry['data'],object_data.obligations(rows,entry['functions']),rows)
        gate.protect(entry['functions'],gate.accepted(rows),rows)
        print('pass')
    except ValueError as exc:print(str(exc)[:500])
