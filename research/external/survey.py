"""Read-only external address survey. Run from repository root with python -B."""
import csv, json, re, struct, hashlib, subprocess, collections
from pathlib import Path
import pefile, capstone
out=Path(__file__).parent
repos={n:Path('refs/external/mdk-'+n) for n in ('godot','sdl','recomp')}
def read(p): return p.read_text(encoding='utf-8-sig')
def dump(n,obj): (out/n).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def table(n,fields,rows):
    with (out/n).open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(fields.split());w.writerows(rows)
def sha(d): return hashlib.sha256(d).hexdigest()
def u(d,i):return struct.unpack_from('<I',d,i)[0]
def git(r,*args):return subprocess.check_output(['git','-C',repos[r],*args]).decode().splitlines()
def lines(r):
    for p in git(r,'ls-files'):
        if p.startswith(('third_party/','android/')) or Path(p).suffix not in ('.md','.gd','.py','.cspec','.h','.cpp','.java','.txt','.json','.c','.hpp','.gdshader','.cs','.toml'):continue
        for i,line in enumerate(read(repos[r]/p).splitlines(),1):yield f'{p}:{i}',line
rx=re.compile(r'(?i)(?:0x|FUN_|DAT_)(?:00)?([45][a-f0-9]{5})\b')
def refs(r):
    a=collections.defaultdict(list)
    for src,line in lines(r):
        for m in rx.finditer(line):a[int(m[1],16)].append((src,line,m))
    return a
class Image:
    def __init__(self,name):
        self.name=name
        raw=(Path('assets/gog')/name).read_bytes()
        p=pefile.PE(data=raw,fast_load=True)
        self.base=p.OPTIONAL_HEADER.ImageBase
        self.data=p.get_memory_mapped_image()
        self.start=self.base+p.sections[0].VirtualAddress
        self.code=p.sections[0].get_data()
        self.meta=dict(sha256=sha(raw),bytes=len(raw),timestamp=hex(p.FILE_HEADER.TimeDateStamp),image_base=hex(self.base),sections={s.Name.rstrip(b'\0').decode():[hex(s.VirtualAddress+self.base),s.SizeOfRawData,s.Misc_VirtualSize] for s in p.sections})
        self.calls=collections.defaultdict(list)
        for m in re.finditer(b'\xe8',self.code[:-4]):
            v=self.start+m.start()
            self.calls[(v+5+u(self.code,m.start()+1))&0xffffffff].append(v)
    def at(self,v,n=16):return self.data[v-self.base:v-self.base+n]
    def dis(self,v,n=64):
        return list(cs.disasm_lite(self.at(v,n),v))
    def show(self,v,n=64):
        for a,b,c,d in self.dis(v,n):print('%x %s %s'%(a,c,d))
cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
d3d='MDKD3D.EXE'
soft='MDK95.EXE'
exes=[d3d,soft,'MDK3DFX.EXE']

