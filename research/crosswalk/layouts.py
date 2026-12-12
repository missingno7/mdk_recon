"""Conservative selected field comparisons. Offsets and sizes are in bytes."""
from build import *
import struct
types={t['name']:t for t in J(PS/'types.json') if t['kind']=='struct'}
other={t['name']:t for t in J(Path('research/external/godot_types.json'))['types']}
# Explicit mapping hypotheses, never extend one delta over an entire record.
# Each tuple gives (PC size, size evidence site, secondary label, PS fields or ranges, delta, investigated functions).
spec={}
def layout(key,size,why,label,groups):
    spec[key]=(size,why,label,groups)
alien=[203,207,208,209,211,213,214,216,219,223,231,232,240,246,267,279,280,311,317,319,325,326,327,328,372,375,923,932,936,939,942,943,961,962,967]
layout('alien_data',814,'0041b5ef..0041b607 linked array step, 0045fe11 clear','Object',[
    ('next atype alive hitpts enemy pos',0,alien),
    ('origin vel speed maxspeed accel decel ainertia ginertia vpn last_vpn tilt scale flooroff arena',-12,alien),
    ('frameno framespd iframeno pathpause pathspd path pathidx pathoff pathangle pathleftoff cmdptr ordercmdptr death_command anim animpause rank report_rank timeout command cmdopt homein homein2 commander vpnz soundno soundfr id flags status hitsound diesound ambient ambname wounds lastpos moved bbox refs hitloc hitob hittype wasshot hitcolor hitpoly hitvpn hitvpnz pausetime pauseloc vars varflags gosubcnt gosubsr gosubsl timers gluer1 gluer2 gluealien limitbox push stuckcnt stuckdcnt orighitpts stuckdiff standface standplane buddy newarena touchscale hitrange objhideflags objphideflags lines',-4,alien)])
layout('arena_struct',1126,'00419c86 traversal step and 0041b4b5 count multiplier','Arena',[
    ('matlkup matnames nmats verts tris nodes nhot hotlist palette flags chunk alive_alien bspcolflg bspvisflg bspviscmd bspvisdamage bspvisoff1 bspvisoff2 bspvisoff3 control',0,[64,66,74,77,81,89,95,170,183,188,209,213,214,267,278,279,280,311,325,417,423,431,432,439,442]),
    ('bbox fans normalzang',-114,[64,74,267,311,372,427,428,431,432,439,442])])
layout('chunk',426,'00404b99..00404ba9 paired links, 0x9fc0 allocation','Effect',[
    ('next prev arena runme drawme mat dmat bbox',0,[164,165,166,167,168,169,170,171,172,173,174,175,176,177,178,179,183,184,185,186,188]),
    ('flags spd life priority smokefreq defsmokefreq newarena',-178,[164,165,166,168,169,170,171,172,173,174,175,176,177,178,179,183,184,185,186,188])])
layout('bullet_data',252,'00461f3e step, 00461f7f clear','Projectile',[
    ('state vpn vpnz tilt timer',0,[367,372,374,375,377,379,380]),
    ('timer2',2,[367,372,380]),('arena enemy pos',4,[367,372,374,375,377,379,380]),
    ('camdist campos camwidth type moveme lockalien lockpart lockindex speed angvel zspeed frame bflags',12,[367,372,374,375,377,379,380])])
layout('streamer',1588,'0043902a stride','',[
    ('next alien object mat length maxlength nparts writeindex readindex p vertices',0,[474,475,476,478,479,480])])
layout('badguy',136,'0040419b..004041aa first allocation, 0041b5b5 clears 80 x 136','Model',[
    ('ename overlaid matlkup matnames nmats numobjs objlist refs debris',0,[336,337,402,404,406,407])])
layout('a_fan_struct',72,'0041b63d..0041b662 links 32 entries','',[
    ('next arena name id',0,[427,428,429,430,431,432,434,436,437,438,439,442]),
    ('direction',3,[429,430]),('fadetype',6,[429,430,431,432]),
    ('strength affectflags area totaldU totaldV targetstr strchangespeed',8,[429,430,432,434,436,437,438,439,442])])
layout('anon_Point3D',12,'xyz components at 0,4,8 e.g. 00417480, 00462f24 plus bullet position','Vertex',[
    ('x y z',0,[18,46,174,342,343,349,381])])
