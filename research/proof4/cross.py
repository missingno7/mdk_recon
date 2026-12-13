from index_pc import *
mac=rows('research/mac/pc_names.csv')
ps=rows('research/crosswalk/names.csv')+rows('research/crosswalk/globals.csv')
psfunc=read(Path('research/ps1/functions.json'))
psglob=read(Path('research/ps1/globals.json'))
tb=rows('research/mac/functions.csv')
matrix={r['va']:r for r in rows('research/evidence1/matrix.csv')}
graphs=rows('research/crosswalk/graph.csv')
globals_used=rows('research/crosswalk/global_refs.csv')
data=[]
for x,n in sorted(s.items()):
    v=hx(x)
    mc=[r for r in mac if r['pc_va']==v]
    pc=[r for r in ps if r['pc_va']==v]
    mnames={r['mac_name'] for r in mc}|{n}
    pnames={r['c_name'] for r in pc}|{n}
    mt=['+'+r['addr']+' '+r['mangled']+' '+r['params'] for r in tb if r['name'] in mnames and db[n]['kind']=='func']
    pt=[hx(r['address'])+' '+str(r.get('return_type'))+' '+r['name']+'('+', '.join(z['type']+' '+z['name'] for z in r['params'])+') '+r['source_file']+'#'+str(r['start_line']) for r in psfunc if r['name'].split('__')[0] in pnames and db[n]['kind']=='func']
    pt+=[hx(r['address'])+' '+r['type']+' '+r['name'] for r in psglob if r['name'] in pnames and db[n]['kind']=='data' and r.get('address')]
    g=[r['caller']+'->'+r['target']+' PC '+r['pc_sites']+' PS1 '+r['ps1_sites'] for r in graphs if v in (r['pc_caller'],r['pc_target'])]
    m=matrix.get(v,{})
    data.append(dict(symbol=n,va=v,mac=' / '.join(r['confidence']+' '+r['signature']+' '+r['evidence'] for r in mc),tracebacks=' | '.join(mt),
        ps1=' / '.join(r['confidence']+' '+r['c_name']+' '+r['evidence'] for r in pc),MAIN_SYM=' | '.join(dict.fromkeys(pt)),graph=' | '.join(g),
        matrix_target=m.get('name',''),matrix_literals=m.get('literal_pointer',''),matrix_users=' '.join(k for k,u in needs.items() if n in u and k in matrix),
        matrix_ports=' | '.join(m[k+'_pointer'] for k in ('godot','sdl','recomp','demo') if m.get(k+'_pointer')),
        global_edges=' | '.join(r['c_name']+'+'+r['member_offset']+' '+r['user']+' PC '+r['pc_sites']+' disc '+r['ps1_sites'] for r in globals_used if r['pc_va']==v),
        catalog=db[n]['evidence']))
    if mc or pc or mt or pt:print(n,[r['mac_name'] for r in mc],[r['c_name'] for r in pc],len(mt),' '.join(pt)[:88])
write('cross.csv',data)