sw={0x40c93f,0x40c8e2,0x47a770,0x46e940,0x412970,0x46da0a,0x540b20,0x5414d8,0x54ec94,0x54ec98}
def exe(v):return soft if v in sw else d3d
def hx(v):return '0x%08x'%v
# Manually screened contextual names, including some interior references.
extra="""404188 model_create_box
408334 input_read_axes
409270 vel_accel_dt
4093e0 bsp_sweep_box
409680 bsp_sweep_node sweep_node
40c828 shatter_group
413a94 fan_create
413c24 updraft_query
413fa0 fan_remove
4140e4 fan_enable
4174d0 camera_update
417ee8 camera_clearance
4185f0 arena_build_drawlist
419d00 arena_load
41a2d0 arena_set_neighbour
41b0c0 level_load
41d2c4 damp_platform_floor
42d9c0 texture_set_frame
43ab70 anim_step_frames
43c0f8 spline_eval
43c7dc game_frame
43d670 object_kill object_die
43f8e0 arena_activate
440384 command_objects
440adc arena_find_animation
442402 play_sound
45694b if_no_floor_at
45a1dc plan_move
45cca8 spawn_box
45cf60 touch_damage
45d140 special_130
460a6c pick_waypoint8
4634ac bomb_follow_path
4646a4 damp_animate
465e34 damp_collide_move
46634e damp_collide_move
466368 damp_control
466b40 damp_control
467fa4 damp_move
46883c damp_move
468be0 slide_accel
468db8 damp_buttslide
4694bc damp_vertical
469868 damp_ledge_grab
469efc damp_gravity
46a604 hurt_kurt
46ac4c snowboard_update
46c448 damp_collect_pickups
46ca38 damp_move
475b4c sky_draw
403a7c snd_load
403c38 snd_find
4052d4 effect_spark
407394 model_draw_parts
418066 camera_clearance
419f78 arena_clear
41a11c BSPShow
4794dd rand
479802 strstr
479e26 qsort
428cf0 qsort
41ba68 game_frame
41c550 arena_name
41e8f4 spark_burst
43d224 object_explode
440bc8 script_run
45cdec object_spawn
466906 damp_control
46836a damp_move
469078 damp_buttslide
46a0fc damp_gravity
46cb74 damp_collect_pickups
471290 d3d_set_material
485f10 rmPrepMovie
4861b0 rmStepMovie
4875f0 rmEndMovie
573a1c plat_z
573a80 anim_priority
573c10 on_floor
5740cc SND_FX
5740d0 SND_MUSI
574246 ForcePCorrect"""
def labels(r,a):
    rows=collections.defaultdict(dict)
    def add(v,n,s,sig='',kind='reconstructed label',note=''):
        if n in ('','unknown'):return
        item=rows[v].setdefault(n,[[],[],kind,[]])
        for k,x in [(0,s),(1,sig),(3,note)]:
            if x and x not in item[k]:item[k].append(x)
    if r=='godot':
        for s,l in lines(r):
            p,num=s.split(':');i=int(num)
            if p=='tools/ghidra/names.txt' and l.startswith(('func ','data ')):
                t,v,n,*_=l.split();add(int(v,16),n,s,note='ApplyNames '+t)
            if p=='tools/python/script_opcodes.json':
                m=re.match(r'^\s*"(0x4\w{5}) (\w+)(\??)',l)
                if m:add(int(m[1],16),m[2],s,kind='guessed' if m[3] else 'reconstructed label',note='opcode helper'+m[3])
            if p.endswith('part1.md') and 169<=i<=189:
                for v,n,sig in re.findall(r'0x([a-f0-9]{6}) `(\w+)([^`]*?)`',l):add(int(v,16),n,s,sig)
            if p.endswith('part2.md') and 218<=i<=256 or p.endswith('part3.md') and 207<=i<=258:
                _,va,ns,info,_=l.split('|')
                for v,n in zip(va.split('/'),ns.split('/')):
                    m=re.fullmatch(r'(\w+)(\(.*\))?',n.strip())
                    if m:
                        sig=m[2] or ''
                        if not sig and re.match(r'\s*\((?:op in|obj,|y,|target,|n\)|from,|a, b|mode,|arena\))',info):sig=info.strip().split(')')[0]+')'
                        add(int(v,16),m[1],s,sig)
    for entry in extra.splitlines():
        x,*ns=entry.split();v=int(x,16)
        for n in ns:
            for s,l,m in a.get(v,[]):
                t=re.search(r'\b'+n+r'\b(\([^)]{0,55}\))?',l)
                if t and (abs(t.start()-m.start())<=55 or n=='rmStepMovie'):
                    add(v,n,s,t[1] or '',note='contextual association, check scope')
    for v,b in sorted(a.items()):
        if v in (0x400000,0x4e4942):continue
        if not rows[v]:rows[v]['']=[[b[0][0]],[],'unlabelled',['address mention only']]
        for n,(sources,sigs,kind,notes) in sorted(rows[v].items()):
            for s,l,m in b:
                arg=re.match(r'\(([A-Za-z&][^()]{0,62})\)',l[m.end():])
                if arg and v<0x490000 and arg[0] not in sigs:
                    sigs.append(arg[0]);sources.append(s)
            if v==0x428cf0:notes.append('wrapper calling 0x47afbc, identity uncertain')
            if v==0x440bc8 and n=='script_run':sigs.append('(obj)');sources.append('docs/scripts/notes_part1.md:25')
            if v in (0x43a040,0x43a070):notes.append('nocase contradicted by byte comparison')
            if v==0x4081a4:notes.append('D3D entry despite software context')
            if v in (0x466b40,0x46634e,0x46883c,0x418066,0x466906,0x46836a,0x469078,0x46a0fc) or 0x440bc8<v<=0x45a180:
                notes.append('interior or table, exclude from entry sample')
            yield [hx(v),n,exe(v),' | '.join(dict.fromkeys(sources)),kind,' | '.join(sigs),' | '.join(notes)]
def check(d,v):
    if not d.start<=v<d.start+len(d.code):return ['outside','','',0,'',0,0]
    prev=d.at(v-10,10);head=d.at(v,8)
    frame=head.startswith((b'\x55\x89\xe5',b'\x55\x8b\xec'))
    incoming=d.calls.get(v,[])
    saved=head[:1] in (b'\x51',b'\x52',b'\x53',b'\x55',b'\x56',b'\x57')
    pad=bool(re.search(rb'(?:\xc3|\xc2.\x00)(?:\x90|\x8b\xc0|\x8d\x40\x00|\xcc|\x00){0,3}$',prev,re.S))
    return ['AUTO',prev.hex(),head.hex(),len(incoming),hx(incoming[0]) if incoming else '',int(pad),int(frame or (saved and (bool(incoming) or pad)))]
def opcodes(d):
    p='tools/python/script_opcodes.json'
    data={o['opcode']:o for o in json.loads(read(repos['godot']/p))}
    loc={int(m[1]):i for i,l in enumerate(read(repos['godot']/p).splitlines(),1) if (m:=re.match(r'\s*"opcode": (\d+)',l))}
    rows=[];names={}
    for i in range(256):
        o=data.get(i,{})
        v=u(d.data,0x440d4c-d.base+4*(i-1)) if 1<=i<=253 else 0x45a16d if i==255 else 0x45a0f7
        label=names.setdefault(v,'op_%03d'%i) if i!=255 and v!=0x45a0f7 else ''
        rows.append([i,o.get('mnemonic',''),hx(v),label,o.get('flow',''),f'{p}:{loc[i]}' if o else 'docs/scripts/notes_part1.md:49-55','reconstructed label' if o else 'default'])
    table('godot_opcodes.csv','opcode mnemonic d3d_case_va synthetic_ghidra_name flow source kind',rows)
    sp='src/formats/scripts/ScriptOpcodes.g.cpp'
    srows=[]
    for j,l in enumerate(read(repos['sdl']/sp).splitlines(),1):
        m=re.fullmatch(r'\s*\{(\d+), "(\w+)"\},',l)
        if m:
            i=int(m[1])
            srows.append([i,m[2],f'{sp}:{j}','reconstructed label',int(rows[i][1]==m[2])])
    table('sdl_opcodes.csv','opcode mnemonic source kind agrees_with_godot',srows)
    return dict(sdl_count=len(srows),sdl_same=sum(x[-1] for x in srows),mnemonics=len(data),distinct_split_targets=len(names),default_slots=[i for i in range(1,254) if rows[i][2]==hx(0x45a0f7)])

