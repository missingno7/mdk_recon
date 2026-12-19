"""Trace today's TU, replacing fields with diagnostic externs only in the target."""
from pathlib import Path
import slots, whatif, sys, re, json, hashlib, collections
from concurrent.futures import ThreadPoolExecutor
from tiesearch import Problem
D=Path('build/f1_damp')
P=D/'check'
P.mkdir(exist_ok=True)
def base(name='ps'):
    suffix='_ps1' if name == 'ps' else ''
    p=Path('candidates/f1_damp/near') / ('0046ac4c'+suffix+'.c')
    t=p.read_text('latin1')
    return t.split('void DAMP_ControlSnowBoard(void)\n')[1].split('\n}',1)[0]+'\n}'
def prepare(body,name):
    text=slots.full_text(body)
    p=P/(name+'.c')
    p.write_bytes(text.encode('latin1'))
    return p
def signature(p):
    r, got, work=slots.run(p)
    q=Problem(str(p))
    m=slots.metrics(got)
    shape=''.join('b' if k[2]==1 else 's' if k[2]==2 else '4' if k[2]==4 else '8' if k[2]==8 else 'p' if k[2]==12 else 'P' for k in q.late+q.C+q.tail)
    sig=lambda a:hashlib.sha1(str(a).encode()).hexdigest()[:6]
    v=q.m
    raw=[(k[2],v.sav[0][k]) for k in v.in0]
    return (p.stem,work.name,len(q.late),len(q.C),len(q.tail),len(q.r['before']),sig(raw),sig(shape),sig(got),m['regions'],m['ebp'],m['lcs'])
def fields():
    g={'player.health':'int','GAME_STATE.no_die':'int','VIEW.vup_ang':'float','DT':'float','TICKS':'int','SECONDS':'float'}
    for n in ('snow_move_speed','snow_turn_speed','jump','fire'):
        g['control.'+n]='int' if n in ('jump','fire') else 'float'
    for n in sorted(set(re.findall(r'damp_loc\.(\w+)',base()))):
        g['damp_loc.'+n]=dict(arena='arena_struct *',arenashow='arena_struct *',controlalien='alien_data *',aliencoll='alien_data *',pos='Point3D',standface='Triangle *').get(n,'float' if n in 'targetvpn forward side vpn zvel'.split() else 'int')
    g['STAND_PLANE']='Plane3D *'
    return g
def sep(body,keys):
    h=''
    for k in keys:
        v=fields()[k]
        x='test_'+k.replace('.','_')
        h+='\n    extern '+v+' '+x+';'
        body=re.sub(r'\b'+re.escape(k)+r'\b',x,body)
    return body[:1]+h+body[1:]
def cases():
    ps=base()
    yield 'ps',ps
    yield 'prior',base('prior')
    yield 'inline',ps.replace("dx = 1.f / DT;\n                    oldx *= dx;\n                    oldy *= dx;", "oldx *= 1.f / DT;\n                    oldy *= 1.f / DT;")
    yield 'division',ps.replace("dx = 1.f / DT;\n                    oldx *= dx;\n                    oldy *= dx;", "oldx /= DT;\n                    oldy /= DT;")
    yield 'short',ps.replace('pathpause = (int)t;', 'pathpause = (short)t;')
    yield 'unset_bank',ps.replace('target_vup = 0,', 'target_vup,')
    yield 'roll',ps.replace('VIEW.vup_ang -= SECONDS', 'VIEW.vup_ang = VIEW.vup_ang - SECONDS')
    yield 'roll_plus',ps.replace('VIEW.vup_ang += SECONDS', 'VIEW.vup_ang = VIEW.vup_ang + SECONDS')
    yield 'bank_up',ps.replace('VIEW.vup_ang -= SECONDS', 'VIEW.vup_ang = VIEW.vup_ang - SECONDS').replace('BOARD_MIN) {\n            damp_loc.forward -= sine','BOARD_MIN) {\n            damp_loc.forward = damp_loc.forward - sine')
    yield 'both_slopes',ps.replace('damp_loc.forward -= sine','damp_loc.forward = damp_loc.forward - sine')
    yield 'air_local',ps.replace('board_airtime','timeofffloor').replace('    if (onfloor) {\n        if (timeofffloor', '    {\n    static int timeofffloor = 0;\n    if (onfloor) {\n        if (timeofffloor').replace('    if (control.fire &&', '    }\n    if (control.fire &&')
    yield 'anim_struct',ps[:1]+'\n    extern struct { int newanim, newpri; } anim_globals;\n'+ps[1:].replace('next_damp_animpri','anim_globals.newpri').replace('next_damp_anim','anim_globals.newanim')
    yield 'anim_roll',ps[:1]+'\n    extern struct { int newanim, newpri, roll; } anim_globals;\n'+ps[1:].replace('next_damp_animpri','anim_globals.newpri').replace('next_damp_anim','anim_globals.newanim').replace('roll_set','anim_globals.roll')
    for k in fields():
        yield k,sep(ps,[k])
    for key,pat in [('frate','DT|SECONDS|TICKS'),('player','damp_loc\\..*|STAND_PLANE'),('input','control\\..*'),('all','.*')]:
        yield key,sep(ps,[k for k in fields() if re.fullmatch(pat,k)])
    for key in ['ps','prior']:
        for mask in range(1,8):
            yield key+'t'+str(mask),sep(base(key),[k for i,k in enumerate(['DT','SECONDS','TICKS']) if mask>>i&1])
def trial(item):
    key, b=item
    try:
        return signature(prepare(b,key))
    except SystemExit as exc:
        return (key,'failed',str(exc)[-200:])
def collect(it):
    with ThreadPoolExecutor(4) as pool:
        for x in pool.map(trial,it):print(*x,flush=True)
if __name__=='__main__': collect(cases())
