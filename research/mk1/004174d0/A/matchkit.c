{
    float dz, pitch;
    Point3D forward;
    float offset;
    float height;
    float halfWidth, sr, sp, sn;
    Point3D right;
    float cs;
    float cp, dist, pivotZ;
    Point3D up;
    float cy, sy;
    float cr;
    if (!damp_loc.sniper_mode && eventState) {
        
        BirdsEyeView();
        damp_loc.lastloc = damp_loc.pos;
        return;
    }
    if (!damp_loc.sniper_mode) {
        
        if (VIEW.vpn_zang != damp_loc.player_arena->normalzang && !VIEW.vpn_zang_changed) {
            VIEW.vpn_zang = damp_loc.player_arena->normalzang * 0.15 + VIEW.vpn_zang * 0.85;
        } else {
            VIEW.vpn_zang_changed = 0;
        }
        
    } else {
        VIEW.vpn_zang_changed = 0;
        
    }
     dz = damp_loc.pos.z - damp_loc.lastloc.z;
    damp_loc.lastloc = damp_loc.pos;
    if (dz > 0.5) {
        dz = 0.5;
    }
    if (dz < -0.5) {
        dz = -0.5;
    }
    climb = climb * 0.97 + dz * 0.03;
    if (climb < 0 && dz >= 0) {
        climb += g_timing.g_frame_dt_ticks * 0.02;
        if (climb > dz) {
            climb = dz;
        }
        
    } else {
        if (climb > 0 && dz <= 0) {
            climb -= g_timing.g_frame_dt_ticks * 0.02;
            if (climb < dz) {
                climb = dz;
            }
        }
        
    }
    pitch = damp_loc.pitch;
    if (pitch && VIEW.vpn_zang != damp_loc.player_arena->normalzang) {
    float hi, total;
        hi = 90.0f - damp_loc.player_arena->normalzang;
        total = pitch + VIEW.vpn_zang;
        if (total > hi) {
            pitch = 90.0f; pitch -= damp_loc.player_arena->normalzang; pitch -= VIEW.vpn_zang;
        } else {
    float lo;
            lo = -60.0f; lo -= damp_loc.player_arena->normalzang;
            if (total < lo) {
                pitch = lo - VIEW.vpn_zang;
            }
        }
    }
    VIEW.vpn_ang = 90.0f - damp_loc.vpn;
    sincosd(VIEW.vpn_ang, &sy, &cy);
    dz = VIEW.vpn_zang + pitch - climb * 40.0;
    if (damp_loc.falling) {
        fall_pitch = damp_loc.falling * (2.0 / 3.0);
        pitch = 40.0f;
        if (fall_pitch > pitch) {
            fall_pitch = pitch;
        }
        
    } else {
        if (fall_pitch > 0.0) {
            fall_pitch -= g_timing.g_frame_dt * 40.0;
        }
        if (fall_pitch < 0.0) {
            fall_pitch = 0;
        }
        
    }
    dz += fall_pitch;
    
    sincosd(dz, &height, &cp);
    VIEW.vpn_final_zang = dz;
    VIEW.vpn_final_sin_zang = height;
    VIEW.vpn_final_cos_zang = cp;
    VIEW.vpn.x = -sy * cp;
    VIEW.vpn.y = -cy * cp;
    VIEW.vpn.z = height;
    if (!(dz > 0)) {
        
        sincosd(dz, &sn, &cs);
        pivotZ = damp_loc.pivot_height - VIEW.zoff;
        offset = 0;
        if (dz < -20) dist = (dz + 100.0f) * damp_loc.pivot_distance * (1.0f / 80.0f); else dist = damp_loc.pivot_distance;
        VIEW.vrp.x = damp_loc.pos.x - sy * dist * cs + offset * sy;
        VIEW.vrp.y = damp_loc.pos.y - cy * dist * cs + offset * cy;
        VIEW.vrp.z = damp_loc.pos.z + pivotZ + dist * sn;
    } else {
        
        sincosd(dz, &sn, &cs);
        pivotZ = damp_loc.pivot_height - VIEW.zoff;
        offset = (1.0f - cs) * 5.0f;
        VIEW.vrp.x = damp_loc.pos.x - sy * damp_loc.pivot_distance * cs + offset * sy;
        VIEW.vrp.y = damp_loc.pos.y - cy * damp_loc.pivot_distance * cs + offset * cy;
        VIEW.vrp.z = damp_loc.pos.z + pivotZ + damp_loc.pivot_distance * sn;
    }
    if (damp_loc.shake) {
        VIEW.vrp.x += damp_loc.sshakex * 0.2;
        VIEW.vrp.y += damp_loc.sshakey * 0.2;
    }
    sincosd(VIEW.vup_ang + VIEW.vup_off, &sr, &cr);
    VIEW.vup.x = cy * sr + sy * cr * height;
    VIEW.vup.y = -sy * sr + cy * cr * height;
    VIEW.vup.z = cr * cp;
    halfWidth = VIEW.width * 0.5f;
    if (GAME_STATE.unknown_2e) {
        camera.scale[0] = 1.0 / halfWidth;
        sp = VIEW.width * 280.0f * (1.0f / 384.0f);
        camera.scale[1] = 1.0 / (sp * 0.5);
        
    } else {
        camera.scale[0] = 1.0 / halfWidth;
        sp = VIEW.width * 360.0f * (1.0f / 600.0f);
        camera.scale[1] = 1.0 / (sp * 0.5);
        
    }
    camera.scale[2] = -1;
    right.x = VIEW.vup.y * VIEW.vpn.z - VIEW.vup.z * VIEW.vpn.y;
    right.y = VIEW.vup.z * VIEW.vpn.x - VIEW.vup.x * VIEW.vpn.z;
    right.z = VIEW.vup.x * VIEW.vpn.y - VIEW.vup.y * VIEW.vpn.x;
    forward = VIEW.vpn;
    up.x = forward.y * right.z - forward.z * right.y;
    up.y = forward.z * right.x - forward.x * right.z;
    up.z = forward.x * right.y - forward.y * right.x;
    up.x = -up.x;
    up.y = -up.y;
    up.z = -up.z;
    if (detail_toggle && !damp_loc.pitch) {
        camera_check_walls(&VIEW.vrp, &forward);
    }
    VIEW.orth_mat[0][0] = camera.scale[0] * right.x;
    VIEW.orth_mat[0][1] = camera.scale[0] * right.y;
    VIEW.orth_mat[0][2] = camera.scale[0] * right.z;
    VIEW.orth_mat[0][3] = camera.scale[0] * -(right.x * VIEW.vrp.x + right.y * VIEW.vrp.y + right.z * VIEW.vrp.z);
    VIEW.orth_mat[1][0] = camera.scale[1] * up.x;
    VIEW.orth_mat[1][1] = camera.scale[1] * up.y;
    VIEW.orth_mat[1][2] = camera.scale[1] * up.z;
    VIEW.orth_mat[1][3] = camera.scale[1] * -(up.x * VIEW.vrp.x + up.y * VIEW.vrp.y + up.z * VIEW.vrp.z);
    VIEW.orth_mat[2][0] = camera.scale[2] * forward.x;
    VIEW.orth_mat[2][1] = camera.scale[2] * forward.y;
    VIEW.orth_mat[2][2] = camera.scale[2] * forward.z;
    VIEW.orth_mat[2][3] = camera.scale[2] * -(forward.x * VIEW.vrp.x + forward.y * VIEW.vrp.y + forward.z * VIEW.vrp.z);
    {
    float sx, syScale, sz;
        sx = (float)sqrt(right.x * right.x + right.y * right.y + right.z * right.z);
        syScale = (float)sqrt(up.x * up.x + up.y * up.y + up.z * up.z);
        
        sz = (float)sqrt(forward.x * forward.x + forward.y * forward.y + forward.z * forward.z);
        VIEW.norm_mat[0][0] = right.x * sx;
        VIEW.norm_mat[0][1] = right.y * sx;
        VIEW.norm_mat[0][2] = right.z * sx;
        VIEW.norm_mat[0][3] = -(right.x * VIEW.vrp.x + right.y * VIEW.vrp.y + right.z * VIEW.vrp.z) * sx;
        VIEW.norm_mat[1][0] = up.x * syScale;
        VIEW.norm_mat[1][1] = up.y * syScale;
        VIEW.norm_mat[1][2] = up.z * syScale;
        VIEW.norm_mat[1][3] = -(up.x * VIEW.vrp.x + up.y * VIEW.vrp.y + up.z * VIEW.vrp.z) * syScale;
        VIEW.norm_mat[2][0] = forward.x * sz;
        VIEW.norm_mat[2][1] = forward.y * sz;
        VIEW.norm_mat[2][2] = forward.z * sz;
        VIEW.norm_mat[2][3] = -(forward.x * VIEW.vrp.x + forward.y * VIEW.vrp.y + forward.z * VIEW.vrp.z) * sz;
    }
    if (!(damp_loc.sniper_mode && damp_loc.snipergo)) {
        VIEW.defwidth = 2.4f;
        VIEW.size[0] = 600;
        VIEW.size[1] = 360;
        VIEW.topleft[0] = VIEW.topleft[1] = 0;
        VIEW.centre[0] = 300;
        VIEW.centre[1] = 180;
    } else {
        VIEW.defwidth = 1;
        VIEW.size[0] = 384;
        VIEW.size[1] = 280;
        VIEW.topleft[0] = 107;
        VIEW.topleft[1] = 79;
        VIEW.centre[0] = 299;
        VIEW.centre[1] = 219;
    }
    {
    Point3D p;
    arena_struct *other;
        camera_arena = 0;
        p.x = damp_loc.pos.x;
        p.y = damp_loc.pos.y;
        p.z = damp_loc.pos.z + 3.0;
        other = check_connect(damp_loc.player_arena, &p, &VIEW.vrp);
        if (other && other == damp_loc.arenashow) {
            camera_arena = 1;
        }
    }
}