def ps1():
    p=next(Path('assets/ps1_japan').glob('*Track 01*.bin'))
    raw=p.read_bytes()
    def sector(i):return raw[i*2352+24:i*2352+2072]
    pvd=sector(16);assert pvd[1:6]==b'CD001'
    root=sector(u(pvd,158))
    entries={};i=0
    while i<len(root) and root[i]:
        entries[root[i+33:i+33+root[i+32]].decode('ascii')]=(u(root,i+2),u(root,i+10))
        i+=root[i]
    def get(n):
        pos,length=entries[n+';1']
        return b''.join(sector(j) for j in range(pos,pos+(length+2047)//2048))[:length]
    boot=re.search(rb'\\([\w.]+);1',get('SYSTEM.CNF'))[1].decode()
    data=get(boot);assert data.startswith(b'PS-X EXE')
    entry,base,size=[u(data,i) for i in (16,24,28)]
    text=data[2048:2048+size];assert len(text)==size
    jal=collections.defaultdict(list)
    for i,(ins,) in enumerate(struct.iter_unpack('<I',text)):
        addr=((base+i+4)&0xf0000000)|((ins&0x3ffffff)<<2)
        if ins>>26==3 and base<=addr<base+size:jal[addr].append(base+i)
    seeds={}
    for i,l in enumerate(read(repos['recomp']/'seeds/ghidra_funcs.txt').splitlines(),1):
        if l.startswith('0x'):seeds[int(l,16)]=f'seeds/ghidra_funcs.txt:{i}'
    sym=get('MAIN.SYM')
    result=dict(track_sha256=sha(raw),track_bytes=len(raw),boot=boot,boot_bytes=len(data),boot_sha256=sha(data),entry=hx(entry),load=hx(base),text_bytes=hex(size),sym_bytes=len(sym),sym_sha256=sha(sym),sym_magic=sym[:8].hex(),japan_jal_targets=len(jal),common_jal_or_entry=len(seeds.keys()&(set(jal)|{entry})),eu_declared=json.loads(read(repos['recomp']/'disc_probe.json')),eu_unique=len(seeds))
    table('recomp_vs_japan.csv','eu_va japan_entry japan_jal_refs first_possible_jal japan_word',([hx(v),int(v==entry),len(jal[v]),hx(jal[v][0]) if jal[v] else '',hx(u(text,v-base))] for v in seeds))
    assert len(seeds)==result['eu_declared']['seed_count']
    return seeds,result
fields='address name exe source kind signature notes'
def index(pc):
    summary=dict(revisions={k:git(k,'rev-parse','HEAD')[0] for k in repos},images={k:d.meta for k,d in pc.items()},opcodes=opcodes(pc[d3d]))
    tests=[];grefs=[];summary['samples']={}
    for r in repos:
        if r=='recomp':
            seeds,summary['ps1']=ps1()
            rows=[[hx(v),'BootEntry' if v==0x800933d4 else '','SLES_005.99',s+(' | symbols.toml:6-11 | psx_symbols.h:8' if v==0x800933d4 else ''),'guessed' if v==0x800933d4 else 'unlabelled','','entry, emit=false' if v==0x800933d4 else 'automatic EU JAL seed'] for v,s in seeds.items()]
            funcs=rows;globs=[];sample=set(seeds)
        else:
            a=refs(r);rows=list(labels(r,a))
            enrich(r,rows,a,pc[d3d])
            neighbours(r,a)
            table(r+'_references.csv','address source token',([hx(v),s,m[0]] for v,b in sorted(a.items()) for s,l,m in b))
            funcs=[x for x in rows if int(x[0],16)<0x490000];globs=[x for x in rows if int(x[0],16)>=0x490000]
            sample={int(x[0],16) for x in funcs if ('ApplyNames func' in x[6] if r=='godot' else x[4]=='reconstructed label' and 'interior' not in x[6])}
        table(r+'_functions.csv',fields,funcs);table(r+'_globals.csv',fields,globs)
        summary[r]={}
        for role,records in [('functions',funcs),('globals',globs)]:
            summary[r][role]=dict(rows=len(records),distinct_va=len({x[0] for x in records}),named_rows=sum(bool(x[1]) for x in records),named_va=len({x[0] for x in records if x[1]}))
        for v in sorted({int(x[0],16) for x in funcs}):
            for e,d in pc.items():tests.append([r,hx(v),int(v in sample),e,*check(d,v)])
        for v in sorted({int(x[0],16) for x in globs}):
            for e,d in pc.items():
                target=struct.pack('<I',v)
                pos=d.code.find(target)
                grefs.append([r,hx(v),exe(v),e,d.code.count(target),hx(pos+d.start) if pos>=0 else ''])
        for e in pc:
            group=[x for x in tests if x[0]==r and x[2] and x[3]==e]
            summary['samples'].setdefault(r,{})[e]=dict(n=len(group),plausible=sum(x[-1] for x in group),incoming=sum(bool(x[7]) for x in group),both=sum(bool(x[7] and x[-1]) for x in group),frame=sum(x[6][:6] in ('5589e5','558bec') for x in group))
    table('entry_checks.csv','repo address sample exe section preceding_hex head_hex e8_count first_e8 after_ret plausible',tests)
    table('global_checks.csv','repo address assigned_exe tested_exe literal_count first_literal_va',grefs)
    return summary


# Normalized descriptions, scoped to explicit evidence for each port.
obj="""0 next 4 model_index:u16 6 active:u8 7 target_mode:u8 8 health:s32 c model
10 x 14 y 18 z 1c spawn_x_or_pivot 20 spawn_y 24 spawn_z 28 vx 2c vy 30 vz 34 speed 38 max_speed 3c acceleration 40 deceleration
44 friction 48 gravity 4c yaw 50 last_yaw 54 roll 58 scale 5c height_offset 60 arena ac transform_or_emitter b8 matrix_tx c8 matrix_ty d8 matrix_tz
dc animation_time e0 animation_fps e4 frame:s16 e6 path_stop_frame:s16 e8 path_speed ec path f0 path_time f4 path_dx f8 path_dy fc path_dz 100 path_yaw_offset 104 opcode199:f32
108 restart_pc 10c commanded_pc 110 death_script 114 animation 118 end_frame:s16 11a priority:u8 11b obey:u8 11c kind_or_counter 11e motion_command:u8 11f parameter
120 target_x 124 target_y 128 target_z 12c waypoint_or_formation 130 formation_y 134 formation_z 138 leader 13c pitch_or_bank 140 sound_name 144 sound_frame 146 instance_id:u16
148 flags 149 flags_1 14a flags_2 14b flags_3 14c contact_flags 150 ricochet_sound 154 explosion_sound 158 voice 15c voice_name 160 attached_effects
180 previous_position 18c measured_velocity 198 bounds:f32[6] 1a0 bounds_component 1ac bounds_end_component 1b0 attachment_points 1bc attachment_point_1
210 hit_position 21c hit_part 21d hit_cause:s8 21e hit_event:s8 21f invulnerable 220 hit_face 224 hit_yaw 22c wait_seconds 230 resume_pc 234 script_vars:f32[4]
244 script_flags 248 depth:s32 24c returns:u32[4] 25c saved_pc:u32[4] 26c counters:u16[5] 276 motion74_a 277 motion74_b 278 followed_object
27c opcode239:f32[6] 294 push_x 298 push_y 29c push_z 2a0 replans 2a1 stuck_ticks 2a2 maximum_health:u16 2a4 stuck_distance 2b0 hit_triangle
2b8 linked_object 2bc pending_arena 2c0 bounds_scale 2c4 blast_limit 2c8 hidden_mask 2cc locked_mask 2d0 line_colour 2d1 line_mask 2d2 line_data:f32[12]
302 variant_data 306 variant_timer_or_length 30a variant_gain_or_item 30e variant_yaw_or_ticks 312 door_state 326 rolling_radius_or_mask 32a door_mask"""
arena="""0 name 10 triangle_count 18 animated_count 20 animated_textures 24 bsp_0 28 triangles 2c bsp_2 38 hotspot_count 3c hotspots 44 flags 48 variables:f32[4] 58 script_flags 5c effects 68 objects 6c hit_behavior:u8[16] 7c hit_mask:u8[16] 8c group_scripts:u32[16] cc group_counters:s32[16] 10c group_mask20 110 group_mask10 114 destroyed_mask 118 embedded_object 220 embedded_restart_pc 44e minimum_z 45e fans 462 camera_pitch"""
def types(r):
    types=[]
    def record(name,size,src,layout,space='runtime',refs=None):
        members=[]
        tokens=layout.split()
        assert len(tokens)%2==0
        for off,field in zip(tokens[::2],tokens[1::2]):
            offset=int(off,16)
            if refs is not None and r=='sdl' and offset not in refs:continue
            label,_,ty=field.partition(':')
            m=dict(offset=offset,hex=hex(offset),name=label)
            if ty:m['type']=ty
            if refs is not None and offset in refs:m['mentions']=sorted(refs[offset])
            members.append(m)
        types.append(dict(name=name,size=size,space=space,source=src,members=members))
    if r!='recomp':
        g=r=='godot'
        mentions={k:collections.defaultdict(set) for k in ('obj','arena')}
        for s,l in lines(r):
            for k,off in re.findall(r'\b(obj|arena)\+(0x[0-9a-fA-F]+|[0-9]+)\b',l):
                mentions[k][int(off,0)].add(s)
        record('Object' if g else 'MdkObject',0x32e if g else None,'docs/scripts/notes_part1.md:106-166, notes_part2.md:125-184, notes_part3.md:77-124, docs/engine.md:34-121,1244-1246' if g else 'src/game/objects/MdkObject.h and individual mentions',obj if g else obj.replace('bounds_scale','opcode210').replace('maximum_health:u16','maximum_health').replace('pitch_or_bank','pitch').replace('end_frame:s16','end_frame').replace('path_yaw_offset','path_end').replace('instance_id:u16','instance_id'),refs=mentions['obj'])
        record('Arena',0x466 if g else None,'docs/scripts/notes_part2.md:203-212, notes_part3.md:148-169, notes_part1.md:27, docs/engine.md:335-336,405' if g else 'src/game and individual mentions',arena if g else arena.replace('group_counters:s32[16]','group_counters'),refs=mentions['arena'])
        def file(n,size,gs,ss,layout):record(n,size,'docs/formats.md:'+(gs if g else ss),layout,'file')
        file('CommonHeader',20,'29-33','38-42','0 size_minus_4:u32 4 internal_name:char[12] 10 size_minus_16:u32')
        file('MTOArena',None,'112-118','97-103','0 models 4 palette 8 world c archive_size 10 texture_archive')
        file('Triangle',36,'181-189','150-159','0 vertex_indices:s16[3] 6 material:s16 8 texcoords:f32[6] 20 flags:u32')
        file('Vertex',12,'191','152','0 x:f32 4 y:f32 8 z:f32')
        file('SNIEntry',24,'419-420','208','0 name:char[12] c flags:u16 e volume:u16 10 offset:u32 14 length:u32')
        file('DTIArenaEntry',16,'74','68','0 name:char[8] 8 offset:u32 c pitch:f32')
        file('DTIRecord',36,'79-80','77','0 type:u32 4 id:s32 8 angle:f32 c position:f32[3] 18 name:char[12]')
        file('TextureEntry',24,'381-382','166-167','0 name:char[8] 8 kind:u32 c value:u32 10 unknown:f32 14 offset:u32')
        file('BNIEntry',16,'406','188','0 name:char[12] c offset:u32')
        file('RLEFrame',None,'410-413','192','0 width:u16 2 height:u16 4 x:s16 6 y:s16 8 runs')
        if g:
            record('ConfigKey',9,'docs/gameplay.md:2654-2655','0 name:ptr 4 type:u8 5 variable:ptr')
            record('DoorOverlay',0x32e,'docs/scripts/notes_part3.md:126-137','302 other_arena 306 anim_a 30a anim_b 30e threshold:f32 312 flags 316 name0 31a name1 31e name2 322 name3 326 mask_a 32a mask_b','object-relative')
            record('JumpOverlay',0x32e,'docs/scripts/notes_part3.md:139-146','302 p0 306 dz 30a p1 30e yaw','object-relative')
            record('WeakPartsOverlay',0x32e,'docs/scripts/notes_part1.md:166','302 prefix 306 length 30e hp:u16[8] 31e max_hp:u16[8]','object-relative')
            record('BSPNode',44,'docs/bsp.md:21-33','0 plane:f32[4] 10 negative:s16 12 positive:s16 14 front_count:u16 16 front_first:s16 18 back_count:u16 1a back_first:s16 1c bitset_offset 20 unknown 24 positive_objects 28 negative_objects','file/runtime')
            record('matdef',56,'docs/animated_textures.md:5-18','0 width_log2 4 width 8 height c flags 10 width_mask 18 complement 1c value 20 scale:f32 24 pixels 28 name:char[8] 34 d3d_texture')
            record('Sample',24,'docs/sound.md:14-26','0 next 4 flags 8 volume c rate 10 buffer 14 name')
            record('Voice',72,'docs/sound.md:42-55','8 update_flags 9 fixed a position_mode b state c handle 10 position_ptr 14 matrix 18 position 24 previous_distance 28 sample 2c buffer 30 base_volume 34 pitch 38 unused_parameter 3c volume 40 pan 44 frequency')
            record('Effect',0x1aa,'docs/engine.md:957-966','20 x 30 y 40 z 44 spin_matrix a0 scale a4 animation_speed 18a velocity 196 life')
            record('Model',0x88,'docs/scripts/notes_part1.md:115,201, notes_part3.md:83','0 name 10 animated_texture 18 animated_count 1c part_count 20 parts')
            record('ModelPart',0x5c,'docs/scripts/notes_part1.md:115','0 name 44 bounds')
            record('Projectile',0xfc,'docs/scripts/notes_part1.md:197','20 position d0 kind')
            record('InventorySlot',0x24,'docs/scripts/notes_part1.md:198','0 type 4 count')
            record('Hotspot',36,'docs/scripts/notes_part2.md:209','0 type:u32 4 id:u32 8 weight:u32 c x:f32 10 y:f32 14 z:f32')
            file('DTISettings',None,'54-66','','0 initial_arena:u32 4 position:f32[3] 10 yaw:f32 14 above 18 below 1c horizon 20 x_offset 24 width 28 height 2c second_colours:s32[2] 34 glass_rgba:u32[4][4]')

    dump(r+'_types.json',dict(exe='SLES_005.99' if r=='recomp' else d3d,kind='reconstructed label',units='bytes',partial=True,types=types))
    return len(types)

# Descriptive handles assigned here from the ports' prose. No asserted source spelling.
hints="""491f34 climb_height
491f74 climb_offset
4940f0 camera_search_height
4945c8 doorway_extension
4945d0 hatch_offset
49798c ledge_reach
49799c ledge_yaw_adjust
5739b0 camera_tracking_ticks
573b8c ledge_state
573c3c fire_ticks
573c40 on_target_ticks
573c44 rounds_fired
573c50 enemies_created
573c54 enemies_killed
574274 town_duration
57ece4 message_zoom
581c28 palette_remap
490030 level_order
490ca4 named_parts
490d1c haze_blend
490d7c wobble
490db4 camera_arena
490db8 climb
490e4c camera_keys
491b78 score_rows
491bd8 score_rows_2
491c38 enemy_types
491ccc colour_ramp
491d64 trail_width
491d7c edge_columns
491dd8 edge_table_end
491ddc plane_parts
491e48 alternate_target
491e4c mortar_frames
491f24 mortar_extents
492030 jump_speeds
492074 jump_speeds_2
4920e0 immediate_pickups
4921ac item_types
4d4e30 sweep_state_start
4d4eb4 sweep_state_end
4d5358 shatter_direction
4d5374 shatter_position
5014d4 turn_axis
5014ec turn_input
520860 fade_level
5209b8 wind_level
5209c8 fall_palette
5736a4 palette_subset
573910 camera_roll
573918 camera_pitch
57391c zoom
5739cc previous_position
573a1c platform_z
573a20 foot_offset
573a38 firing
573a48 airborne_ticks
573a60 sniper_mode
573a68 second_arena
573a6c second_active
573a8c locked_object
573aa8 camera_shake
573aec alarm_ticks
573b0c movement_or_cursor
573b1c pitch_adjust
573b20 knockdown
573b60 level_over
573b68 white_flash
573b70 red_flash
573b7c pivot_height
573b84 platform_object
573bd4 invulnerable_time
573be8 sliding
573bec wind_zone
573bf0 slide_velocity
573c08 push
573c10 floor_triangle
573c20 decoy
573c24 interesting_bomb
573c2c touched_objects
573c30 mount
573c48 hits
573c4c headshots
573c60 cutscene
573c64 bombs
573c74 health_bar_seconds
573c78 health_bar_object
573c98 projectiles
57423e difficulty
574268 level_index
574270 town_ticks
57428c scope_view
5742bc level_select
5742dc effects_detail
5742e8 blink_counter
574304 sky_mode
574324 health
574328 inventory_timer
57432c inventory
5743eb clip_timer
5743ef super_chain_ticks
5743f3 ammo
574407 deaths
57440b air_strike
57440f town_flags
5744d8 glass_rgba_or_stream_alpha
57ece0 message_time
57ecf0 message_queue
57fc40 scratch_object
57ff74 roll_set
599920 cutscene_camera
599940 cutscene_camera_end"""
godot_hints="""4913d0 configuration_keys
4d1b58 sound_mode
4d1b90 active_voices
4d1bd8 free_voices
4d2e20 loaded_samples
4d2e24 free_samples
520a84 model_table
540b20 software_glass_lut
5414d8 ripple_frame
54ec94 second_sky_offset
54ec98 second_sky_offset_2
5739f4 player_bounds
573a0c player_arena
573b00 disable_neighbour_test
573b4c script_variables
573b5c script_flags
573c80 teleport
573c94 free_objects
573f8c free_fans
574262 game_state
5742b8 cheat_mode
5742f8 debug_enabled
5743e0 inventory_count
574420 FONTSML
574424 FONTBIG
57ec34 arena_write_cursor
57ec40 arena_bytes_remaining
57fc30 target_yaw
57fc34 target_position
580000 sound_buffers
40c93f software_dispatch_site
47a770 software_mirror
412970 software_glass_fill
46e940 software_ripple
4081a4 palette_lut
440d4c opcode_table
441140 opcode_dispatch_site
45a0f7 opcode_default_site
45a16d opcode_end_site"""
def enrich(r,rows,a,d):
    # Use common hints only where the cited port actually mentions the VA.
    mapping={int(l.split()[0],16):l.split()[1] for l in (hints+('\n'+godot_hints if r=='godot' else '')).splitlines()}
    for x in rows:
        v=int(x[0],16)
        if not x[1] and v in mapping:
            x[1]=mapping[v];x[4]='guessed';x[6]='survey shorthand for prose, verify context'
    if r!='godot':return
    for s,l in lines(r):
        if not s.startswith('docs/gameplay.md:'):continue
        i=int(s.split(':')[1])
        if i in (674,675,676,679,680,681,682,684,685):
            rows.append([hx(int(rx.search(l)[1],16)),l.split(chr(96))[1],d3d,s,'reconstructed label','','local notation in snowboard table, not a symbol'])
    keys=[]
    for i in range(95):
        addr=0x4913d0+i*9
        ptr,t,v=struct.unpack('<IBI',d.at(addr,9))
        name=d.at(ptr,80).split(b'\0')[0].decode('ascii')
        assert name.isalnum() and t<=4 and 0x573fb4<=v<=0x57425a
        keys.append([i,hx(addr),hx(ptr),name,t,hx(v)])
        rows.append([hx(v),name,d3d,'docs/gameplay.md:2654-2670 | MDKD3D.EXE '+hx(addr),'reconstructed label','','verified config key spelling and variable pointer, not a debug symbol'])
    assert d.at(addr+9,9)==bytes(9)
    table('godot_config_keys.csv','index record key_va name type_tag variable_va',keys)
    rows.sort(key=lambda x:(x[0],x[1]))


def neighbours(r,a):
    # Modern identifiers aid lookup only. Do not equate any port declaration with an original.
    files={};found=[]
    for v,b in sorted(a.items()):
        if v in (0x4e4942,0x400000):continue
        for src,_,m in b:
            p,num=src.split(':');i=int(num)
            if not p.startswith(('game/','mdk/','src/')):continue
            if p not in files:files[p]=read(repos[r]/p).splitlines()
            for j,line in enumerate(files[p][i-1:i+6],i):
                l=line.strip()
                if not l or l.startswith(('//','#')):continue
                if p.endswith('.gd'):
                    match=re.match(r'(?:static )?(?:func|var|const|class|class_name)\s+(\w+)',l)
                else:
                    match=re.match(r'(?:(?:static|virtual|constexpr|inline|const|extern|explicit|mutable)\s+)*(?!(?:if|else|return|case|for|switch|using|throw|while|namespace)\b)[\w:]+(?:<[^;(){}=]+>)?[*&]?\s+([\w:]+)\s*(?:\(|=|;|\{)',l)
                if match:found.append([hx(v),src,match[1],f'{p}:{j}','lexical neighbour only'])
                break
    table(r+'_port_context.csv','address reference modern_identifier declaration scope',found)
    return len(found)

def probes(pc):
    rows=[];d=pc[d3d]
    # The string VAs are discovered from the specified D3D functions, except for the explicitly cited constants.
    checks=[
        ('godot','tools/ghidra/names.txt:15',0x40a2d0,0x40a2ed,b'debug.err\0'),
        ('godot','tools/ghidra/names.txt:26',0x41b0c0,0x41b1af,b'%s\\TRAVSPRT.BNI\0'),
        ('godot','docs/sound.md:14-17',0x403a7c,0x403b57,b'Duplicate sound %s\0'),
        ('godot','docs/sound.md:14-17',0x403a7c,0x403b79,b'Out of sound samples\0'),
        ('godot','docs/scripts/notes_part3.md:252',0x41a1ac,0x41a1f4,b'BSPShow %s not found\0'),
        ('godot','docs/scripts/notes_part1.md:169',0x440300,0x440331,b'Gosub underflow on %s ID %d\0'),
        ('godot','docs/scripts/notes_part1.md:169',0x440300,0x440360,b'Gosub overflow on %s ID %d\0'),
        ('godot','docs/scripts/notes_part1.md:47-55',0x440bc8,0x440d1d,b'Alien %s looped %d commands, off %lx\0'),
        ('godot','docs/scripts/notes_part1.md:47-55',0x45a0f7,0x45a116,b'%s %s Unknown command opcode %d %lx\0'),
        ('godot','docs/scripts/notes_part3.md:207',0x45ca88,0x45cad5,b'ENEMY name %s not found\0'),
        ('godot','docs/engine.md:1135-1136',0x405900,0x40595b,b'body\0'),
        ('godot','docs/gameplay.md:2214',0x42c5f0,0x42c961,b'pxxyhccixyiisjn\0'),
        ('sdl','src/game/menu/SavePrompt.h:20',0x42b75c,0x42ba96,b'SV_ASK\0')]
    for repo,src,v,field,data in checks:
        target={0x40595b:0x4932ec,0x42c961:0x4956d0}.get(field,u(d.at(field),0))
        for e,img in pc.items():
            w=u(img.at(field),0)
            rows.append([repo,src,hx(v),hx(field),hx(target),data[:-1].decode(),e,hx(w),img.data.count(data),int(img.at(target,len(data))==data),int(w==target and img.at(w,len(data))==data)])
    table('strings.csv','repo source claimed_code_va d3d_operand_va d3d_string_va literal exe observed_dword occurrences same_string_va same_xref_and_string',rows)
    other=[]
    for src,field,v,data in [
        ('godot/docs/sound.md:131',0x403624,0x4930f8,struct.pack('<d',20)),
        ('godot/docs/sound.md:131',0x403718,0x493100,struct.pack('<d',250)),
        ('godot/docs/sound.md:131',0x40373d,0x493108,struct.pack('<d',1/230)),
        ('godot/docs/scripts/notes_part1.md:35-39',0x440c70,0x491e24,b''),
        ('godot/docs/scripts/notes_part1.md:49-55',0x441168,0x440d4c,b''),
        ('sdl/src/game/scripts/ScriptRuntime.h:370-371',0x41d67b,0x573a6c,b''),
        ('sdl/src/game/scripts/ScriptRuntime.h:370-371',0x41d683,0x573a68,b'')]:
        for e,img in pc.items():
            w=u(img.at(field),0)
            other.append([src,hx(field),hx(v),data.hex(),e,hx(w),img.at(v,len(data)).hex(),int(v==w and img.at(v,len(data))==data)])
    table('operands.csv','source d3d_operand_va target expected_f64_hex exe observed_pointer observed_f64_hex hit',other)
    # Static windows start at decoded instruction boundaries. No binary execution.
    windows=[(0x4794dd,0x479501),(0x40595a,0x405974),(0x42c960,0x42c97b),(0x428cf0,0x428cfc),
      (0x417450,0x417480),(0x41ab2c,0x41ab67),(0x4491be,0x4491f6),(0x45da90,0x45dad5),
      (0x4310cc,0x431117),(0x403a7c,0x403aca),(0x403b55,0x403b8b),(0x403c38,0x403c68),(0x43a040,0x43a0b8),
      (0x402ed8,0x402f08),(0x402d5c,0x402d96),(0x402db0,0x402e39),(0x402eca,0x402ed5),
      (0x43c7dc,0x43c88a),(0x440bc8,0x440bf9),(0x440c4f,0x440d4c),(0x441140,0x44116d),(0x45a0f7,0x45a181),
      (0x43bddf,0x43bdf0),(0x45fd4c,0x45fda0),(0x45fe0b,0x45fe47),(0x45fe85,0x45fe9a),(0x4793c0,0x4793d8),
      (0x423540,0x4235b4),(0x40a2d0,0x40a31f),(0x41d659,0x41d6ec),(0x45ca88,0x45cafe),(0x4797c0,0x4797dd),
      (0x440300,0x440384),(0x41a1ac,0x41a216),(0x4081a4,0x4081ee),(0x403622,0x403628),(0x403716,0x403741),
      (0x42ba95,0x42ba9a),(0x41b1ae,0x41b1b3)]
    ins=[]
    for img,pairs in [(d,windows),(pc[soft],[(0x40c93f,0x40c9ba)])]:
        for lo,hi in pairs:
            for a,b,c,o in img.dis(lo,hi-lo):ins.append([img.name,hx(a),img.at(a,b).hex(),c,o])
    table('evidence.csv','exe va bytes instruction operands',ins)
    sites=[
      (0x41ab41,0x417450,'EAX=first vector EDX=first+12','x87 ST0 immediately stored and compared'),
      (0x4491eb,0x45da90,'EAX=operation and three stacked floats, EAX result stored','callee ret 0xc at 45daae'),
      (0x4310fd,0x403a7c,'EAX=record/name EDX=base+offset EBX=zero-extended volume ECX=zero-extended flags','no stack args, saves ESI EDI EBP'),
      (0x403aa0,0x403c38,'EAX=name, EAX tested on return','EDX still holds WAV, saves EBX ECX EDX EBP'),
      (0x403c4f,0x43a040,'EAX=stored name EDX=query, EAX boolean','ECX still list node, EBX saved, EAX and EDX advanced'),
      (0x402ee1,0x402d5c,'EAX=sample','saves EBX ECX EDX EBP, wrapper reuses three args'),
      (0x402efa,0x402db0,'EAX=handle EDX=sample EBX=flags ECX=position copy, five dwords forwarded right to left','ret 0x14 at 402dd0 and 402ed2, wrapper ret 0x14 at 402f05'),
      (0x43c875,0x440bc8,'EAX=object, caller retains EDX','EBX ECX EDX ESI EDI EBP restored at 45a177'),
      (0x43bde2,0x45fd4c,'EAX=arena, EAX result tested','EBX ECX EDX ESI EDI EBP restored on success'),
      (0x45fe21,0x4793c0,'EAX=object EDX=0 EBX=0x32e','ECX retained, EAX restored'),
      (0x423577,0x47a40f,'EAX=buffer EDX=1 EBX=chunk ECX=file','caller uses ESI chunk length after call'),
      (0x440d28,0x479511,'variadic, five stack dwords','caller add esp,0x14')]
    for v,t,_,_ in sites:
        assert any(e==d3d and a==hx(v) and c=='call' and o==hex(t) for e,a,b,c,o in ins)
    table('call_sites.csv','call_va target_va arguments_and_result preservation_or_cleanup',([hx(v),hx(t),args,note] for v,t,args,note in sites))
    table('level_order.csv','exe table_va observed_six_dwords exact',([e,hx(0x490030),' '.join(map(str,struct.unpack('<6I',img.at(0x490030,24)))),int(img.at(0x490030,24)==struct.pack('<6I',7,6,3,4,8,5))] for e,img in pc.items()))
    return dict(string_hits={e:sum(x[-1] for x in rows if x[6]==e) for e in pc},operand_hits={e:sum(x[-1] for x in other if x[4]==e) for e in pc},call_sites=len(sites))
if __name__=='__main__':
    pc={e:Image(e) for e in exes}
    summary=index(pc)
    summary['checks']=probes(pc)
    for r in repos:summary[r]['layouts']=types(r)
    for line in read(repos['godot']/'tools/ghidra/names.txt').splitlines():
        if line.startswith(('func ','data ')):
            t,va,n,*args=line.split()
            f='godot_functions.csv' if t=='func' else 'godot_globals.csv'
            assert hx(int(va,16))+','+n+',' in read(out/f)
    for r in repos:
        for t in json.loads(read(out/(r+'_types.json')))['types']:
            offsets=[m['offset'] for m in t['members']]
            assert offsets==sorted(set(offsets)) and (t['size'] is None or max(offsets)<t['size'])
    claims=[[v.strip() for v in l.strip('|').split('|')] for l in read(out/'claims.md').splitlines() if l.startswith(('| godot |','| sdl |','| recomp |'))]
    assert all(len(row)==5 for row in claims)
    summary['claims']=dict(collections.Counter(row[2] for row in claims))
    table('claims.csv','repo source status claim evidence_or_next_check',claims)
    dump('summary.json',summary)
    print(json.dumps({k:v for k,v in summary.items() if k not in ('ps1','images','revisions')},indent=2))

