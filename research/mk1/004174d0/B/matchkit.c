{
    float cosza;
    float costa;
    float cosra, tmp, sinza;
    float hgt, zang, zdiff, sinra, sinta;
    float halfWidth, lookval;
    float cosla;
    float height, sinla;
    Point3D startpos;
    Point3D v, u;
    Point3D n;
    if (!damp_loc.sniper_mode && eventState) {
        
        BirdsEyeView();
        damp_loc.lastloc = damp_loc.pos;
        return;
    }
    if (!damp_loc.sniper_mode) {
        
        if (VIEW.vpn_zang != damp_loc.player_arena->normalzang && !VIEW.vpn_zang_changed) {
            VIEW.vpn_zang = VIEW.vpn_zang * .85 + damp_loc.player_arena->normalzang * .15;
        } else {
            VIEW.vpn_zang_changed = 0;
        }
        
    } else {
        VIEW.vpn_zang_changed = 0;
        
    }
     zdiff = damp_loc.pos.z - damp_loc.lastloc.z;
    damp_loc.lastloc = damp_loc.pos;
    if (zdiff > .5) {
        zdiff = .5;
    }
    if (zdiff < -.5) {
        zdiff = -.5;
    }
    climb = climb * .97 + zdiff * .03;
    if (climb < 0 && zdiff >= 0) {
        climb += g_timing.g_frame_dt_ticks * .02;
        if (climb > zdiff) {
            climb = zdiff;
        }
        
    } else {
        if (climb > 0 && zdiff <= 0) {
            climb -= g_timing.g_frame_dt_ticks * .02;
            if (climb < zdiff) {
                climb = zdiff;
            }
        }
        
    }
    lookval = damp_loc.pitch;
    if (lookval && VIEW.vpn_zang != damp_loc.player_arena->normalzang) {
        if (lookval + VIEW.vpn_zang > 90.f - damp_loc.player_arena->normalzang) {
            lookval = 90.f - damp_loc.player_arena->normalzang - VIEW.vpn_zang;
        } else if (lookval + VIEW.vpn_zang < -60.f - damp_loc.player_arena->normalzang) {
            lookval = -60.f - damp_loc.player_arena->normalzang - VIEW.vpn_zang;
        }
    }
    VIEW.vpn_ang = 90.f - damp_loc.vpn;
    sincosd(VIEW.vpn_ang, &sinta, &costa);
    sinza = VIEW.vpn_zang + lookval - climb * 40.0;
    if (damp_loc.falling) {
        fall_pitch = damp_loc.falling * (40.0 / 60.0);
        if (fall_pitch > 40.f) {
            fall_pitch = 40.f;
        }
        
    } else {
        if (fall_pitch > 0.0) {
            fall_pitch -= g_timing.g_frame_dt * 40.0;
        }
        if (fall_pitch < 0.0) {
            fall_pitch = 0;
        }
        
    }
    sinza += fall_pitch;
    
    sincosd(sinza, &zang, &cosza);
    VIEW.vpn_final_zang = sinza;
    VIEW.vpn_final_sin_zang = zang;
    VIEW.vpn_final_cos_zang = cosza;
    VIEW.vpn.x = -sinta * cosza;
    VIEW.vpn.y = -costa * cosza;
    VIEW.vpn.z = zang;
    if (sinza > 0) {
        
        sincosd(sinza, &sinla, &cosla);
        hgt = pivot_height - VIEW.zoff;
        tmp = (1.f - cosla) * 5.f;
        VIEW.vrp.x = damp_loc.pos.x - sinta * pivot_distance * cosla + tmp * sinta;
        VIEW.vrp.y = damp_loc.pos.y - costa * pivot_distance * cosla + tmp * costa;
        VIEW.vrp.z = damp_loc.pos.z + hgt + pivot_distance * sinla;
    } else {
    float d2;
        
        sincosd(sinza, &sinla, &cosla);
        hgt = pivot_height - VIEW.zoff;
        tmp = 0;
        if (sinza < (char)(-20.f)) d2 = (sinza + 100.f) * pivot_distance * .0125f; else d2 = pivot_distance;
        VIEW.vrp.x = damp_loc.pos.x - sinta * d2 * cosla + tmp * sinta;
        VIEW.vrp.y = damp_loc.pos.y - costa * d2 * cosla + tmp * costa;
        VIEW.vrp.z = damp_loc.pos.z + hgt + d2 * sinla;
    }
    if (damp_loc.shake) {
        VIEW.vrp.x = VIEW.vrp.x + (damp_loc.sshakex * .2);
        VIEW.vrp.y += damp_loc.sshakey * .2;
    }
    
    sincosd(VIEW.vup_ang + VIEW.vup_off, &sinra, &cosra);
    VIEW.vup.x = costa * sinra + sinta * cosra * zang;
    VIEW.vup.y = -sinta * sinra + costa * cosra * zang;
    VIEW.vup.z = cosra * cosza;
    halfWidth = VIEW.width * .5f;
    if (scope_view) {
        camera.scale[0] = 1.0 / halfWidth;
        height = VIEW.width * 280.f * (1.f / 384.f);
        camera.scale[1] = 1.0 / (height * .5);
        
    } else {
        camera.scale[0] = 1.0 / halfWidth;
        height = VIEW.width * 360.f * (1.f / 600.f);
        camera.scale[1] = 1.0 / (height * .5);
        
    }
    camera.scale[2] = -1;
    CROSS(u, VIEW.vup, VIEW.vpn);
    n = VIEW.vpn;
    CROSS(v, n, u);
    v.x = -v.x;
    v.y = -v.y;
    v.z = -v.z;
    if (detail_toggle && !damp_loc.pitch) {
        camera_check_walls(&VIEW.vrp, &n);
    }
    VIEW.orth_mat[0][0] = camera.scale[0] * u.x;
    VIEW.orth_mat[0][1] = camera.scale[0] * u.y;
    VIEW.orth_mat[0][2] = camera.scale[0] * u.z;
    VIEW.orth_mat[0][3] = camera.scale[0] * -DOT(u, VIEW.vrp);
    VIEW.orth_mat[1][0] = camera.scale[1] * v.x;
    VIEW.orth_mat[1][1] = camera.scale[1] * v.y;
    VIEW.orth_mat[1][2] = camera.scale[1] * v.z;
    VIEW.orth_mat[1][3] = camera.scale[1] * -DOT(v, VIEW.vrp);
    VIEW.orth_mat[2][0] = camera.scale[2] * n.x;
    VIEW.orth_mat[2][1] = camera.scale[2] * n.y;
    VIEW.orth_mat[2][2] = camera.scale[2] * n.z;
    VIEW.orth_mat[2][3] = camera.scale[2] * -DOT(n, VIEW.vrp);
    {
    float umag;
    float vmag;
    float nmag;
        umag = sqrt(DOT(u, u));
        vmag = sqrt(DOT(v, v));
        
        nmag = sqrt(DOT(n, n));
        VIEW.norm_mat[0][0] = u.x * umag;
        VIEW.norm_mat[0][1] = u.y * umag;
        VIEW.norm_mat[0][2] = u.z * umag;
        VIEW.norm_mat[0][3] = -DOT(u, VIEW.vrp) * umag;
        VIEW.norm_mat[1][0] = v.x * vmag;
        VIEW.norm_mat[1][1] = v.y * vmag;
        VIEW.norm_mat[1][2] = v.z * vmag;
        VIEW.norm_mat[1][3] = -DOT(v, VIEW.vrp) * vmag;
        VIEW.norm_mat[2][0] = n.x * nmag;
        VIEW.norm_mat[2][1] = n.y * nmag;
        VIEW.norm_mat[2][2] = n.z * nmag;
        VIEW.norm_mat[2][3] = -DOT(n, VIEW.vrp) * nmag;
    }
    if (damp_loc.sniper_mode && damp_loc.snipergo) {
        VIEW.defwidth = 1;
        VIEW.size[0] = 384;
        VIEW.size[1] = 280;
        VIEW.topleft[0] = 107;
        VIEW.topleft[1] = 79;
        VIEW.centre[0] = 299;
        VIEW.centre[1] = 219;
    } else {
        VIEW.defwidth = 2.4f;
        VIEW.size[0] = 600;
        VIEW.size[1] = 360;
        VIEW.topleft[0] = VIEW.topleft[1] = 0;
        VIEW.centre[0] = 300;
        VIEW.centre[1] = 180;
    }
    {
    arena_struct *cama;
    extern double camera_search_height;
        camera_arena = 0;
        startpos.x = damp_loc.pos.x;
        startpos.y = damp_loc.pos.y;
        startpos.z = damp_loc.pos.z + camera_search_height;
        cama = check_connect(damp_loc.player_arena, &startpos, &VIEW.vrp);
        if (cama && cama == damp_loc.arenashow) {
            camera_arena = 1;
        }
    }
}