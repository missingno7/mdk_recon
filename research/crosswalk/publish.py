from build import *
import hashlib
def symbol(db,name,va,kind,storage,path,evidence):
    key=name+'_' if kind=='func' else '_'+name
    if storage=='static':
        assert path
        key='src/'+path.replace('\\','/').split('mdksrc/')[1]+'::'+key
    assert key not in db
    db[key]=dict(va=va,kind=kind,status='proposed',evidence='MAIN.SYM '+name+' via research/crosswalk/ | '+evidence)
def functions(db):
    idx={a:i for i,a in m.items()}
    ll=J(PS/'lines.json')
    events=c.defaultdict(list)
    for r in ll:events[r['file']].append(r)
    names=[]; tus=[]; types={}; graph=[]
    for a in sorted(set(idx)|set(direct)):
        i=idx.get(a)
        path=direct.get(a,'')
        basis='retail literal' if path else ''
        src=stem=name=span=confidence=pslines=demo_va=demo_lines=''
        if i is not None:
            f=F[i]
            name=B(i);src=f['source_file'];confidence=level(i)
            span=str(f['start_line'])+'-'+str(f['end_line'])
            stem=hint(i)
            path=tu(i)
            if path and not basis:basis='inferred from PS stem and PC order'
            if not path and stem:basis='demo basename only'
            ev=evidence(i)
            names.append(dict(pc_va=a,pc_extent_end=C[a]['end'],ps1_name_mangled=f['name'],c_name=name,ps1_file=src,
                              ps1_lines=span,pc_tu_path=path,confidence=confidence,evidence=ev))
            if confidence=='high':
                symbol(db,name,a,'func',f['declaration']['storage'],path,ev)
            recorded=sorted({r['line'] for r in events[src] if f['address']<=r['address']<f['end'] and f['overlay']==r['overlay']})
            pslines=' '.join(map(str,recorded))
            types[a]=dict(name=name,ps1_index=i,sym=A[i]['sym'],disc=A[i]['disc'],overlay=f['overlay'],storage=f['declaration']['storage'],
                         return_type=f['return_type'],params=[{k:t.get(k) for k in ('type','name','storage_size')} for t in f['params']],
                         ps1_source=src,pc_tu_hint=stem)
        if a in demo:
            r=demo[a];demo_va=r['demo_address']
            demo_lines=' '.join(x['source']+'@'+x['possible_line'] for x in L if x['image']=='MDKDEMO.EXE' and x['frame']==demo_va)
        tus.append(dict(pc_tu_path=path,basis=basis,pc_va=a,pc_extent_end=C[a]['end'],c_name=name,confidence=confidence,
                        pc_possible_lines=' '.join(map(str,sorted(lines[a]))),ps1_file=src,ps1_lines=span,
                        stem_hypothesis=(U(i).lower()+'.c') if name and not path and U(i) not in ('DUMMY','STUB','SFX','MAIN','PASSWORD','MESSAGE') else '',
                        demo_hint=stem,demo_va=demo_va,demo_lines=demo_lines,ps1_recorded_lines=pslines))
    for kind,links,field in [('direct call or tail jump',e,'calls'),('code address',cb,'refs')]:
        for i,j in sorted(links):
            graph.append(dict(caller=B(i),target=B(j),kind=kind,pc_caller=m[i],pc_target=m[j],
                              pc_sites=' '.join(v for v,t,*_ in P[m[i]][field] if t==m[j]),ps1_caller=A[i]['disc'],
                              ps1_target=A[j]['disc'],ps1_sites=' '.join(v for v,t,*_ in S[i][field] if t==A[j]['disc'])))
    rows('graph.csv',graph)
    rows('names.csv',names)
    rows('tu_order.csv',sorted(tus,key=lambda r:(r['pc_tu_path'] or '~'+r['ps1_file'],r['pc_va'])))
    rows('pc_lines.csv',sorted(line_details,key=lambda r:r['site']))
    write('ps1_signatures.json',types)
    print('functions',len(names),c.Counter(x['confidence']for x in names),'direct',len(direct),'path sites',len(line_details),'paths',len(set(direct.values())))
    print('tu',c.Counter(x['pc_tu_path'] for x in names),'demo',sum(bool(x['demo_va']) for x in tus if x['c_name']))
    print('graph',len(e),len(cb),'literals',sum(bool(shared(i)) for i in m),'windows',len(win))