layout('anon_Triangle',None,'flags observation only. Godot 36 is a secondary claim','Triangle',[('flags',0,[423])])
# Sites with distinctive use manually checked, including indirect consumers.
notes={
 ('alien_data','arena'):(214,'0043ca0a reads current, 0043ca81 updates'),
 ('alien_data','newarena'):(214,'0043ca0d compares pending, 0043ca71 clears'),
 ('alien_data','vpn'):(214,'0043ca89 x87 angle adjustment, 360.0 at 0043ca95'),
 ('arena_struct','alive_alien'):(214,'0043ca19 reads list head, 0043cad7 updates'),
 ('arena_struct','fans'):(428,'00413a67..00413a75 links new node'),
 ('chunk','flags'):(165,'00405258..0040526a tests bits 4 and 2, clears dword'),
 ('chunk','newarena'):(165,'00405274 clears pending pointer'),
 ('bullet_data','moveme'):(372,'004627b9 indirect call, initialized at 00461ff7, 004620f3, 004621fc'),
 ('bullet_data','pos'):(374,'x87 component updates at +20,+24,+28 hex'),
 ('bullet_data','speed'):(374,'x87 multiplier for xyz deltas'),
 ('bullet_data','lockalien'):(375,'target pointer checked for active byte at +6'),
 ('a_fan_struct','strength'):(436,'x87 difference divided by time for transition'),
 ('streamer','maxlength'):(478,'fourth parameter ECX written into +14 hex'),
 ('anon_Triangle','flags'):(423,'second parameter, high byte read at +23 hex')}
def scans():
    img=pe.load()
    code=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_32);code.detail=True;code.skipdata=True
    da={0:Path('extracted/ps1/SCPS_100.52').read_bytes(),7:Path('extracted/ps1/wad/overlay.bin').read_bytes(),8:Path('extracted/ps1/wad/movies.bin').read_bytes()}
    ps={};pc={}
    spans=c.defaultdict(list)
    for r in J(Path('config/functions.json'))['spans']:
        if r['kind']=='function':spans[r['owner']].append((int(r['va'],16),int(r['end'],16)))
    for i in sorted({i for *_,groups in spec.values() for _,_,indices in groups for i in indices}):
        a=int(m[i],16); pc[i]=c.defaultdict(list);ps[i]=c.defaultdict(list)
        # Follow argument register copies in the first straight-line block only.
        track={r:k for k,r in enumerate(['eax','edx','ebx','ecx'])}
        for ins in pc_code(code.disasm,img.read_va(a,C[m[i]]['size']),a,spans[m[i]]):
            if not ins.id:track.clear();continue
            for op in ins.operands:
                if op.type!=cs.CS_OP_MEM or not op.mem.base or op.mem.index:continue
                base=ins.reg_name(op.mem.base)
                if base in ['esp','ebp'] or not 0<=op.mem.disp<2048:continue
                idx=track.get(base)
                param=F[i]['params'][idx]['type'] if idx is not None and idx<len(F[i]['params']) else ''
                pc[i][op.mem.disp].append((hex8(ins.address),ins.mnemonic+' '+ins.op_str,param))
            old=track.copy()
            for r in ins.regs_access()[1]:
                reg=ins.reg_name(r)
                if reg in track:track.pop(reg)
                elif reg in ('ax','al','ah','bx','bl','bh','cx','cl','ch','dx','dl','dh'):track.pop('e'+reg[0]+'x',None)
            if ins.mnemonic=='mov' and all(o.type==cs.CS_OP_REG for o in ins.operands):
                dst,src=(ins.reg_name(o.reg) for o in ins.operands)
                if src in old:track[dst]=old[src]
            if ins.mnemonic.startswith(('call','j','ret','loop')):track.clear()
        ov=F[i]['overlay'];a=int(A[i]['disc'],16);b=int(A[i]['disc_end'],16)
        base=0x800e5938 if ov else 0x8000f800
        for n,(w,) in enumerate(struct.iter_unpack('<I',da[ov][a-base:b-base])):
            if w>>26 in (32,33,35,36,37,40,41,43) and (w>>21&31) not in (0,28,29) and w&65535<2048:
                ps[i][w&65535].append(hex8(a+4*n))
    return ps,pc
