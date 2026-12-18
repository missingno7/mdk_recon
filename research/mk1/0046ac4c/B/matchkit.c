{
    float costa;
    int hitflags;
    float oldx, oldy, target_vup;
    int movedflags;
    ssam *sfx;
    float newvpn, speed;
    ssam *sfx3;
    int onfloor, ucontrol;
    ssam *sfx2;
    float sinta;
    movedflags = 0;
    onfloor = 0;
    ucontrol = 1;
    hitflags = 0;
    if (!player.health && !no_die) {
        damp_loc.mount->flags &= ~CONTROLLED;
    }
    sfx = SOUND_Lookup("SKI");
    sfx2 = SOUND_Lookup("SKILAND");
    
    sfx3 = SOUND_Lookup("SKITURN");
    next_damp_anim = 201;
    next_damp_animpri = 2;
    damp_loc.mount->vpnz -= fabs(BOARD_STEER) * .25;
    
    if (damp_loc.mount->flags & 0x04000000) {
        ucontrol = 0;
    }
    if (CONTROL_STATE.flags & BOARD_GROUND) {
        onfloor = 1;
    }
    sincosd(BOARD_HEADING, &sinta, &costa);
    if (ucontrol && control.snow_turn_speed > 0) {
        damp_loc.newturnhyst += TICKS;
        if (BOARD_STEER > 0) {
            BOARD_STEER = 0;
        } else {
    float a;
            if (onfloor && damp_loc.newturnhyst < 15) a = control.snow_turn_speed * damp_loc.newturnhyst * 2.0 * (1.0 / 30); else a = control.snow_turn_speed;
            BOARD_STEER -= a * DT;
            if (BOARD_STEER < -30.0) {
                BOARD_STEER = -30;
            }
        }
    } else if (ucontrol && control.snow_turn_speed < 0) {
        damp_loc.newturnhyst += TICKS;
        if (BOARD_STEER < 0) {
            BOARD_STEER = 0;
        } else {
    float b;
            if (onfloor && damp_loc.newturnhyst < 15) b = control.snow_turn_speed * damp_loc.newturnhyst * 2.0 * (1.0 / 30); else b = control.snow_turn_speed;
            BOARD_STEER -= b * DT;
            if (BOARD_STEER > 30.0) {
                BOARD_STEER = 30;
            }
        }
    } else {
        damp_loc.newturnhyst = 0;
        if (BOARD_STEER < 0.0) {
            BOARD_STEER += DT * 4.0;
            if (BOARD_STEER > 0) {
                BOARD_STEER = 0;
            }
        } else if (BOARD_STEER > 0.0) {
            BOARD_STEER -= DT * 4.0;
            if (BOARD_STEER < 0) {
                BOARD_STEER = 0;
            }
        }
    }
    if (onfloor) {
        if (BOARD_STEER != 0.0) {
            DAMP_AXES.side = BOARD_STEER * (-1.0 / 30) * DAMP_AXES.forward * .5;
            movedflags |= 2;
        }
        if (!ucontrol) {
            if (DAMP_AXES.forward < 2.5) {
                DAMP_AXES.forward += DT * .05;
                if (DAMP_AXES.forward > 2.5) {
                    DAMP_AXES.forward = 2.5;
                }
            }
            movedflags |= 1;
        } else if (ucontrol && control.snow_move_speed > 0) {
            if (DAMP_AXES.forward < 2.5) {
                DAMP_AXES.forward += control.snow_move_speed * DT;
                if (DAMP_AXES.forward > 2.5) {
                    DAMP_AXES.forward = 2.5;
                }
            }
            movedflags |= 1;
        } else if (ucontrol && control.snow_move_speed < 0) {
            if (DAMP_AXES.forward > BOARD_MIN) {
                DAMP_AXES.forward += control.snow_move_speed * DT;
                if (DAMP_AXES.forward < BOARD_MIN) {
                    DAMP_AXES.forward = BOARD_MIN;
                }
            }
            movedflags |= 1;
        } else if (DAMP_AXES.forward < 1.5) {
            DAMP_AXES.forward += DT * .05;
            if (DAMP_AXES.forward > 1.5) {
                DAMP_AXES.forward = 1.5;
            }
        } else if (DAMP_AXES.forward > 1.5) {
            DAMP_AXES.forward -= DT * .01;
            if (DAMP_AXES.forward < 1.5) {
                DAMP_AXES.forward = 1.5;
            }
        }
    }
    if (!(movedflags & 2) && !onfloor) {
        DAMP_LoseInertia(&DAMP_AXES.side, 1.0 / 180);
    }
    {
    Point3D dvel;
    Plane3D *wall;
        
        dvel.x = dvel.y = dvel.z = 0;
         oldx = damp_loc.pos.x;
        oldy = damp_loc.pos.y;
        if (DAMP_AXES.forward != 0.0) {
            dvel.x += DAMP_AXES.forward * DT * costa;
            dvel.y += DAMP_AXES.forward * DT * sinta;
             push_damp(DAMP_AXES.forward * DT * costa, DAMP_AXES.forward * DT * sinta, 0, .75f, NULL, &wall);
            
        }
        if (DAMP_AXES.side != 0.0) {
            push_damp(DAMP_AXES.side * DT * sinta, -DAMP_AXES.side * DT * costa, 0, .75f, NULL, &wall);
            dvel.x += DAMP_AXES.side * DT * sinta;
            dvel.y -= DAMP_AXES.side * DT * costa;
        }
        if (FLOOR_FACE && !DAMP_AIR.jumping) {
    float dotty;
    Plane3D pl;
            pl = *STAND_PLANE;
            if (pl.C < 0) {
                pl.A = -pl.A;
                pl.B = -pl.B;
                pl.C = -pl.C;
                pl.D = -pl.D;
            }
            if (pl.C > .25) {
                dotty = dvel.y * pl.B + dvel.x * pl.A;
                if (dotty > 0) {
                    dotty /= -SECONDS;
                    if (DAMP_AIR.zvel > dotty) {
                        DAMP_AIR.zvel = dotty;
                    }
                }
            }
        }
        DAMP_ApplyGravity();
    }
    if (FLOOR_FACE) {
        CONTROL_STATE.flags |= BOARD_GROUND;
    } else {
        CONTROL_STATE.flags &= ~BOARD_GROUND;
    }
    {
    Point3D offs, inter;
    Point3D frnt, rear;
        frnt.x = damp_loc.mount->rmat[0] * 3.0 + damp_loc.mount->pos.x;
        frnt.y = damp_loc.mount->rmat[4] * 3.0 + damp_loc.mount->pos.y;
        frnt.z = damp_loc.mount->rmat[8] * 3.0 + damp_loc.mount->pos.z - 1.0;
        rear.x = -damp_loc.mount->rmat[0] * 3.0 + damp_loc.mount->pos.x;
        rear.y = -damp_loc.mount->rmat[4] * 3.0 + damp_loc.mount->pos.y;
        rear.z = -damp_loc.mount->rmat[8] * 3.0 + damp_loc.mount->pos.z - 1.0;
        offs = frnt;
        offs.z += 4.0;
        if (intersect_floor_bsp(&offs, &frnt, BSP_DATA(damp_loc.player_arena), &inter) || (damp_loc.arenashow && !damp_loc.mat_loading && intersect_bsp(&offs, &frnt, BSP_DATA(damp_loc.arenashow), &inter))) {
            hitflags |= 1;
            frnt = inter;
        }
        offs = rear;
        offs.z += 4.0;
        if (intersect_floor_bsp(&offs, &rear, BSP_DATA(damp_loc.player_arena), &inter) || (damp_loc.arenashow && !damp_loc.mat_loading && intersect_bsp(&offs, &rear, BSP_DATA(damp_loc.arenashow), &inter))) {
            hitflags |= 2;
            rear = inter;
        }
        if (hitflags == 3) {
            offs.x = frnt.x - rear.x;
            offs.y = frnt.y - rear.y;
            offs.z = frnt.z - rear.z;
        } else if (hitflags == 1) {
            offs.x = frnt.x - damp_loc.mount->pos.x;
            offs.y = frnt.y - damp_loc.mount->pos.y;
            offs.z = frnt.z - damp_loc.mount->pos.z;
        } else if (hitflags == 2) {
            offs.x = damp_loc.mount->pos.x - rear.x;
            offs.y = damp_loc.mount->pos.y - rear.y;
            offs.z = damp_loc.mount->pos.z - rear.z;
        }
        if (hitflags) {
    float tvpnz;
            offs.x = sqrt(offs.y * offs.y + offs.x * offs.x);
            tvpnz = atand2pos(offs.z, offs.x);
            if (damp_loc.mount->vpnz > 45.0 && damp_loc.mount->vpnz < 180.0) {
                tvpnz = 45;
                
            } else {
                if (damp_loc.mount->vpnz < 315.0 && damp_loc.mount->vpnz >= 180.0) {
                    tvpnz = 315;
                }
                
            }
            CONTROL_STATE.flags |= BOARD_GROUND;
            if (tvpnz > 180.0) {
                tvpnz -= 360.0;
            }
            if (damp_loc.mount->vpnz > 180.0) {
                damp_loc.mount->vpnz -= 360.0;
            }
            speed = SECONDS * 180.f;
            if (damp_loc.mount->vpnz > tvpnz) {
                damp_loc.mount->vpnz -= speed;
                if (damp_loc.mount->vpnz < tvpnz) {
                    damp_loc.mount->vpnz = tvpnz;
                }
            } else {
                damp_loc.mount->vpnz += speed;
                if (damp_loc.mount->vpnz > tvpnz) {
                    damp_loc.mount->vpnz = tvpnz;
                }
            }
            if (damp_loc.mount->vpnz < 0.0) {
                damp_loc.mount->vpnz += 360.0;
            }
        }
    }
    if (CONTROL_STATE.flags & BOARD_GROUND) {
    float sine;
        sine = sind(damp_loc.mount->vpnz);
        if (damp_loc.mount->vpnz < 0.0 || damp_loc.mount->vpnz > 180.0) {
            if (DAMP_AXES.forward < BOARD_MAX) {
                DAMP_AXES.forward = DAMP_AXES.forward - (sine * .1 * DT);
                if (DAMP_AXES.forward > BOARD_MAX) {
                    DAMP_AXES.forward = BOARD_MAX;
                }
            }
        } else if (damp_loc.mount->vpnz > 0.0) {
            if (DAMP_AXES.forward > BOARD_MIN) {
                DAMP_AXES.forward -= sine * .1 * DT;
                if (DAMP_AXES.forward < BOARD_MIN) {
                    DAMP_AXES.forward = BOARD_MIN;
                }
            }
        }
    }
    if (ucontrol && control.jump && (!strmatch(damp_loc.player_arena->name, "DANT_2") || damp_loc.pos.y < 2131.f)) {
        if (onfloor && DAMP_AIR.landing <= 12) {
            DAMP_AIR.zvel = 28.5f;
            FLOOR_FACE = NULL;
            DAMP_AIR.landing = 50;
            DAMP_ANIM.frame = DAMP_ANIM.priority = 0;
            next_damp_anim = 801;
            next_damp_animpri = 8;
            damp_loc.pos.z += 1.0;
        }
        DAMP_AIR.landing += TICKS;
    } else {
        DAMP_AIR.landing = 0;
    }
    if (onfloor) {
        if (board_airtime >= 15) {
            SOUND_SpotEffectOne(sfx2, 1);
        }
        board_airtime = 0;
        SOUND_SpotEffectOne(sfx, 0);
        
        if (fabs(BOARD_STEER) > 15.0) {
            SOUND_SpotEffectOne(sfx3, 0);
        } else {
            SOUND_StopOne(sfx3);
        }
    } else {
        board_airtime += DT;
        if (board_airtime >= 7 && SOUND_IsPlayingOne(sfx)) {
            SOUND_StopOne(sfx);
            SOUND_StopOne(sfx3);
        }
    }
    if (control.fire && DAMP_ANIM.priority <= 7 && next_damp_animpri <= 7) {
        if (!DAMP_AIR.firing) {
            DAMP_AIR.firing = 1;
            damp_chaingunsound(1);
            
        }
    } else if (DAMP_AIR.firing) {
        DAMP_AIR.firing = 0;
        damp_chaingunsound(0);
        
    }
    {
    PathData *path;
    float t;
        path = damp_loc.mount->path;
        t = damp_loc.mount->pathidx;
        if (t < path->keys[ path->nkeys - 1].time) {
    float dx, lastd;
    Point3D pos;
    float dy;
            tpath_get_point(path, t, &pos);
            dx = pos.x - damp_loc.pos.x;
            dy = pos.y - damp_loc.pos.y;
            sinta = dx * dx + dy * dy; do {
                lastd = sinta;
                t += 1.0;
                tpath_get_point(path, t, &pos);
                dx = pos.x - damp_loc.pos.x;
                dy = pos.y - damp_loc.pos.y;
                sinta = dx * dx + dy * dy;
            } while (sinta < lastd);
            t -= 1.0;
            sinta = lastd; do {
                lastd = sinta;
                t += .1;
                tpath_get_point(path, t, &pos);
                dx = pos.x - damp_loc.pos.x;
                dy = pos.y - damp_loc.pos.y;
                sinta = dx * dx + dy * dy;
            } while (sinta < lastd);
            t -= .1;
            if (t != damp_loc.mount->pathidx) {
    Point3D pos2;
                tpath_get_point(path, damp_loc.mount->pathidx, &pos2);
                damp_loc.mount->pathidx = t;
                damp_loc.mount->pathpause = (short)t;
                pos.x -= pos2.x;
                pos.y -= pos2.y;
                newvpn = atand2pos(pos.y, pos.x);
                if (DAMP_AXES.forward >= BOARD_MIN) {
                    oldx -= damp_loc.pos.x;
                    oldy -= damp_loc.pos.y;
                    oldx *= 1.f / DT;
                    oldy *= 1.f / DT;
                    sinta = oldx * oldx + oldy * oldy;
                    if (sinta < .25) {
                        dx = pos2.x - damp_loc.pos.x;
                        dy = pos2.y - damp_loc.pos.y;
                        sinta = 2.0 / sqrt(dx * dx + dy * dy);
                        dx *= sinta;
                        dy *= sinta;
                        push_damp(dx, dy, 0, .75f, NULL, NULL);
                    }
                }
            }
        }
    }
    if (onfloor) {
    float diff;
        diff = newvpn; diff -= BOARD_HEADING;
        if (diff < -8) {
            speed = BOARD_TURN + BOARD_STEER * BOARD_TURN * (1.0 / 30) * .75;
        } else if (diff < 0) {
            speed = BOARD_TURN - BOARD_STEER * BOARD_TURN * (1.0 / 30) * .75;
        } else if (diff < 180.f) speed = BOARD_TURN + BOARD_STEER * BOARD_TURN * (1.0 / 30) * .75; else speed = BOARD_TURN - BOARD_STEER * BOARD_TURN * (1.0 / 30) * .75;
    } else {
        speed = .4f;
    }
    BOARD_HEADING = TurnToAngle(newvpn, BOARD_HEADING, speed * DT);
    
    DAMP_MOVE.vpn = TurnToAngle(BOARD_HEADING, DAMP_MOVE.vpn, SECONDS * 360.0);
    damp_loc.mount->pos.x = damp_loc.pos.x;
    damp_loc.mount->pos.y = damp_loc.pos.y;
    damp_loc.mount->pos.z = damp_loc.pos.z + .5;
    damp_loc.mount->vpn = BOARD_HEADING + BOARD_STEER;
    damp_loc.mount->vpnz += fabs(BOARD_STEER) * .25;
    roll_set = 1;
    target_vup = damp_loc.mount->tilt;
    if (VIEW.vup_ang > target_vup) {
        VIEW.vup_ang -= SECONDS * 45.0;
        if (VIEW.vup_ang < target_vup) {
            VIEW.vup_ang = target_vup;
        }
    } else if (VIEW.vup_ang < target_vup) {
        VIEW.vup_ang += SECONDS * 45.0;
        if (VIEW.vup_ang > target_vup) {
            VIEW.vup_ang = target_vup;
        }
    }
    if (damp_loc.touched_objects && !(damp_loc.touched_objects->flags & 0x40304000) && damp_loc.touched_objects->hitpts > 0 && damp_loc.touched_objects->hitpts < 65000) {
        destroy_alien1(damp_loc.touched_objects);
        hurt_damp(5, &damp_loc.touched_objects->pos);
    }
}