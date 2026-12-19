"""Body generator for calc_camera hypotheses. gen(opts) -> body text with 119 newlines."""
import itertools, sys

def gen(o):
    g = lambda k, d: o.get(k, d)
    L = []
    A = L.append
    zd = g('zd', 'zdiff')
    lv = 'lookval'
    # ---- declarations
    decl = g('decl', 'ps1')
    fl = {
        'ps1': ['costa', 'sinta', 'cosra', 'sinra', 'cosza', 'sinza', 'NX', zd, 'zang', 'hgt', 'sinla', 'cosla', lv],
        'cand': None,
    }
    extra_fn = list(g('fn_extra', []))          # extra function-level floats appended in 'tmp' position
    pos = g('pos', {})                          # name -> 'pre' (before floats) etc.
    if decl == 'cand':
        A('    float lookval, sinla, cosza, sinta%s, nmag;' % g('cand_ht', ', height'))
        A('    Point3D n, v, startpos;')
        A('    float cosra, sinza, hgt, umag, %s, sinra, zang%s;' % (zd, g('cand_hw', ', halfWidth')))
        A('    Point3D u;')
        A('    float cosla, costa;')
    else:
        names = [x for x in g('order', fl['ps1'])]
        nx = g('nx', [])
        out = []
        for x in names:
            if x == 'NX': out += nx
            else: out.append(x)
        out += g('fl_tail', [])
        A('    float ' + ', '.join(out) + ';')
        A('    Point3D ' + ', '.join(g('pts', ['u', 'v', 'n'])) + ';')
        if g('fl_after', []): A('    float ' + ', '.join(g('fl_after', [])) + ';')
    A('')
    A('    if (!damp_loc.sniper_mode && eventState) {')
    A('        BirdsEyeView();')
    A('        damp_loc.lastloc = damp_loc.pos;  return;')
    A('    }')
    A('    if (!damp_loc.sniper_mode) {')
    A('        if (VIEW.vpn_zang != damp_loc.player_arena->normalzang && !VIEW.vpn_zang_changed)')
    A('            VIEW.vpn_zang = damp_loc.player_arena->normalzang * 0.15 + VIEW.vpn_zang * 0.85;')
    A('        else VIEW.vpn_zang_changed = 0;')
    A('    } else VIEW.vpn_zang_changed = 0;')
    A(f'    {zd} = damp_loc.pos.z - damp_loc.lastloc.z;')
    A('    damp_loc.lastloc = damp_loc.pos;')
    A(f'    if ({zd} > 0.5) {zd} = 0.5;')
    A(f'    if ({zd} < -0.5) {zd} = -0.5;')
    A(f'    climb = climb * 0.97 + {zd} * 0.03;')
    A(f'    if (climb < 0 && {zd} >= 0) {{')
    A('        climb += g_timing.g_frame_dt_ticks * 0.02;' if not g('cinc', 0) else '        climb = climb + g_timing.g_frame_dt_ticks * 0.02;')
    A(f'        if (climb > {zd}) climb = {zd};')
    A(f'    }} else if (climb > 0 && {zd} <= 0) {{')
    A('        climb -= g_timing.g_frame_dt_ticks * 0.02;' if not g('cinc', 0) else '        climb = climb - g_timing.g_frame_dt_ticks * 0.02;')
    A(f'        if (climb < {zd}) climb = {zd};')
    A('    }')
    A('    lookval = damp_loc.pitch;')
    A('    if (lookval && VIEW.vpn_zang != damp_loc.player_arena->normalzang) {' if not g('ltest', 0) else '    if (damp_loc.pitch && VIEW.vpn_zang != damp_loc.player_arena->normalzang) {')
    cl = g('clamp', 'ul')
    if cl == 'ul':
        A('        float upper = 90.0f - damp_loc.player_arena->normalzang;')
        A('        if (lookval + VIEW.vpn_zang > upper) lookval = upper - VIEW.vpn_zang;')
        A('        else {')
        A('            float lower = -60.0f - damp_loc.player_arena->normalzang;')
        A('            if (lookval + VIEW.vpn_zang < lower) lookval = lower - VIEW.vpn_zang;')
        A('        }')
    elif cl == 'ul2':          # both declared at block top
        A('        float upper, lower;')
        A('        upper = 90.0f - damp_loc.player_arena->normalzang;')
        A('        if (lookval + VIEW.vpn_zang > upper) lookval = upper - VIEW.vpn_zang;')
        A('        else {')
        A('            lower = -60.0f - damp_loc.player_arena->normalzang;')
        A('            if (lookval + VIEW.vpn_zang < lower) lookval = lower - VIEW.vpn_zang;')
        A('        }')
    elif cl == 'uls':        # upper, sum in block; lower nested
        A('        float upper = 90.0f - damp_loc.player_arena->normalzang, sum = lookval + VIEW.vpn_zang;')
        A('        if (sum > upper) lookval = upper - VIEW.vpn_zang;')
        A('        else {')
        A('            float lower = -60.0f - damp_loc.player_arena->normalzang;')
        A('            if (sum < lower) lookval = lower - VIEW.vpn_zang;')
        A('        }')
    elif cl == 'inl':        # no variables: common subexpressions
        A('        if (lookval + VIEW.vpn_zang > 90.0f - damp_loc.player_arena->normalzang) lookval = 90.0f - damp_loc.player_arena->normalzang - VIEW.vpn_zang;')
        A('        else if (lookval + VIEW.vpn_zang < -60.0f - damp_loc.player_arena->normalzang) lookval = -60.0f - damp_loc.player_arena->normalzang - VIEW.vpn_zang;')
    elif cl == 'inl2':
        A('        if (lookval + VIEW.vpn_zang > 90.0f - damp_loc.player_arena->normalzang)')
        A('            lookval = (90.0f - damp_loc.player_arena->normalzang) - VIEW.vpn_zang;')
        A('        else if (lookval + VIEW.vpn_zang < -60.0f - damp_loc.player_arena->normalzang)')
        A('            lookval = (-60.0f - damp_loc.player_arena->normalzang) - VIEW.vpn_zang;')
    elif cl == 'u_inl':      # upper variable, lower inline
        A('        float upper = 90.0f - damp_loc.player_arena->normalzang;')
        A('        if (lookval + VIEW.vpn_zang > upper) lookval = upper - VIEW.vpn_zang;')
        A('        else if (lookval + VIEW.vpn_zang < -60.0f - damp_loc.player_arena->normalzang) lookval = -60.0f - damp_loc.player_arena->normalzang - VIEW.vpn_zang;')
    elif cl == 'inl_l':
        A('        if (lookval + VIEW.vpn_zang > 90.0f - damp_loc.player_arena->normalzang) lookval = 90.0f - damp_loc.player_arena->normalzang - VIEW.vpn_zang;')
        A('        else {')
        A('            float lower = -60.0f - damp_loc.player_arena->normalzang;')
        A('            if (lookval + VIEW.vpn_zang < lower) lookval = lower - VIEW.vpn_zang;')
        A('        }')
    else:                      # one variable named cl[1], declared where cl[0] says ('fn' or 'blk')
        where, nm = cl
        if where == 'blk': A(f'        float {nm};')
        A(f'        {nm} = 90.0f - damp_loc.player_arena->normalzang;')
        A(f'        if (lookval + VIEW.vpn_zang > {nm}) lookval = {nm} - VIEW.vpn_zang;')
        A('        else {')
        A(f'            {nm} = -60.0f - damp_loc.player_arena->normalzang;')
        A(f'            if (lookval + VIEW.vpn_zang < {nm}) lookval = {nm} - VIEW.vpn_zang;')
        A('        }')
    A('    }')
    A('    VIEW.vpn_ang = 90.0f - damp_loc.vpn;')
    A('    sincosd(VIEW.vpn_ang, &sinta, &costa);')
    A('    zang = VIEW.vpn_zang + lookval - climb * 40.0;')
    A('    if (damp_loc.falling) {')
    A('        fall_pitch = damp_loc.falling * (2.0 / 3.0);')
    A('        if (fall_pitch > 40.0f) fall_pitch = 40.0f;')
    A('    } else {')
    A('        if (fall_pitch > 0.0) fall_pitch = fall_pitch - g_timing.g_frame_dt * 40.0;' if not g('fdec', 0) else '        if (fall_pitch > 0.0) fall_pitch -= g_timing.g_frame_dt * 40.0;')
    A('        if (fall_pitch < 0.0) fall_pitch = 0;')
    A('    }')
    A('    zang += fall_pitch;' if not g('zacc', 0) else '    zang = zang + fall_pitch;')
    A('    sincosd(zang, &sinza, &cosza);')
    A('    VIEW.vpn_final_zang = zang;  VIEW.vpn_final_sin_zang = sinza;  VIEW.vpn_final_cos_zang = cosza;')
    A('    VIEW.vpn.x = -sinta * cosza;  VIEW.vpn.y = -costa * cosza;  VIEW.vpn.z = sinza;')
    pv = g('pivot', 'cand')
    d2p, d2n, cd = {'cand': (lv, lv, zd), 'd2cd': ('d2', 'd2', 'cd'), 'd2': ('d2', 'd2', zd), 'cd': (lv, lv, 'cd')}[pv] if isinstance(pv, str) else pv
    hg = g('hgt', 'hgt')
    A('    if (zang > 0) {')
    if d2p == 'd2' and g('d2decl', 'blk') == 'blk': A('        float d2;')
    A(f'        sincosd(zang, &sinla, &cosla);  {hg} = damp_loc.pivot_height - VIEW.zoff;')
    A(f'        {d2p} = (1.0f - cosla) * 5.0f;')
    A(f'        VIEW.vrp.x = damp_loc.pos.x - sinta * damp_loc.pivot_distance * cosla + {d2p} * sinta;')
    A(f'        VIEW.vrp.y = damp_loc.pos.y - costa * damp_loc.pivot_distance * cosla + {d2p} * costa;')
    A(f'        VIEW.vrp.z = damp_loc.pos.z + {hg} + damp_loc.pivot_distance * sinla;')
    A('    } else {')
    blk = [x for x in ((d2n if d2n == 'd2' and g('d2decl', 'blk') == 'blk' else None), (cd if cd == 'cd' and g('cddecl', 'blk') == 'blk' else None)) if x]
    if g('negorder', 'd2cd') == 'cdd2': blk = blk[::-1]
    if blk: A('        float ' + ', '.join(blk) + ';')
    A(f'        sincosd(zang, &sinla, &cosla);  {hg} = damp_loc.pivot_height - VIEW.zoff;')
    A(f'        {d2n} = 0;')
    A(f'        if (zang < -20) {cd} = (zang + 100.0f) * damp_loc.pivot_distance * (1.0f / 80.0f);')
    A(f'        else {cd} = damp_loc.pivot_distance;')
    A(f'        VIEW.vrp.x = damp_loc.pos.x - sinta * {cd} * cosla + {d2n} * sinta;')
    A(f'        VIEW.vrp.y = damp_loc.pos.y - costa * {cd} * cosla + {d2n} * costa;')
    A(f'        VIEW.vrp.z = damp_loc.pos.z + {hg} + {cd} * sinla;')
    A('    }')
    A('    if (damp_loc.shake) {')
    A('        VIEW.vrp.x += damp_loc.sshakex * 0.2;')
    A('        VIEW.vrp.y += damp_loc.sshakey * 0.2;')
    A('    }')
    A('    sincosd(VIEW.vup_ang + VIEW.vup_off, &sinra, &cosra);')
    A('    VIEW.vup.x = costa * sinra + sinta * cosra * sinza;')
    A('    VIEW.vup.y = -sinta * sinra + costa * cosra * sinza;  VIEW.vup.z = cosra * cosza;')
    hw, ht = g('hw', 'halfWidth'), g('ht', 'height')
    wd = g('wdecl', None)        # block declaration for width vars
    ind = '    '
    if wd:
        A('    {'); A('        float ' + ', '.join(wd) + ';'); ind = '        '
    if not hw.startswith('('): A(f'{ind}{hw} = VIEW.width * 0.5f;')
    A(f'{ind}if (GAME_STATE.scope_view) {{')
    A(f'{ind}    camera.scale[0] = 1.0 / {hw};')
    if ht: A(f'{ind}    {ht} = VIEW.width * 280.0f * (1.0f / 384.0f);'); A(f'{ind}    camera.scale[1] = 1.0 / ({ht} * 0.5);')
    else: A(f'{ind}    camera.scale[1] = 1.0 / (VIEW.width * 280.0f * (1.0f / 384.0f) * 0.5);')
    A(f'{ind}}} else {{')
    A(f'{ind}    camera.scale[0] = 1.0 / {hw};')
    if ht: A(f'{ind}    {ht} = VIEW.width * 360.0f * (1.0f / 600.0f);'); A(f'{ind}    camera.scale[1] = 1.0 / ({ht} * 0.5);')
    else: A(f'{ind}    camera.scale[1] = 1.0 / (VIEW.width * 360.0f * (1.0f / 600.0f) * 0.5);')
    A(f'{ind}}}')
    if wd: A('    }')
    A('    camera.scale[2] = -1;')
    A('    n = VIEW.vpn;')
    A('    CROSS(u, VIEW.vup, VIEW.vpn);')
    A('    CROSS(v, n, u);')
    A('    v.x = -v.x;  v.y = -v.y;  v.z = -v.z;')
    A('    if (detail_toggle && !damp_loc.pitch) camera_check_walls(&VIEW.vrp, &n);')
    if g('orth', 0): A('    VIEW.orth_mat[0][0] = u.x * camera.scale[0];  VIEW.orth_mat[0][1] = u.y * camera.scale[0];  VIEW.orth_mat[0][2] = u.z * camera.scale[0];')
    else: A('    VIEW.orth_mat[0][0]=camera.scale[0]*u.x;  VIEW.orth_mat[0][1]=camera.scale[0]*u.y;  VIEW.orth_mat[0][2]=camera.scale[0]*u.z;')
    pj = g('proj', None)
    P = (lambda i, v: '-DOT(%s, VIEW.vrp)' % v) if not pj else (lambda i, v: pj[i])
    def PA(i, v):
        if pj and (len(pj) < 4 or pj[3] == 'stmt'): A('    %s = -DOT(%s, VIEW.vrp);' % (pj[i], v))
    PA(0, 'u')
    A(('    VIEW.orth_mat[0][3] = camera.scale[0] * %s;' if not g('orth3', 0) else '    VIEW.orth_mat[0][3] = %s * camera.scale[0];') % P(0, 'u'))
    if g('orth', 0): A('    VIEW.orth_mat[1][0] = v.x * camera.scale[1];  VIEW.orth_mat[1][1] = v.y * camera.scale[1];  VIEW.orth_mat[1][2] = v.z * camera.scale[1];')
    else: A('    VIEW.orth_mat[1][0]=camera.scale[1]*v.x;  VIEW.orth_mat[1][1]=camera.scale[1]*v.y;  VIEW.orth_mat[1][2]=camera.scale[1]*v.z;')
    PA(1, 'v')
    A(('    VIEW.orth_mat[1][3] = camera.scale[1] * %s;' if not g('orth3', 0) else '    VIEW.orth_mat[1][3] = %s * camera.scale[1];') % P(1, 'v'))
    if g('orth', 0): A('    VIEW.orth_mat[2][0] = n.x * camera.scale[2];  VIEW.orth_mat[2][1] = n.y * camera.scale[2];  VIEW.orth_mat[2][2] = n.z * camera.scale[2];')
    else: A('    VIEW.orth_mat[2][0]=camera.scale[2]*n.x;  VIEW.orth_mat[2][1]=camera.scale[2]*n.y;  VIEW.orth_mat[2][2]=camera.scale[2]*n.z;')
    PA(2, 'n')
    A(('    VIEW.orth_mat[2][3] = camera.scale[2] * %s;' if not g('orth3', 0) else '    VIEW.orth_mat[2][3] = %s * camera.scale[2];') % P(2, 'n'))
    mg = g('mags', ['vmag'])
    A('    {')
    if mg: A('        float ' + ', '.join(mg) + ';')
    A('        umag = sqrt(DOT(u,u));  vmag = sqrt(DOT(v,v));  nmag = sqrt(DOT(n,n));')
    A('        VIEW.norm_mat[0][0]=u.x*umag;  VIEW.norm_mat[0][1]=u.y*umag;  VIEW.norm_mat[0][2]=u.z*umag;')
    A('        VIEW.norm_mat[0][3] = %s * umag;' % P(0, 'u'))
    A('        VIEW.norm_mat[1][0]=v.x*vmag;  VIEW.norm_mat[1][1]=v.y*vmag;  VIEW.norm_mat[1][2]=v.z*vmag;')
    A('        VIEW.norm_mat[1][3] = %s * vmag;' % P(1, 'v'))
    A('        VIEW.norm_mat[2][0]=n.x*nmag;  VIEW.norm_mat[2][1]=n.y*nmag;  VIEW.norm_mat[2][2]=n.z*nmag;')
    A('        VIEW.norm_mat[2][3] = %s * nmag;' % P(2, 'n'))
    A('    }')
    A('    if (damp_loc.sniper_mode && damp_loc.snipergo) {')
    A('        VIEW.defwidth = 1.0f;  VIEW.size[0] = 384;  VIEW.size[1] = 280;')
    A('        VIEW.topleft[0] = 107;  VIEW.topleft[1] = 79;  VIEW.centre[0] = 299;  VIEW.centre[1] = 219;')
    A('    } else {')
    A('        VIEW.defwidth = 2.4f;  VIEW.size[0] = 600;  VIEW.size[1] = 360;')
    A('        VIEW.topleft[0] = VIEW.topleft[1] = 0;  VIEW.centre[0] = 300;  VIEW.centre[1] = 180;')
    A('    }')
    A('    {')
    sp = g('sp', ['cama'])
    if 'startpos' in sp: A('        Point3D startpos;')
    A('        arena_struct *cama;')
    A('        camera_arena = 0;')
    A('        startpos.x = damp_loc.pos.x;  startpos.z = damp_loc.pos.z + 3.0;  startpos.y = damp_loc.pos.y;')
    A('        cama = check_connect(damp_loc.player_arena, &startpos, &VIEW.vrp);')
    A('        if (cama && cama == damp_loc.arenashow) camera_arena = 1;')
    A('    }')
    def simple(x):
        t = x.strip()
        return t.endswith(';') and not t.startswith(('if', 'else', 'float ', 'Point3D ', 'arena_struct ', '}', '{', 'CROSS')) and '{' not in t and len(x) < 60
    if len(L) + 1 > 119 and '' in L: L.remove('')
    k = len(L) - 2
    while len(L) + 1 > 119 and k > 0:
        if simple(L[k]) and simple(L[k+1]) and len(L[k]) - len(L[k].lstrip()) == len(L[k+1]) - len(L[k+1].lstrip()):
            L[k] = L[k] + '  ' + L[k+1].strip(); del L[k+1]
        k -= 1
    while len(L) + 1 < 119: L.append('')
    assert len(L) + 1 == 119, len(L)
    return '{ /* %s */\n' % g('label', '?') + '\n'.join(L) + '\n}'

def write(path, variants):
    open(path, 'w').write('\n=====\n'.join(gen(v) for v in variants) + '\n')

if __name__ == '__main__':
    base_cand = dict(decl='cand', zd='distance', label='cand-regenerated')
    write('build/f1_cam/g/chk.txt', [base_cand])
