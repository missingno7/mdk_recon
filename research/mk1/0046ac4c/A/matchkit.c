{
    ssam *land;
    float s;
    float heading;
    ssam *ski;
    float pitch;
    ssam *carve;
    int ground, axes;
    int can_steer;
    int contacts;
    float bank, step, angle, dy, start_y, dx, turn, sine;
    double steering;
    float start_x;
    double side;
    float c;
    can_steer = 0;
    ground = 0;
    axes = 1;
    contacts = 0;
    if (!player.health && !GAME_STATE.no_die) {
        damp_loc.mount->flags &= ~CONTROLLED;
    }
    ski = SOUND_Lookup("SKI");
    land = SOUND_Lookup("SKILAND");
    
    carve = SOUND_Lookup("SKITURN");
    next_damp_anim = 201;
    next_damp_animpri = 2;
    damp_loc.mount->vpnz -= fabs(BOARD_STEER) * .25;
    
    if (damp_loc.mount->flags & 0x4000000) {
        axes = 0;
    }
    if (CONTROL_STATE.flags & BOARD_GROUND) {
        ground = 1;
    }
    sincosd(BOARD_HEADING, &s, &c);
    if (axes && control.snow_turn_speed > 0) {
        DAMP_AIR.turn_lock += TICKS;
        if (BOARD_STEER > 0) {
            BOARD_STEER = 0;
        } else {
            if (ground && DAMP_AIR.turn_lock < 15) dy = DAMP_AIR.turn_lock * control.snow_turn_speed * 2.0 * 0.03333333333333333; else dy = control.snow_turn_speed;
            BOARD_STEER -= dy * DT;
            if (BOARD_STEER < -30.0) {
                BOARD_STEER = -30;
            }
        }
    } else if (axes && control.snow_turn_speed < 0) {
        DAMP_AIR.turn_lock += TICKS;
        if (BOARD_STEER < 0) {
            BOARD_STEER = 0;
        } else {
            if (ground && DAMP_AIR.turn_lock < 15) dx = DAMP_AIR.turn_lock * control.snow_turn_speed * 2.0 * 0.03333333333333333; else dx = control.snow_turn_speed;
            BOARD_STEER -= dx * DT;
            if (BOARD_STEER > 30.0) {
                BOARD_STEER = 30;
            }
        }
    } else {
        DAMP_AIR.turn_lock = 0;
        steering = BOARD_STEER;
        if (steering < 0.0) {
            BOARD_STEER = steering + DT * 3.0;
            if (BOARD_STEER > 0.0) {
                BOARD_STEER = 0;
            }
        } else if (steering > 0.0) {
            BOARD_STEER = steering - DT * 3.0;
            if (BOARD_STEER < 0.0) {
                BOARD_STEER = 0;
            }
        }
    }
    if (ground) {
        steering = BOARD_STEER;
        if (steering) {
            side = steering * (-25.0 / 30);
            DAMP_AXES.side = side * DAMP_AXES.forward * (1.0 / 80);
            can_steer |= 2;
        }
        if (!axes) {
            if (DAMP_AXES.forward < 2.5) {
                DAMP_AXES.forward += DT * .05;
                if (DAMP_AXES.forward > 2.5) {
                    DAMP_AXES.forward = 2.5f;
                }
            }
            can_steer |= 1;
        } else if (axes && control.snow_move_speed > 0) {
            if (DAMP_AXES.forward < 2.5) {
                DAMP_AXES.forward += control.snow_move_speed * DT;
                if (DAMP_AXES.forward > 2.5) {
                    DAMP_AXES.forward = 2.5f;
                }
            }
            can_steer |= 1;
        } else if (axes && control.snow_move_speed < 0) {
            if (DAMP_AXES.forward > BOARD_MIN) {
                DAMP_AXES.forward += control.snow_move_speed * DT;
                if (DAMP_AXES.forward < BOARD_MIN) {
                    DAMP_AXES.forward = BOARD_MIN;
                }
            }
            can_steer |= 1;
        } else if (DAMP_AXES.forward < 1.5) {
            DAMP_AXES.forward += DT * .05;
            if (DAMP_AXES.forward > 1.5) {
                DAMP_AXES.forward = 1.5f;
            }
        } else if (DAMP_AXES.forward > 1.5) {
            DAMP_AXES.forward -= DT * (1.0/360);
            if (DAMP_AXES.forward < 1.5) {
                DAMP_AXES.forward = 1.5f;
            }
        }
    }
    if (!(can_steer & 2) && !ground) {
        DAMP_LoseInertia(&DAMP_AXES.side, 1.f/180);
    }
    {
    Plane3D *wall;
    Point3D delta;
        
        delta.x = delta.y = delta.z = 0;
         start_x = damp_loc.pos.x;
        start_y = damp_loc.pos.y;
        if (DAMP_AXES.forward != 0.0) {
            dx = DAMP_AXES.forward * DT * c;
            dy = DAMP_AXES.forward * DT * s;
            delta.x = dx;
            delta.y = dy;
            push_damp(dx, dy, 0, .75f, NULL, &wall);
            
        }
        if (DAMP_AXES.side != 0.0) {
            push_damp(DAMP_AXES.side * DT * s, -DAMP_AXES.side * DT * c, 0, .75f, NULL, &wall);
            delta.x += DAMP_AXES.side * DT * s;
            delta.y -= DAMP_AXES.side * DT * c;
        }
        if (FLOOR_FACE && !DAMP_AIR.jumping) {
    Plane3D plane;
            plane = *STAND_PLANE;
            if (plane.C < 0) {
                plane.A = -plane.A;
                plane.B = -plane.B;
                plane.C = -plane.C;
                plane.D = -plane.D;
            }
            if (plane.C > .25) {
    float dotty;
                dotty = delta.y * plane.B + delta.x * plane.A;
                if (dotty > 0) {
                    dotty /= -SECONDS;
                    if (DAMP_AIR.zvel > dotty) {
                        DAMP_AIR.zvel = dotty;
                    }
                }
            }
        }
    }
    DAMP_ApplyGravity();
    if (FLOOR_FACE) {
        CONTROL_STATE.flags |= BOARD_GROUND;
    } else {
        CONTROL_STATE.flags &= ~BOARD_GROUND;
    }
    {
    Point3D inter, rear, offs;
    Point3D front;
        front.x = MOTION(damp_loc.mount).pos.x + TRANSFORM(damp_loc.mount).rmat[0] * 4.0;
        front.y = MOTION(damp_loc.mount).pos.y + TRANSFORM(damp_loc.mount).rmat[4] * 4.0;
        front.z = MOTION(damp_loc.mount).pos.z + TRANSFORM(damp_loc.mount).rmat[8] * 4.0 - .01;
        rear.x = -TRANSFORM(damp_loc.mount).rmat[0] * 4.0 + MOTION(damp_loc.mount).pos.x;
        rear.y = -TRANSFORM(damp_loc.mount).rmat[4] * 4.0 + MOTION(damp_loc.mount).pos.y;
        rear.z = -TRANSFORM(damp_loc.mount).rmat[8] * 4.0 + MOTION(damp_loc.mount).pos.z - .01;
        offs = front;
        offs.z += 3.0;
        if (intersect_floor_bsp(&offs, &front, BSP_DATA(damp_loc.player_arena), &inter) || (damp_loc.arenashow && !damp_loc.mat_loading && intersect_bsp(&offs, &front, BSP_DATA(damp_loc.arenashow), &inter))) {
            contacts |= 1;
            front = inter;
        }
        offs = rear;
        offs.z += 3.0;
        if (intersect_floor_bsp(&offs, &rear, BSP_DATA(damp_loc.player_arena), &inter) || (damp_loc.arenashow && !damp_loc.mat_loading && intersect_bsp(&offs, &rear, BSP_DATA(damp_loc.arenashow), &inter))) {
            contacts |= 2;
            rear = inter;
        }
        if (contacts == 3) {
            offs.x = front.x - rear.x;
            offs.y = front.y - rear.y;
            offs.z = front.z - rear.z;
        } else if (contacts == 1) {
            offs.x = front.x - MOTION(damp_loc.mount).pos.x;
            offs.y = front.y - MOTION(damp_loc.mount).pos.y;
            offs.z = front.z - MOTION(damp_loc.mount).pos.z;
        } else if (contacts == 2) {
            offs.x = MOTION(damp_loc.mount).pos.x - rear.x;
            offs.y = MOTION(damp_loc.mount).pos.y - rear.y;
            offs.z = MOTION(damp_loc.mount).pos.z - rear.z;
        }
        if (contacts) {
            offs.x = sqrt(offs.y * offs.y + offs.x * offs.x);
            pitch = atand2pos(offs.z, offs.x);
            
            if (damp_loc.mount->vpnz > 45.0 && damp_loc.mount->vpnz < 180.0) {
                pitch = 45;
                
            } else {
                if (damp_loc.mount->vpnz < 315.0 && damp_loc.mount->vpnz >= 180.0) {
                    pitch = 315;
                }
                
            }
            CONTROL_STATE.flags |= BOARD_GROUND;
            if (pitch > 180.0) {
                pitch -= 360.0;
            }
            if (damp_loc.mount->vpnz > 180.0) {
                damp_loc.mount->vpnz -= 360.0;
            }
            step = SECONDS * 90;
            if (damp_loc.mount->vpnz > pitch) {
                damp_loc.mount->vpnz -= step;
                if (damp_loc.mount->vpnz < pitch) {
                    damp_loc.mount->vpnz = pitch;
                }
            } else {
                damp_loc.mount->vpnz += step;
                if (damp_loc.mount->vpnz > pitch) {
                    damp_loc.mount->vpnz = pitch;
                }
            }
            if (damp_loc.mount->vpnz < 0.0) {
                damp_loc.mount->vpnz += 360.0;
            }
        }
    }
    if (CONTROL_STATE.flags & BOARD_GROUND) {
        sine = sind(damp_loc.mount->vpnz);
        
        if (damp_loc.mount->vpnz < 0.0 || damp_loc.mount->vpnz > 180.0) {
            if (DAMP_AXES.forward < BOARD_MAX) {
                DAMP_AXES.forward -= sine * (2.0/30) * DT;
                if (DAMP_AXES.forward > BOARD_MAX) {
                    DAMP_AXES.forward = BOARD_MAX;
                }
            }
        } else if (damp_loc.mount->vpnz > 0.0 && DAMP_AXES.forward > BOARD_MIN) {
            DAMP_AXES.forward -= sine * (2.0/30) * DT;
            if (DAMP_AXES.forward < BOARD_MIN) {
                DAMP_AXES.forward = BOARD_MIN;
            }
        }
    }
    if (axes && control.jump && (!strmatch(damp_loc.player_arena->name, "CMEAT_1") || damp_loc.pos.y < 2131.f)) {
        if (ground && DAMP_AIR.landing <= 12) {
            DAMP_AIR.zvel = 28.5f;
            FLOOR_FACE = NULL;
            DAMP_AIR.landing = 50;
            DAMP_ANIM.priority = DAMP_ANIM.frame = 0;
            next_damp_anim = 801;
            next_damp_animpri = 8;
            damp_loc.pos.z += 1.0;
        }
        DAMP_AIR.landing += TICKS;
    } else {
        DAMP_AIR.landing = 0;
    }
    if (ground) {
        if (board_airtime >= 15) {
            SOUND_SpotEffectOne(land, 1);
        }
        board_airtime = 0;
        SOUND_SpotEffectOne(ski, 0);
        
        if (fabs(BOARD_STEER) > 22.5) {
            SOUND_SpotEffectOne(carve, 0);
        } else {
            SOUND_StopOne(carve);
        }
    } else {
        board_airtime += DT;
        if (board_airtime >= 7 && SOUND_IsPlayingOne(ski)) {
            SOUND_StopOne(ski);
            SOUND_StopOne(carve);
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
    float idx;
    int last;
        path = damp_loc.mount->path;
        idx = PATH_STATE(damp_loc.mount).pathidx;
        last = path->nkeys - 1;
        if (path->keys[ last].time > idx) {
            {
    float previous;
    Point3D point;
    float distance;
                tpath_get_point(path, idx, &point);
                dx = point.x - damp_loc.pos.x;
                dy = point.y - damp_loc.pos.y;
                distance = dx * dx + dy * dy; do {
                    previous = distance;
                    idx += 1.0;
                    tpath_get_point(path, idx, &point);
                    dx = point.x - damp_loc.pos.x;
                    dy = point.y - damp_loc.pos.y;
                    distance = dx * dx + dy * dy;
                } while (distance < previous);
                idx -= 1.0;
                {
    float d2;
                    d2 = previous; do {
                        previous = d2;
                        idx += .2;
                        tpath_get_point(path, idx, &point);
                        dx = point.x - damp_loc.pos.x;
                        dy = point.y - damp_loc.pos.y;
                        d2 = dx * dx + dy * dy;
                    } while (d2 < previous);
                }
                idx -= .2;
                if (idx != PATH_STATE(damp_loc.mount).pathidx) {
    Point3D origin;
                    tpath_get_point(path, PATH_STATE(damp_loc.mount).pathidx, &origin);
                    PATH_STATE(damp_loc.mount).pathidx = idx;
                    PATH_PAUSE(damp_loc.mount) = (short)idx;
                    point.x -= origin.x;
                    point.y -= origin.y;
                    heading = atand2pos(point.y, point.x);
                    if (DAMP_AXES.forward >= BOARD_MIN) {
                        start_x -= damp_loc.pos.x;
                        start_y -= damp_loc.pos.y;
                        start_x *= 1.f / DT;
                        start_y *= 1.f / DT;
                        origin.z = start_x * start_x + start_y * start_y;
                        if (origin.z < .25) {
                            dx = origin.x - damp_loc.pos.x;
                            dy = origin.y - damp_loc.pos.y;
                            origin.z = 2.0 / sqrt(dx * dx + dy * dy);
                            dx *= origin.z;
                            dy *= origin.z;
                            push_damp(dx, dy, 0, .75f, NULL, NULL);
                        }
                    }
                }
            }
        }
    }
    if (ground) {
        angle = heading; angle -= BOARD_HEADING;
        if (angle < -180) {
            turn = BOARD_TURN + BOARD_STEER * BOARD_TURN * 0.03333333333333333 * .75;
        } else if (angle < 0) {
            turn = BOARD_TURN - (double)(BOARD_STEER * BOARD_TURN) * 0.03333333333333333 * .75;
        } else if (angle < 180) turn = BOARD_TURN + BOARD_STEER * BOARD_TURN * 0.03333333333333333 * .75; else turn = BOARD_TURN - BOARD_STEER * BOARD_TURN * 0.03333333333333333 * .75;
    } else {
        turn = .4f;
    }
    BOARD_HEADING = TurnToAngle(heading, BOARD_HEADING, turn * DT);
    
    DAMP_MOVE.vpn = TurnToAngle(BOARD_HEADING, DAMP_MOVE.vpn, SECONDS * 360.0);
    MOTION(damp_loc.mount).pos.x = damp_loc.pos.x;
    MOTION(damp_loc.mount).pos.y = damp_loc.pos.y;
    MOTION(damp_loc.mount).pos.z = damp_loc.pos.z - .25;
    MOTION(damp_loc.mount).vpn = BOARD_HEADING + BOARD_STEER;
    damp_loc.mount->vpnz += fabs(BOARD_STEER) * .25;
    roll_set = 1;
    bank = MOTION(damp_loc.mount).tilt;
    if (VIEW.vup_ang > bank) {
        VIEW.vup_ang -= SECONDS * 45.0;
        if (VIEW.vup_ang < bank) {
            VIEW.vup_ang = bank;
        }
    } else if (VIEW.vup_ang < bank) {
        VIEW.vup_ang += SECONDS * 45.0;
        if (VIEW.vup_ang > bank) {
            VIEW.vup_ang = bank;
        }
    }
    if (damp_loc.touched_objects && !(damp_loc.touched_objects->flags & 0x40304000) && damp_loc.touched_objects->hitpts > 0 && damp_loc.touched_objects->hitpts < 65000) {
        destroy_alien1(damp_loc.touched_objects);
        hurt_damp(5, &MOTION(damp_loc.touched_objects).pos);
    }
}