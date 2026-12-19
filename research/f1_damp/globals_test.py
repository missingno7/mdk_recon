"""One independently named global at a time, against full rebased TUs. Run in the repo root.
The score is bsearch_try's unmodified score, unknown symbols may be ignored.
The access map uses field offsets and the original PC targets. It is not a symbol fixture."""
from pathlib import Path
import sys, os, re, csv, subprocess, json, collections
import local
from survey import base, slots, cases
import bsearch

HERE=Path(__file__).parent
D=Path('build/f1_damp/gt')
TU='src/main/tr_damp.c'
VA=0x46ac4c
TARGET='DAMP_ControlSnowBoard_=0046ac4c'
# body expression, type, separate name, address, Mac base and offset, first Mac use
table="""TICKS int g_frame_ticks 491e18 r28+04 0138
DT float g_frame_dt_ticks 491e20 r28+0c 01b8
SECONDS float g_frame_dt 491e24 r28+10 0664
control.snow_turn_speed float turn_input 5014ec r29+48 0124
control.snow_move_speed float snow_move_speed 5014f0 r29+4c 03d4
control.jump int control_jump 50152c r29+88 0b9c
control.fire int control_fire 501534 r29+90 0d44
VIEW.vup_ang float camera_roll 573910 r30+24 1154
damp_loc.pos.x float damp_pos_x 5739c0 r31+00 0518
damp_loc.pos.y float damp_pos_y 5739c4 r31+04 051c
damp_loc.pos.z float damp_pos_z 5739c8 r31+08 0be4
damp_loc.vpn float damp_vpn 5739f0 r31+30 10cc
damp_loc.arena arena_struct* damp_arena 573a0c r31+4c 078c
damp_loc.firing int damp_firing 573a38 r31+78 0d68
damp_loc.zvel float damp_zvel 573a3c r31+7c 0668
damp_loc.jumping int damp_jumping 573a4c r31+8c 05c8
damp_loc.landing int damp_landing 573a54 r31+94 0bd8
damp_loc.newturnhyst int damp_newturnhyst 573a58 r31+98 0134
damp_loc.arenashow arena_struct* damp_arenashow 573a68 r31+a8 07ac
damp_loc.animframe int damp_animframe 573a78 r31+b8 0c14
damp_loc.animpri int damp_animpri 573a80 r31+c0 0c18
damp_loc.mat_loading int damp_mat_loading 573b00 r31+140 07b8
damp_loc.forward float movement_or_cursor 573b0c r31+14c 0360
damp_loc.side float damp_side 573b10 r31+150 037c
damp_loc.standface Triangle* on_floor 573c10 r31+250 05bc
STAND_PLANE Plane3D* damp_standplane 573c14 r31+254 05d4
damp_loc.targetvpn float damp_targetvpn 573c28 r31+268 0108
damp_loc.aliencoll alien_data* touched_objects 573c2c r31+26c 11bc
damp_loc.controlalien alien_data* damp_controlalien 573c30 r31+270 0068
damp_loc.draw_flags int draw_flags 573c34 r31+274 00f8
GAME_STATE.no_die int no_die 5742e0 r3+84 005c
player.health int player_health 574324 r3+00 0030
damp_loc.pos Point3D damp_position 5739c0 r31+00 0518
board_airtime int probe_airtime 4920d4 r2-6588 0c64
next_damp_animpri int probe_newpri 57ff70 r2-6570 00b8
roll_set int probe_roll 57ff74 r2-6568 114c
next_damp_anim int probe_newanim 57ff78 r2-656c 00b4"""
rows=[line.split() for line in table.splitlines()]
fields=Path('src/include/fields.h').read_text('latin1')
def declared(name):return bool(re.search(r'\bextern [^;]*\b'+name+r';',fields))
def token(expr):return r'\b'+re.escape(expr)+r'\b'
def expressions(body):
    # Expand only macros that hide a global access, with all original parentheses.
    p='(((point).x - damp_loc.pos.x) * ((point).x - damp_loc.pos.x) + ((point).y - damp_loc.pos.y) * ((point).y - damp_loc.pos.y))'
    return body.replace('DIST2_XY(point)',p).replace('BOARD_STEER','PATH_STATE(damp_loc.controlalien).pathangle')
def variant(body,row):
    expr,typ,name,*_=row
    b=expressions(body) if expr.startswith('damp_loc.pos') or expr=='damp_loc.controlalien' else body
    isfield=declared(name)
    b,n=re.subn(token(expr),'FIELD('+name+')' if isfield else name,b)
    assert n and not re.search(token(expr), expressions(b)),expr
    if not isfield:
        b=b[:1]+'\n    extern '+typ.replace('*',' *')+('' if typ.endswith('*') else ' ')+name+';'+b[1:]
    return b,n