def generate():
    ps,pc=scans();out=[];proof=[]
    for typ,(size,reason,other_name,groups) in spec.items():
        t=types[typ]; mapped=[]
        labels={f['offset']:f['name'] for f in other.get(other_name,{}).get('members',[])}
        for names,delta,indices in groups:
            for field in names.split():
                f=next(k for k in t['members'] if k['name']==field)
                off=f['offset']; target=off+delta
                paired=[]
                for i in indices:
                    if not ps[i].get(off) or not pc[i].get(target):continue
                    cand=pc[i][target]
                    best=next((x for x in cand if x[2]=='struct '+typ+' *'),cand[0])
                    paired.append((i,best[2]=='struct '+typ+' *',best[0],best[1]))
                if not paired:continue
                key=typ,field
                # Avoid assigning a random base-register load to every first member.
                if off==0 and not any(x[1] for x in paired) and key not in [('a_fan_struct','next'),('chunk','next')]:continue
                paired.sort(key=lambda x:(x[0]!=notes.get(key,(-1,''))[0],not x[1],x[0]))
                for i,arg,site,op in paired:
                    proof.append(dict(struct=typ,field=field,ps1_offset=hex(off),pc_offset=hex(target),function=B(i),pc_va=m[i],pc_site=site,pc_instruction=op,
                                      pc_arg_copy=arg,ps1_site=ps[i][off][0]))
                qualification='reviewed' if key in notes and paired[0][0]==notes[key][0] else 'argument copy' if paired[0][1] else 'co-occurrence only'
                mapped.append(dict(name=field,ps1_offset=off,pc_offset=target,agreement='same offset' if not delta else 'shifted',basis=qualification,
                                   godot_label=labels.get(target),functions=[B(i) for i,*_ in paired],note=notes.get(key,('',''))[1]))
        out.append(dict(name=typ,ps1_size=t['size'],ps1_layout=t['members'],pc_size=size,size_evidence=reason,secondary_label=other_name or None,
                        agreement='unknown' if size is None else 'different size' if size!=t['size'] else 'same size, partial field check',
                        pc_observed_offsets=mapped))
        print(typ,len(mapped),' '.join(o['name'] for o in mapped))
    append_review(out,proof)
    write('structs.json',out);rows('field_sites.csv',proof)
    print('field sites',len(proof),c.Counter(x['basis']for t in out for x in t['pc_observed_offsets']))
def append_review(out,proof):
    index={t['name']:t for t in out}
    for typ,size,why in [('cameracam',212,'004241aa..004241ed clear'),('anon_PLAYER',239,'00424204..0042420e clear'),
                         ('anon_StateStruct',None,'packed PC base inferred from quit and levelindex'),
                         ('anon_FRAMERATE',None,'DGROUP initialization values and three parallel members')]:
        t=types[typ]
        index[typ]=dict(name=typ,ps1_size=t['size'],ps1_layout=t['members'],pc_size=size,size_evidence=why,secondary_label=None,
                        agreement='unknown' if size is None else 'different size',pc_observed_offsets=[])
        out.append(index[typ])
    for r in index['alien_data']['pc_observed_offsets']:
        defaults={'maxspeed':50,'accel':10,'decel':15,'framespd':30,'ainertia':64,'ginertia':32,'scale':1,'pathspd':1,'touchscale':1,'hitrange':1000}
        if r['name'] in defaults and 'setup_alien_defaults' in r['functions']:
            r.update(basis='reviewed',note='setup_alien_defaults writes '+str(defaults[r['name']])+' in PS 16.16 vs PC binary32')
    def add(typ,field,target,i,x,y,note):
        t=index[typ]
        off=next(k['offset'] for k in t['ps1_layout'] if k['name']==field)
        assert m[i]<=x<C[m[i]]['code_end'] and A[i]['disc']<=y<A[i]['disc_end']
        t['pc_observed_offsets'].append(dict(name=field,ps1_offset=off,pc_offset=target,agreement='same offset' if off==target else 'shifted',
                                            basis='reviewed',godot_label=None,functions=[B(i)],note=note))
        img=append_review.img
        _,_,op,s=next(cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_32).disasm_lite(img.read_va(int(x,16),16),int(x,16)))
        proof.append(dict(struct=typ,field=field,ps1_offset=hex(off),pc_offset=hex(target),function=B(i),pc_va=m[i],pc_site=x,
                          pc_instruction=op+' '+s,pc_arg_copy='',ps1_site=y))
    append_review.img=pe.load()
    add('alien_data','vars',0x234,308,'0044097b','8004480c','selector 2 before adding scaled index')
    add('arena_struct','vars',0x48,308,'004409b0','80044830','selector 1 before adding scaled index')
    add('alien_data','varflags',0x244,309,'00440a50','800448a8','selector 2')
    add('arena_struct','varflags',0x58,309,'00440a69','800448bc','selector 1')
    add('cameracam','width',48,105,'004241fe','8001dc80','2.4 float vs 0x26666 fixed')
    add('anon_PLAYER','health',0,105,'00424213','8001dc8c','100 after clearing player')
    add('anon_PLAYER','npickups',188,388,'0046ca3c','8005ef60','count test')
    add('anon_PLAYER','bullets_loaded',196,367,'00461e93','8005a53c','byte near unaligned PC load_time at +199')
    add('anon_StateStruct','quit',0,279,'0045fd08','80040634','set on chain error')
    add('anon_StateStruct','levelindex',10,104,'004240dc','8001db24','compare to 5')
    add('anon_StateStruct','time_left',18,104,'004240cd','8001db08','countdown, PS flixed vs PC x87')
    add('anon_FRAMERATE','iframerate',4,372,'00462739','8005b130','integer timer delta')
    add('anon_FRAMERATE','framerate',12,104,'004240ef','8001db4c','frame time for countdown')
    add('anon_FRAMERATE','secsframe',16,372,'0046275b','8005b164','initial PC value near 1/30')
if __name__=='__main__':generate()