def globals_table(db):
    # Pool/table checks are independent of the statistical winner.
    specific={
    'hudhudims':('0057e914','004210ce..004210ef triple stride 12, 00420d93 dimensions at +28 hex. PS 21 triples'),
    'hudhudgfx':('0057e8c0','004210e0 indexed pointer table, bound 21 at 004210f3, same slot use at PC 004208ac and PS 80066a04'),
    'chunks':('004d4c54','00404b86 stores result of allocating 0x9fc0, PS 8002c3dc stores pool at gp+5354'),
    'unusedchunks':('004d4c5c','00404bb0 and 0040529c sentinel, circular list of 96 x 426 vs PS 40 x 604'),
    'free_alien':('00573c94','0041b61a publishes 00523504, 0045fd3a pushes a node'),
    'aliens':('00523504','0041b5db..0041b61a clears and links 0x4f7e0/0x32e = 400, PS 30'),
    'enemies':('00520a84','0041b5b5..0041b5d6 clears 0x2a80 = 80 x 136, PS 80 x 140'),
    'bullets':('00573c98','0041b60e clears 0x2f4 = 3 x 252, 00461f3e steps 252, PS 3 x 240'),
    'free_fan':('00573f8c','00413a4f..00413a75 pops the head then links into arena+45e'),
    'fans':('00572ce4','0041b625..0041b662 links 0x900/0x48 = 32, PS 32 x 64'),
    'firstfreestreamer':('005738e8','00439043 head points to pool, 00439078 pushes a node'),
    'streamers':('00501574','00439006..00439049 clears 0x18d00, links 64 x 0x634, PS 32 x 0x634'),
    'arena_list':('00574ae0','00419c6c base used with 0x466 steps vs PS gp+4e20 and 0x4e0'),
    'num_arenas':('00574ad8','00419c7f loop bound vs PS gp+4e24, 0041b4b5 times stride'),
    'damp_arena':('00573a0c','0043caaa current arena in alien list transfer'),
    'damp_arenashow':('00573a68','0043cab7 comparison and clear_arenashow pair'),
    'damp_arenashowon':('00573a6c','00419f9b cleared beside damp_arenashow'),
    'command_table':('00574b2c','0041b1fe address, 0041b66c loaded pointer, common cmdtab family'),
    'fall':('005208b0','00410af2..00410b2c manipulates list at start of fall state, aggregate base uncertain'),
    'player':('00574324','004241f7..00424213 clears 239 bytes then sets health 100. npickups at +bc in both'),
    'state':('0057425e','quit set at 0045fd08, 004347cf and 00410ad0. Packed mode/submode hypothesis, levelindex +a and time_left +12 hex'),
    'damp_vars':('00573b4c','selector zero in get_var_ptr 004409dc, four dwords before damp_varflags'),
    'damp_varflags':('00573b5c','selector zero in get_flag_ptr 00440a77, PS timer also uses this word, PC timer accesses +3'),
    'frate':('00491e14','initial values 1.0,1,4,1.0,1/30. Reference counts below use iframerate at +4, also see structs.json'),
    'camera':('005738ec','004241b6 clears 212 bytes, width 2.4 at +30 hex, PS 200 bytes')}
    ps,pc=spectra(m)
    stats={g['name']:b for g,_,_,b in targets(m)}
    out=[]; seen=set(); raw=[]
    for g in G:
        name=g['name'];v=g['address']
        if not (0x800b7b00<=v<0x800ba600 or 0x800bc8dc<=v<0x800e5900):continue
        disc=hex8(v+(132 if v<0x800bc800 else 8))
        r=ps[disc]
        if name in specific:
            k,note=specific[name]
            conf='medium' if name in ('fall','state','frate','hudhudims','hudhudgfx') else 'high'
        elif name in stats and (name.startswith('damp_') or name in ('powerupnames','decoyalien','birdseye','camera_state','camera_alien','did_camera_roll','save_hittri','processing_chunk','last_bullet_hit','holodamp_move_anim','holodamp_inflate_anim','hitpln')):
            b=stats[name];s,k=b[0]; runner=b[1][0] if len(b)>1 else 0
            common=len(r.keys()&pc[k].keys())
            if s<.77 or s-runner<.09 or common<2:continue
            if common==2 and (name.startswith('damp_') or s-runner<.35):continue
            conf='medium' if s>=.84 and common>=3 else 'low'
            if common>=6 and s>=.92 and s-runner>=.16 and g['storage']=='external':conf='high'
            note=f'reference score {s:.3f}, next {runner:.3f} over candidate PCs'
        else:continue
        bias={'frate':4,'hudhudgfx':8}.get(name,0)
        if bias:r=ps[hex8(int(disc,16)+bias)]
        t=pc[hex8(int(k,16)+bias)];both=sorted(r.keys()&t.keys())
        assert both and k not in seen,(name,k,r,t)
        seen.add(k)
        path=paths.get('C:\\psx\\mdk\\CHUNKS.CPP','') if name in ('unusedchunks','processing_chunk','chunks') else ''
        ev=note+f' | shared users {len(both)} (of {len(r)} PS and {len(t)} PC mapped) '+', '.join(B(i) for i in both[:6])
        out.append(dict(pc_va=k,c_name=name,ps1_sym_va=hex8(v),ps1_disc_candidate=disc,ps1_type=g['type'],
                        ps1_storage_size=g['storage_size'],ps1_storage=g['storage'],pc_tu_path=path,confidence=conf,evidence=ev))
        if conf=='high':symbol(db,name,k,'data',g['storage'],path,ev)
        for i in both:
            raw.append(dict(c_name=name,pc_va=k,pc_user=m[i],user=B(i),member_offset=bias,pc_sites=' '.join(h for h,val,_ in P[m[i]]['refs'] if val==hex8(int(k,16)+bias)),
                            ps1_disc_candidate=disc,ps1_sites=' '.join(h for h,val,_ in S[i]['refs'] if val==hex8(int(disc,16)+bias))))
    assert not set(specific)-{r['c_name'] for r in out}
    rows('globals.csv',sorted(out,key=lambda r:r['pc_va']))
    rows('global_refs.csv',raw)
    print('globals',len(out),c.Counter(r['confidence'] for r in out),len(raw))
if __name__=='__main__':
    db={}; functions(db); globals_table(db)
    write('symbols_proposed.json',dict(oracle='mdkd3d',symbols=dict(sorted(db.items()))))
    print(len(db),'proposals')