def bodies():
    src=Path(TU).read_text('latin1')
    b=src.split('void DAMP_ControlSnowBoard(void)\n')[1].split('\n}',1)[0]+'\n}'
    yield 'near',base('prior')
    yield 'ps',base()
    yield 'src',b
    yield 'roll',next(x for k,x in cases() if k=='roll')
    yield 'bank',next(x for k,x in cases() if k=='bank_up')
def path(label,i):return D/f'{label}{i:02}.c'
def prepare(label,body):
    assert 'FIELD(' not in body
    copy=slots.full_text(body)
    path(label,0).write_bytes(copy.encode('latin1'))
    alts=[]
    for i,r in enumerate(rows,1):
        v,n=variant(body,r)
        path(label,i).write_bytes(slots.full_text(v).encode('latin1'))
        alts.append(v)
    # Full replacement per variant, even when several occurrences are inside macros.
    (D/(label+'.py')).write_text("from pathlib import Path\n"
        "def read(i):\n"
        "    t=Path('build/f1_damp/gt/"+label+"%02d.c'%i).read_text('latin1')\n"
        "    return t.split('void DAMP_ControlSnowBoard(void)\\n')[1].split('\\n}',1)[0]+'\\n}'\n"
        "V=[[(read(0),read(i))] for i in range(1,"+str(len(alts)+1)+")]\n")
def score(label):
    cmd=[sys.executable,'research/f1_damp/local.py','tools/bsearch_try.py',TU,TARGET,str(path(label,0)),'--spec',str(D/(label+'.py'))]
    p=subprocess.run(cmd,capture_output=True,text=True)
    (D/(label+'.log')).write_text(p.stdout+p.stderr)
    matches=re.findall(r'(?m)^ *(\d+) score +(\d+) bytes +(\d+) dist +(\d+) size (\d+)/4684',p.stdout)
    out={int(i):tuple(map(int,(s,b,d,l))) for i,s,b,d,l in matches}
    if p.returncode or len(out)!=len(rows)+1:
        print(p.stderr[-600:], [s[:80] for s in p.stdout.splitlines() if 'does not compile' in s])
        raise ValueError((label,len(out)))
    print(label,'base',out[0], 'all',collections.Counter(out.values()),flush=True)
    return out
def dump(file,records):
    with open(file,'w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=records[0].keys(),lineterminator='\n')
        w.writeheader();w.writerows(records)
def run():
    assert Path(os.environ['MDK_SCRATCH']).resolve()==local.LANE
    D.mkdir(parents=True,exist_ok=True)
    bases=dict(bodies())
    for name,b in bases.items():prepare(name,b)
    for k,s in [('near',''),('ps','_ps1')]:
        assert path(k,0).read_bytes()==Path('candidates/f1_damp/near/0046ac4c'+s+'.c').read_bytes()
    u=bsearch.Unit(TU,path('ps',0),slots.PUB,VA)
    records=[]
    used=set()
    for i,(expr,typ,alias,va,mac,pc) in enumerate(rows,1):
        a=int(va,16)
        access=[k for k,v in u.goal.items() if a<=v<a+(12 if typ=='Point3D' else 4)]
        assert access,(expr,va)
        used.update(u.goal[k] for k in access)
        status='fields.h' if declared(alias) else 'test extern'
        known=u.names.get('_'+alias)
        assert not known or known==a,(expr,known)
        records.append(dict(id=i,expression=expr,pc_va=f'{a:08x}',type=typ,alias=alias,declaration=status,
                    kind='existing scalar' if i>33 else 'aggregate control' if i==33 else 'member',
                    in_search_catalog=int(known is not None),mac_base=mac,mac_pc='+'+pc,
                    references=len(access),pc_fixup_offsets=' '.join(f'{k:04x}' for k in access)))
    print('Global targets',len(used),'Other data targets',sorted(hex(v) for v in set(u.goal.values())-used if 0x490000<=v<0x600000 and not 0x49758c<=v<0x497bc4),flush=True)
    dump(HERE/'global_access.csv',records)
    results=[]
    for label in bases:
        a=score(label)
        for i in sorted(a):
            s,b,d,l=a[i]
            results.append(dict(body=label,id=i,alias=rows[i-1][2] if i else 'original',score=s,bytes=b,distance=d,size=l))
        dump(D/'scores.csv',results)
if __name__=='__main__':run()
