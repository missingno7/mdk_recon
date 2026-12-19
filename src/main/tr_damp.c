/* Inferred path main/tr_damp.c from the PC function group. */

#include "config.h"
#include "state.h"
#include "tr_damp.h"
#include "palette.h"
#include "video.h"
#include "mouse.h"
#include <stdio.h>

int next_damp_anim;
static int next_damp_animpri, roll_set;

/* PS1 soundcycle, hang_zvals, hang_fvals and the base_k animation pointers. */
int traversal_timer = 0;
float climb_height[16] = {
    .374f, .326f, .292f, .311f, .677f, 1.263f, 2.754f, 4.172f,
    4.903f, 5.343f, 5.711f, 6.001f, 6.212f, 6.345f, 6.406f, 6.417f
};
float climb_offset[16] = {
    .685f, .383f, .167f, .254f, .635f, 1.053f, .847f, .514f,
    .170f, -.125f, -.501f, -.825f, -1.066f, -1.221f, -1.293f, -1.305f
};
byte *anim_bang = NULL, *anim_bflip = NULL, *anim_bslide = NULL;
byte *anim_chute = NULL, *anim_chutec = NULL, *anim_crashl = NULL;
byte *anim_fall = NULL, *anim_floatc = NULL, *anim_fslide = NULL;
byte *anim_hang = NULL, *anim_idle = NULL, *anim_jump = NULL;
byte *anim_land = NULL, *anim_lookd = NULL, *anim_looku = NULL;
byte *anim_muzzf = NULL, *anim_rjmp = NULL, *anim_run = NULL;
byte *anim_runfir = NULL, *anim_shot = NULL, *anim_side = NULL;
byte *anim_slide = NULL, *anim_slip = NULL, *anim_spwep = NULL;
byte *anim_still = NULL, *anim_surf = NULL, *anim_surfj = NULL;
byte *anim_takeof = NULL, *anim_trn45 = NULL;
int muzzle_frame = 0;
/* PS1 jumprate and rjmprate: seventeen steps each. Step 0 is never read. */
float jumprate[17] = {
    0.0f, 25.0f, 26.0f, 27.0f, 20.0f, 15.0f, 13.0f, 9.0f, 6.6f,
    4.0f, .2f, -3.0f, -6.3f, -10.0f, -14.0f, -17.0f, -20.0f
};
float rjmprate[17] = {
    0.0f, 25.0f, 26.0f, 27.0f, 20.0f, 15.0f, 13.0f, 9.0f, 6.6f,
    4.0f, .2f, -3.0f, -6.3f, -10.0f, -14.0f, -17.0f, -20.0f
};
/* PS1 defaultcollcyl[2] (in the air, on the ground), butslide and butbrake. */
Point3D air_radius = { .4f, .4f, 2.5f }, ground_radius = { .6f, .6f, 2.5f };
ssam *slide_sample = NULL, *brake_sample = NULL;
int board_airtime = 0;
char *bomb_sound_name = "DROP";
#include "fields.h"
#include "game.h"

#define DEATH_TICKS 240
#define MOUNT_NO_STEERING 0x4000000

void sniper_forceout(void)
{
    if (!damp_loc.sniper)
        return;

    damp_loc.sniper = 0;
    clearVideo();
    if (damp_loc.fadedout) {
        strike_fade_in(1, menu_palette);
        damp_loc.fadedout = 0;
    }
    VIEW.vpn_zang = damp_loc.arena->normalzang;
    GAME_STATE.scope_view = 0;
    VIEW.width = 2.4f;
    STOP_MOTION();
    SOUND_SetSphereSpace();
    SOUND_StopOne(traverse_sounds.sniper_lock_sample);
    SOUND_StopOne(traverse_sounds.breath_sample);
    damp_loc.snipergo = 0;
    damp_loc.pivot_distance = 8;
    damp_loc.pivot_height = 4.5f;
    damp_loc.active = -101;
    damp_loc.lookud = 0;
    damp_loc.animpri = 0;
    damp_loc.anim = 100;
}

#define MUZZLE(x, y) do { \
    if (damp_loc.firing && (damp_loc.gametimer & 1)) { \
        muzzle_frame = (muzzle_frame + rndint(3) + 1) & 3; \
        muzzle_sprite = FRAME(muzzf, muzzle_frame); \
        muzzle_x = rndint(5) + (x); \
        muzzle_y = rndint(5) + (y); \
    } \
} while (0)

void draw_damp(BspObject *object)
{
    extern int stereo_eye;
    static int muzzle_x, muzzle_y;
    static byte *player_sprite, *muzzle_sprite;
    int ifr, previous;

    if (!stereo_eye || !FIELD(stereo)) {
        previous = damp_loc.animframe;
        muzzle_sprite = NULL;
        switch (damp_loc.anim) {
        case 1000:
            if (NEW_ANIM)
                RESET_FRAME(); /* This render callback also handles animation-driven player state changes. */
            player_sprite = anim_step_dir(ANIM(takeof), 1, &previous);
            if (damp_loc.animframe < previous) {
                damp_loc.animframe = 0;
                damp_loc.anim = 1001;
                damp_loc.flight = 1;
            }
            break;
        case 1001:
            player_sprite = anim_step_dir(ANIM(floatc), 1, &previous);
            break;
        case 600:
            player_sprite = damp_run_anim_frame(ANIM(run), damp_loc.animdir, &previous);
            if (detecttriggerframe(0, damp_loc.animdir, previous, damp_loc.animframe))
                SOUND_SpotEffectDup(traversal_timer ? traverse_sounds.footstep1 : traverse_sounds.footstep3);
            if (detecttriggerframe(13, damp_loc.animdir, previous, damp_loc.animframe)) {
                SOUND_SpotEffectDup(traversal_timer ? traverse_sounds.footstep2 : traverse_sounds.footstep4);
                traversal_timer = !traversal_timer;
            }
            break;
        case 601:
            player_sprite = anim_step_dir(ANIM(runfir), damp_loc.animdir, &previous);
            if (detecttriggerframe(4, damp_loc.animdir, previous, damp_loc.animframe))
                SOUND_SpotEffectDup(traversal_timer ? traverse_sounds.footstep1 : traverse_sounds.footstep3);
            if (detecttriggerframe(17, damp_loc.animdir, previous, damp_loc.animframe)) {
                SOUND_SpotEffectDup(traversal_timer ? traverse_sounds.footstep2 : traverse_sounds.footstep4);
                traversal_timer = !traversal_timer;
            }
            break;
        case 400:
            ifr = (int)(damp_loc.vpn * (1.0 / 180.0) * COUNT(trn45));
            ifr %= COUNT(trn45);
            if (ifr < 0)
                ifr += COUNT(trn45);
            previous = damp_loc.animframe = ifr;
            MUZZLE(0, 0);
            player_sprite = FRAME(trn45, damp_loc.animframe);
            break;
        case 700:
            if (NEW_ANIM) {
                RESET_FRAME();
                player_sprite = FRAME(fall, damp_loc.animframe);
            } else if (!damp_loc.zvel && (damp_loc.collis.flags & 1)) {
                SOUND_SpotEffectDup(traverse_sounds.land_sound);
                damp_loc.anim = 200;
                damp_loc.animpri = 2;
                damp_loc.animframe = 0;
                player_sprite = FRAME(land, damp_loc.animframe);
                if (!control.jump)
                    damp_loc.landing = 0;
            } else {
                damp_loc.animframe += TICKS;
                if (damp_loc.animframe >= COUNT(fall))
                    damp_loc.animframe -= COUNT(fall);
                player_sprite = FRAME(fall, damp_loc.animframe);
            }
            MUZZLE(40, 6);
            break;
        case 200:
            if (NEW_ANIM) {
                RESET_FRAME();
            } else if ((damp_loc.animframe += TICKS) >= COUNT(land)) {
                damp_loc.animpri = 0;
                {
                    int count = COUNT(land);
                    damp_loc.animframe = count - 1;
                }
            }
            player_sprite = FRAME(land, damp_loc.animframe);
            break;
        case 806:
            if (NEW_ANIM) {
                RESET_FRAME();
            } else {
                damp_loc.animframe += TICKS;
                if (previous <= 8 && damp_loc.animframe >= 8 && !damp_loc.standface &&
                    damp_loc.zvel <= 0.0 && !damp_loc.chuting) {
                    damp_loc.animframe = 8;
                } else if (damp_loc.animframe >= COUNT(crashl) * 2) {
                    damp_loc.animframe = COUNT(crashl) * 2 - 1;
                    damp_loc.animpri = 0;
                }
            }
            player_sprite = FRAME(crashl, damp_loc.animframe / 2);
            break;
        case 800:
            if (NEW_ANIM) {
                SOUND_StopOne(traverse_sounds.chute_loop);
                RESET_FRAME();
            } else {
                if (damp_loc.hang != 1) {
                    float costa, sinta, bwd;
                    int i, idx;
                    for (i = 0; i < TICKS; i++) {
                        damp_loc.animframe++;
                        sincosd(damp_loc.vpn, &sinta, &costa);
                        idx = (damp_loc.animframe + 1) >> 1;
                        if (idx < 15) {
                            damp_loc.pos.z += (climb_height[idx+1] - climb_height[idx]) * (17.0/24) * .5;
                            bwd = (climb_offset[idx+1] - climb_offset[idx]) * (17.0/24) * .5;
                            damp_loc.pos.x -= costa * bwd;
                            damp_loc.pos.y -= sinta * bwd;
                        }
                    }
                }
                if (damp_loc.animframe >= COUNT(hang) * 2 - 1) {
                    damp_loc.animframe = COUNT(hang) * 2 - 1;
                    damp_loc.hang = damp_loc.animpri = 0;
                }
            }
            player_sprite = FRAME(hang, damp_loc.animframe / 2);
            break;
        case 804:
            if (damp_loc.lookud < 0) {
                damp_loc.animframe = damp_loc.lookud / (-60.f - damp_loc.arena->normalzang) * (COUNT(looku) - 1);
                player_sprite = FRAME(looku, damp_loc.animframe);
            } else if (damp_loc.lookud <= 0) {
                damp_loc.animframe = 0;
                damp_loc.animpri = 0;
                player_sprite = FRAME(looku, damp_loc.animframe);
            } else {
                damp_loc.animframe = damp_loc.lookud / (90.f - damp_loc.arena->normalzang) * (COUNT(lookd) - 1);
                player_sprite = FRAME(lookd, damp_loc.animframe);
            }
            break;
        case 701:
            if (NEW_ANIM) {
                RESET_FRAME();
                SOUND_SpotEffectDup(traverse_sounds.chute_start);
                player_sprite = FRAME(chute, damp_loc.animframe);
            } else if (damp_loc.animframe < 4) {
                damp_loc.animframe += TICKS;
                if (damp_loc.animframe > 4)
                    damp_loc.animframe = 4;
                player_sprite = FRAME(chute, damp_loc.animframe);
            } else if (damp_loc.chuting) {
                damp_loc.animframe += TICKS;
                if (damp_loc.animframe >= COUNT(chutec) * 2 + 2)
                    damp_loc.animframe = 4;
                if (damp_loc.animframe >= COUNT(chutec) + 4)
                    player_sprite = FRAME(chutec, COUNT(chutec) * 2 + 4 - damp_loc.animframe - 2);
                else
                    player_sprite = FRAME(chutec, damp_loc.animframe - 4);
                SOUND_SpotEffectOne(traverse_sounds.chute_loop, 0);
                MUZZLE(20, 0);
            } else {
                if (SOUND_GetPlay(traverse_sounds.chute_loop)) {
                    SOUND_StopOne(traverse_sounds.chute_loop);
                    SOUND_SpotEffectDup(traverse_sounds.chute_stop);
                }
                damp_loc.animframe += TICKS;
                if (damp_loc.animframe >= COUNT(chute) - 1) {
                    damp_loc.animframe = COUNT(chute) - 1;
                    damp_loc.animpri = 0;
                }
                player_sprite = FRAME(chute, damp_loc.animframe);
            }
            break;
        case 702:
            if (NEW_ANIM) {
                RESET_FRAME();
            } else if (damp_loc.animframe < 10) {
                damp_loc.animframe++;
            } else {
                while (damp_loc.zvel <= jumprate[damp_loc.animframe + 1] && damp_loc.animframe < 16)
                    damp_loc.animframe++;
                if (damp_loc.animframe == 16) {
                    damp_loc.anim = 700;
                    damp_loc.animpri = 7;
                    damp_loc.animframe = 0;
                    player_sprite = FRAME(fall, 0);
                }
                if (damp_loc.zvel <= 0)
                    damp_loc.falling++;
            }
            if (!damp_loc.zvel && (damp_loc.collis.flags & 1)) {
                SOUND_SpotEffectDup(traverse_sounds.land_sound);
                damp_loc.anim = 200;
                damp_loc.animpri = 2;
                damp_loc.animframe = 0;
                player_sprite = FRAME(land, 0);
            }
            if (damp_loc.anim == 702) {
                MUZZLE(0, 0);
                player_sprite = FRAME(jump, damp_loc.animframe);
            }
            break;
        case 703:
            if (NEW_ANIM) {
                RESET_FRAME();
            } else if (damp_loc.animframe < 7) {
                damp_loc.animframe++;
            } else {
                while (damp_loc.zvel <= rjmprate[damp_loc.animframe + 1] && damp_loc.animframe < 12)
                    damp_loc.animframe++;
                if (damp_loc.animframe == 12) {
                    damp_loc.anim = 700;
                    damp_loc.animpri = 7;
                    damp_loc.animframe = 0;
                    player_sprite = FRAME(fall, 0);
                }
                if (damp_loc.zvel <= 0)
                    damp_loc.falling++;
            }
            if (!damp_loc.zvel && (damp_loc.collis.flags & 1)) {
                SOUND_SpotEffectDup(traverse_sounds.land_sound);
                damp_loc.anim = 200;
                damp_loc.animpri = 2;
                damp_loc.animframe = 0;
                player_sprite = FRAME(land, 0);
            }
            if (damp_loc.anim == 703) {
                MUZZLE(0, -10);
                player_sprite = FRAME(rjmp, damp_loc.animframe + 4);
            }
            break;
        case 500:
            if (NEW_ANIM)
                RESET_FRAME();
            else if ((damp_loc.animframe += TICKS) >= COUNT(side))
                damp_loc.animframe = 0;
            player_sprite = FRAME(side, damp_loc.animframe);
            MUZZLE(0, 0);
            break;
        case 807:
            if (NEW_ANIM) {
                RESET_FRAME();
                player_sprite = FRAME(slip, damp_loc.animframe);
            } else if (++damp_loc.animframe >= COUNT(slip)) {
                damp_loc.animframe = 0;
                damp_loc.anim = 808;
                player_sprite = FRAME(slide, damp_loc.animframe);
            } else {
                player_sprite = FRAME(slip, damp_loc.animframe);
            }
            break;
        case 808:
            if (NEW_ANIM)
                RESET_FRAME();
            else if ((damp_loc.animframe += TICKS) >= COUNT(slide))
                damp_loc.animframe -= COUNT(slide);
            player_sprite = FRAME(slide, damp_loc.animframe);
            break;
        case 810:
            if (NEW_ANIM)
                RESET_FRAME();
            else if ((++damp_loc.animframe) >= COUNT(bslide))
                damp_loc.animframe = COUNT(bslide) - 1;
            player_sprite = FRAME(bslide, damp_loc.animframe);
            break;
        case 809:
            if (NEW_ANIM)
                RESET_FRAME();
            else if ((damp_loc.animframe += TICKS) >= COUNT(fslide))
                damp_loc.animframe -= COUNT(fslide);
            player_sprite = FRAME(fslide, damp_loc.animframe);
            break;
        case 300:
            if (NEW_ANIM)
                RESET_FRAME();
            else if ((damp_loc.animframe += TICKS) >= COUNT(shot) - 1)
                damp_loc.animframe = 0;
            player_sprite = FRAME(shot, damp_loc.animframe);
            break;
        case 803:
            if (NEW_ANIM)
                RESET_FRAME();
            else
                damp_loc.animframe += TICKS;
            SOUND_SpotEffectOne(traverse_sounds.scope_in, 1);
            damp_loc.pivot_distance = 0;
            damp_loc.active = damp_loc.sprite_scale * damp_loc.pivot_height + 29;
            damp_loc.pivot_height = 4;
            if (!damp_loc.snipergo) {
                SOUND_SetConicSpace();
                damp_loc.snipergo = 1;
            }
            player_sprite = FRAME(still, 0);
            break;
        case 900:
            if (NEW_ANIM) {
                RESET_FRAME();
                SOUND_StopOne(traverse_sounds.breath_sample);
                SOUND_SpotEffectOne(traverse_sounds.scope_out, 1);
                damp_loc.pivot_distance = 8;
                damp_loc.pivot_height = 4.5f;
                damp_loc.active = -101;
            } else {
                strike_fade_in(8, menu_palette);
                damp_loc.fadedout = 0;
                damp_loc.animframe += TICKS;
                damp_loc.animpri = 0;
                damp_loc.pivot_distance = 8;
                damp_loc.pivot_height = 4.5f;
                damp_loc.active = -101;
            }
            player_sprite = FRAME(still, 0);
            break;
        case 901:
            if (NEW_ANIM) {
                RESET_FRAME();
                SOUND_StopOne(traverse_sounds.breath_sample);
            } else if ((damp_loc.animframe += TICKS) >= COUNT(bang) + COUNT(bflip) - 1) {
                damp_loc.animframe = COUNT(bang) + COUNT(bflip) - 1;
                damp_loc.animpri = 0;
            }
            if (damp_loc.animframe < COUNT(bang)) {
                player_sprite = FRAME(bang, damp_loc.animframe);
            } else {
                damp_loc.push_x = damp_loc.push_y = 0;
                player_sprite = FRAME(bflip, damp_loc.animframe - COUNT(bang));
            }
            break;
        case 1002:
            if (NEW_ANIM) {
                RESET_FRAME();
                SOUND_StopOne(traverse_sounds.breath_sample);
            } else if ((damp_loc.animframe += TICKS) >= COUNT(bang))
                damp_loc.animframe = COUNT(bang) - 1;
            player_sprite = FRAME(bang, damp_loc.animframe);
            break;
        case 805:
            if (NEW_ANIM) {
                player.pickupsvisible = 60;
                RESET_FRAME();
            } else {
                damp_loc.animframe += TICKS;
                if (detecttriggerframe(8, 1, previous, damp_loc.animframe)) {
                    player.pickupsvisible = 60;
                    activate_pickup();
                }
                if (damp_loc.animframe >= COUNT(spwep) - 1) {
                    damp_loc.animframe = COUNT(spwep) - 1;
                    damp_loc.animpri = 0;
                }
            }
            player_sprite = FRAME(spwep, damp_loc.animframe);
            break;
        case 101:
            if (NEW_ANIM)
                RESET_FRAME();
            else if ((damp_loc.animframe += TICKS) >= COUNT(idle) - 1) {
                damp_loc.animpri = 0;
                damp_loc.animframe = COUNT(idle) - 1;
            }
            player_sprite = FRAME(idle, damp_loc.animframe);
            break;
        case 100:
            if (NEW_ANIM)
                RESET_FRAME();
            else if ((damp_loc.animframe += TICKS) >= COUNT(still) - 1) {
                damp_loc.animpri = 0;
                damp_loc.animframe = COUNT(still) - 1;
            }
            player_sprite = FRAME(still, damp_loc.animframe);
            break;
        case 201:
            if (NEW_ANIM)
                RESET_FRAME();
            else if ((damp_loc.animframe += TICKS) >= COUNT(surf) - 1)
                damp_loc.animframe = 0;
            damp_loc.pivot_height = 4.5f;
            player_sprite = FRAME(surf, damp_loc.animframe);
            MUZZLE(-42, 12);
            break;
        case 801:
            if (NEW_ANIM) {
                RESET_FRAME();
            } else {
                if (damp_loc.animframe > COUNT(surfj) / 2) {
                    if ((damp_loc.animframe += TICKS) >= COUNT(surfj)) {
                        damp_loc.animframe = COUNT(surfj) - 1;
                        damp_loc.anim = 201;
                        damp_loc.animpri = 2;
                        damp_loc.pivot_height = 4.5f;
                    }
                } else {
                    if ((damp_loc.animframe += TICKS) > COUNT(surfj) / 2)
                        damp_loc.animframe = COUNT(surfj) / 2;
                }
                if (damp_loc.animframe >= COUNT(surfj) / 2) {
                    if ((damp_loc.pivot_height += SECONDS) > 4.5)
                        damp_loc.pivot_height = 4.5f;
                } else
                    damp_loc.pivot_height = 4.5 - damp_loc.animframe * .2;
                if (damp_loc.standface) {
                    if (damp_loc.animframe > COUNT(surfj) / 2 - 2) {
                        if (damp_loc.animframe < COUNT(surfj) / 2 + 1)
                            damp_loc.animframe = COUNT(surfj) / 2 + 1;
                    } else {
                        damp_loc.anim = 201;
                        damp_loc.animpri = 2;
                        damp_loc.pivot_height = 4.5f;
                    }
                }
            }
            player_sprite = FRAME(surfj, damp_loc.animframe);
            break;
        default:
            debug_error("Unknown Damp Animation");
            damp_loc.animpri = 0;
        }
        damp_loc.animlast = damp_loc.anim;
    }
    if ((!eventState || (damp_loc.sniper && damp_loc.snipergo < 2)) && GAME_STATE.drawscreen) {
        sprite_depth = object->avgz;
        draw_damp_anim(damp_loc.cursor_x, damp_loc.cursor_y + damp_loc.active, player_sprite, muzzle_sprite, muzzle_x, muzzle_y);
    }
    if (damp_loc.view_active)
        DrawAxisBox(&object->bbox.min, &object->bbox.max);
}

Triangle *push_damp(float dx, float dy, float dz, float step, Point3D *radius, Plane3D **plane)
{
    Point3D correction, end;
    struct { Point3D start, result; } trace;
    alien_data *alien;
    Object *part;
    int hits, i, contact;
    Triangle *hit_face = NULL;
    float clearance = .01f;

    if (!radius) {
        if (dz != 0.0) radius = &air_radius;
        else radius = &ground_radius;
    }
    trace.start.x = damp_loc.pos.x;
    trace.start.y = damp_loc.pos.y;
    if (dz == 0.0)
        clearance = .5f;
    trace.start.z = damp_loc.pos.z + radius->z + clearance;
    if (damp_loc.enable_control) {
        end.x = trace.start.x + dx;
        end.y = trace.start.y + dy;
        end.z = trace.start.z + dz;
        hit_face = cyl_bsp_coll(&trace.start, &end, radius, &trace.result, 4, BSP_DATA(damp_loc.arena),
                             step, plane, pushdampcallback);
        /* The neighboring sweep requires visible, loaded geometry and no mount. Its slide budget is
         * zero. */
        if (!hit_face && damp_loc.arenashow && !damp_loc.mat_loading && damp_loc.arenashowon && !damp_loc.controlalien) {
            end = trace.result;
            hit_face = cyl_bsp_coll(&trace.start, &end, radius, &trace.result, 0, BSP_DATA(damp_loc.arenashow),
                                 step, plane, pushdampcallback);
        }
        dx = trace.result.x - trace.start.x;
        dy = trace.result.y - trace.start.y;
        dz = trace.result.z - trace.start.z;
    } else if (plane)
        *plane = NULL;

    damp_loc.bbox.min.x = trace.start.x - radius->x;
    damp_loc.bbox.max.x = trace.start.x + radius->x;
    damp_loc.bbox.min.y = trace.start.y - radius->y;
    damp_loc.bbox.max.y = trace.start.y + radius->y;
    damp_loc.bbox.min.z = trace.start.z - radius->z;
    damp_loc.bbox.max.z = trace.start.z + radius->z;
    if (damp_loc.enemies && collide_aliens) {
        BoundBox sweep, expanded;
        hits = 0;
        sweep = damp_loc.bbox;
        if (dx < 0.0) sweep.min.x += dx;
        else sweep.max.x += dx;
        if (dy < 0.0) sweep.min.y += dy;
        else sweep.max.y += dy;
        if (dz < 0.0) sweep.min.z += dz;
        else sweep.max.z += dz;
        end.x = trace.start.x + dx;
        end.y = trace.start.y + dy;
        end.z = trace.start.z + dz;
        for (alien = damp_loc.arena->alive_alien; alien; alien = alien->next) {
            if (!ALIEN_KIND(alien).alive || !alien->hitpts || (alien->flags & 0x810) ||
                alien == damp_loc.controlalien)
                continue;
            if (damp_loc.alienplat == alien)
                sweep.min.z = damp_loc.pos.z + 1;
            else {
                sweep.min.z = damp_loc.bbox.min.z;
                if (dz < 0)
                    sweep.min.z += dz;
            }
            if (!hit_bbox_bbox(&sweep, ALIEN_BOX(alien)))
                continue;
            part = alien->model->objlist;
            for (i = 0; i < alien->model->numobjs; i++, part++) {
                if ((alien->flags & 0x100000) && (DISABLED_PARTS(alien) & (1u << i)))
                    continue;
                if (HIDE_FLAGS(alien) & (1u << i))
                    continue;
                if (!hit_bbox_bbox(&sweep, &part->tf_bbox))
                    continue;
                damp_loc.aliencoll = alien;
                expanded.min.x = part->tf_bbox.min.x - radius->x;
                expanded.max.x = part->tf_bbox.max.x + radius->x;
                expanded.min.y = part->tf_bbox.min.y - radius->y;
                expanded.max.y = part->tf_bbox.max.y + radius->y;
                expanded.min.z = part->tf_bbox.min.z - radius->z;
                expanded.max.z = part->tf_bbox.max.z + radius->z;
                contact = hit_vec_bbox_2_noz(&trace.start, &end, &expanded, &trace.result, &correction);
                if (contact) {
                    if (!hits || contact == 2)
                        end = correction;
                    else
                        end = trace.result;
                    hits++;
                }
            }
        }
        if (damp_loc.enable_control && hits) {
            cyl_bsp_coll(&trace.start, &end, radius, &trace.result, 0, BSP_DATA(damp_loc.arena), step, NULL, NULL);
            dx = trace.result.x - trace.start.x;
            dy = trace.result.y - trace.start.y;
            dz = trace.result.z - trace.start.z;
        } else {
            dx = end.x - trace.start.x;
            dy = end.y - trace.start.y;
            dz = end.z - trace.start.z;
        }
    }
    damp_loc.pos.x += dx;
    damp_loc.pos.y += dy;
    damp_loc.pos.z += dz;
    return hit_face;
}

void pushdampcallback(Plane3D *plane, Triangle *tri, Point3D *hit, int flags)
{
    BSP_RegisterHit(damp_loc.arena, tri, 0, 8, -11, hit, &damp_loc.pos, &damp_loc.lastloc);
}
void tmove_damp(void)
{
    float s;
    Point3D hit;
    float c;
    float rate;
    float floor_z;
    int react;
    Point3D test;
    char path[256];

    damp_loc.aliencoll = NULL;
    damp_loc.fwdbck = roll_set = 0;
    if (damp_loc.flight) {
        ENDLEV_HandleDamp();
        return;
    }
    next_damp_animpri = next_damp_anim = 0;
    if (damp_loc.anim == 600 || damp_loc.anim == 601 || damp_loc.anim == 300 ||
        damp_loc.anim == 400 || damp_loc.anim == 500)
        damp_loc.animpri = 0;

    if (damp_loc.controlalien) {
        if (!(damp_loc.controlalien->flags & CONTROLLED)) {
            sincosd(damp_loc.vpn, &s, &c);
            if (damp_loc.draw_flags & CONTROL_BOARD) {
                damp_loc.anim = 100;
                damp_loc.animpri = 0;
                MOTION(damp_loc.controlalien).vel.x = (damp_loc.forward*c + damp_loc.side*s) * 30 * 1.1;
                MOTION(damp_loc.controlalien).vel.y = (damp_loc.forward*s - damp_loc.side*c) * 30 * 1.1;
                MOTION(damp_loc.controlalien).vel.z = damp_loc.zvel;
                MOTION(damp_loc.controlalien).ginertia = 64;
                MOTION(damp_loc.controlalien).ainertia = 0;
                MOTION(damp_loc.controlalien).pos.x = damp_loc.pos.x;
                MOTION(damp_loc.controlalien).pos.y = damp_loc.pos.y;
                MOTION(damp_loc.controlalien).pos.z = damp_loc.pos.z;
                damp_loc.falling = 1;
                SOUND_StopOne(SOUND_Lookup("SKI"));
                SOUND_StopOne(SOUND_Lookup("SKILAND"));
                SOUND_StopOne(SOUND_Lookup("SKITURN"));
            } else if (damp_loc.draw_flags & CONTROL_BOMBER) {
                damp_loc.controlalien->flags &= ~16;
                eventState = 0;
                STOP_MOTION();
            } else if (damp_loc.draw_flags & CONTROL_DROID) {
                damp_loc.anim = 703;
                damp_loc.animpri = 7;
                damp_loc.jumping = 1;
                damp_loc.hold = 0;
                damp_loc.zvel = 40;
                damp_loc.landing = damp_loc.jump_lock = 1;
                damp_loc.forward = 2.f/3;
                SOUND_StopOne(traverse_sounds.droid_sound);
            }
            damp_loc.controlalien = NULL;
        } else if (damp_loc.draw_flags & CONTROL_DROID) {
            DAMP_ControlAlertDroid();
            DAMP_PickupControls();
        } else if (damp_loc.draw_flags & CONTROL_BOARD) {
            DAMP_ControlSnowBoard();
            DAMP_PickupControls();
        } else if (damp_loc.draw_flags & CONTROL_BOMBER) {
            DAMP_ControlBomber();
            DAMP_PickupControls();
        } else {
            debug_error("Unrecognised controlalien");
            damp_loc.controlalien->flags &= ~CONTROLLED;
            damp_loc.controlalien = NULL;
        }
    } else if (damp_loc.sniper) {
        if (!damp_loc.snipergo)
            STOP_MOTION();
        else {
            DAMP_SniperControls();
            DAMP_SniperPickupControls();
        }
    } else if (damp_loc.anim >= 800) {
        STOP_MOTION();
        if (damp_loc.anim == 901 && (damp_loc.push_x || damp_loc.push_y)) {
            Point3D delta = {0, 0, 0};
            delta.x = damp_loc.push_x;
            delta.y = damp_loc.push_y;
            if (damp_loc.standface)
                FAN_CheckConveyors(damp_loc.arena, &damp_loc.pos, &delta, damp_loc.standface);
            push_damp(delta.x, delta.y, delta.z, .75f, NULL, NULL);
            DAMP_LoseInertia(&damp_loc.push_x, .1f);
            DAMP_LoseInertia(&damp_loc.push_y, .1f);
        }
        DAMP_HandleSliding();
        DAMP_HandleJumping(NULL);
        DAMP_HandleLooking();
        DAMP_PickupControls();
    } else {
        DAMP_StandardControls();
        DAMP_PickupControls();
        if (damp_loc.alienplat && damp_loc.platlocked)
            damp_loc.aliencoll = damp_loc.alienplat;
        if (damp_loc.aliencoll && ALIEN_KIND(damp_loc.aliencoll).alive &&
            (damp_loc.aliencoll->flags & CONTROLLED) && !damp_loc.controlalien && !damp_loc.firing) {
            damp_loc.controlalien = damp_loc.aliencoll;
            if ((strmatch("XD", damp_loc.controlalien->model->ename) ||
                 strmatch("XD2", damp_loc.controlalien->model->ename)) && !damp_loc.firing && !damp_loc.falling) {
                damp_loc.draw_flags = 0x10039;
                damp_loc.controlalien->flags |= 0x80000;
                damp_loc.targetvpn = MOTION(damp_loc.controlalien).vpn;
                damp_loc.pos = MOTION(damp_loc.controlalien).pos;
                next_damp_animpri = next_damp_anim = 0;
                STOP_MOTION();
            } else if (strmatch("XSNOWB", damp_loc.controlalien->model->ename)) {
                damp_loc.draw_flags = 0x20002;
                damp_loc.controlalien->flags |= 0x80800;
                if (damp_loc.platlocked) {
                    sniper_forceout();
                    damp_loc.platlocked = 0;
                }
                damp_loc.controlalien->flags &= ~0x800100;
                next_damp_animpri = next_damp_anim = 0;
                damp_loc.targetvpn = MOTION(damp_loc.controlalien).vpn;
                STOP_MOTION();
            } else if (strmatch("X_STRIKE", damp_loc.controlalien->model->ename) ||
                       strmatch("XE", damp_loc.controlalien->model->ename)) {
                damp_loc.draw_flags = 0x40031;
                damp_loc.vpn = MOTION(damp_loc.controlalien).vpn;
                next_damp_anim = 0;
                next_damp_animpri = 0;
                eventState = 1;
                view_reset = 0;
                damp_loc.pos = MOTION(damp_loc.controlalien).pos;
                eventPosition.x = eventPosition.y = 0;
                damp_loc.view_active = 0;
                eventPosition.z = 50;
                damp_loc.forward = 300;
                damp_loc.side = 180;
                damp_loc.turn = damp_loc.zoom_speed = 0;
                damp_loc.brun_bombs = 10;
                damp_loc.brun_bomb_timer = 1;
            } else
                debug_error("Unrecognised controlalien");
        }
    }

    if (!roll_set) {
        if (VIEW.vup_ang > 0) {
            rate = VIEW.vup_ang * .35;
            if (rate > 2.5) rate = 2.5;
            if (rate < .05) rate = .05f;
            VIEW.vup_ang -= rate * DT;
            if (VIEW.vup_ang < 0) VIEW.vup_ang = 0;
        } else if (VIEW.vup_ang < 0) {
            rate = -VIEW.vup_ang * .35;
            if (rate > 2.5) rate = 2.5;
            if (rate < .05) rate = .05f;
            VIEW.vup_ang += rate * DT;
            if (VIEW.vup_ang > 0) VIEW.vup_ang = 0;
        }
    }
    damp_debug_keys();
    /* Movement above uses the previous control sample. Refresh the axes for subsequent updates. */
    input_read_axes();
    if (!GAME_STATE.no_die && !player.health) {
        memset(&control, 0, sizeof(control));
        if (!damp_loc.death_timer)
            damp_loc.death_timer = DEATH_TICKS;
        else {
            damp_loc.death_timer -= TICKS;
            if (damp_loc.death_timer < 210 && damp_loc.pos.z >= damp_loc.lastloc.z)
                damp_loc.death_timer -= 30;
            if (damp_loc.death_timer < 1)
                damp_loc.death_timer = 1;
        }
    }
    DAMP_HandlePickups();
    if (!damp_loc.animpri && !next_damp_animpri) {
        if ((damp_loc.idle || rndint(100) < 5) && !damp_loc.controlalien) {
            damp_loc.idle = 0;
            next_damp_anim = 101;
            next_damp_animpri = 1;
        } else {
            damp_loc.animlast = 0;
            next_damp_anim = 100;
            next_damp_animpri = 1;
        }
    }
    if (damp_loc.anim == 1002 || damp_loc.death_timer == 1) {
        damp_loc.hurtlut += SECONDS * 100;
        if (damp_loc.hurtlut > 255) {
            damp_loc.hurtlut = 0;
            player.deaths++;
            captureThumbnail(&save_preview);
            /* Capture LASTGAME before traversal teardown releases the live state. */
            SavePath("LASTGAME", path);
            strcat(path, ".SAV");
            SAVE_RecordGame(path, &save_preview, 1);
            gfx_fadeout(60);
            clearVideo();
            traversal_finit();
            options_init(1);
            return;
        }
    } else {
        if (!GAME_STATE.no_die && !player.health)
            damp_loc.hurtmeter = 5;
        react = damp_loc.hurtmeter >= 5.f && !damp_loc.hang && !damp_loc.controlalien;
        if (react && (damp_loc.zvel || !(damp_loc.collis.flags & 1))) {
            test = damp_loc.pos;
            test.z -= 13;
            if (!intersect_bsp(&damp_loc.pos, &test, BSP_DATA(damp_loc.arena), &hit))
                react = 0;
            else if (damp_loc.zvel > -64.0)
                damp_loc.zvel = -64;
        }
        if (react) {
            if (damp_loc.sniper)
                sniper_forceout();
            if (damp_loc.fadedout) {
                strike_fade_in(1, menu_palette);
                damp_loc.fadedout = 0;
            }
            if (!GAME_STATE.no_die && !player.health) {
                if (demo.playing) {
                    SAVE_StopDemoPlayback();
                    clear_key_bits();
                    GAME_STATE.illegal_demo = 1;
                } else {
                    next_damp_anim = 1002;
                    next_damp_animpri = 10;
                }
            } else {
                next_damp_anim = 901;
                next_damp_animpri = 9;
            }
            damp_loc.hurtmeter = damp_loc.lookud = 0;
            damp_loc.indestructible = 3;
            if (damp_loc.firing) {
                damp_loc.firing = 0;
                damp_chaingunsound(0);
            }
        }
        if (damp_loc.hurtmeter > 5.f)
            damp_loc.hurtmeter = 5;
        if (damp_loc.hurtmeter > 0)
            damp_loc.hurtmeter -= SECONDS * 2;
        if (damp_loc.indestructible > 0)
            damp_loc.indestructible -= SECONDS;
    }
    if (next_damp_animpri > damp_loc.animpri) {
        damp_loc.anim = next_damp_anim;
        damp_loc.animpri = next_damp_animpri;
    }
    if (damp_loc.alienplat && damp_loc.platlocked) {
        damp_loc.pos.x = MOTION(damp_loc.alienplat).pos.x;
        damp_loc.pos.y = MOTION(damp_loc.alienplat).pos.y;
        floor_z = MOTION(damp_loc.alienplat).pos.z + damp_loc.collis.platlockheight;
        if (damp_loc.pos.z < floor_z)
            damp_loc.pos.z = floor_z;
    }
    if (damp_loc.level_ending) {
        if (damp_loc.anim != 1000) {
            if (damp_loc.sniper) sniper_forceout();
            STOP_MOTION();
            damp_loc.animlast = 0;
            damp_loc.anim = 1000;
            damp_loc.animframe = 0;
            damp_loc.animpri = 10;
        }
        if (!(damp_loc.collis.flags & 1)) {
            damp_loc.flight = 1;
            damp_loc.anim = 1001;
            damp_loc.animpri = 10;
        }
    }
}

/* Mac suggests dampanim. Keep the PC catalog name for the claim. */
byte *anim_step_dir(Animation *anim, int direction, int *draw_flags)
{
    if (damp_loc.animlast != damp_loc.anim) {
        damp_loc.animframe = 0;
        *draw_flags = 0;
    } else if (direction > 0) {
        damp_loc.animframe += g_timing.ticks;
        if (damp_loc.animframe >= anim->frames)
            damp_loc.animframe = 0;
    } else {
        damp_loc.animframe -= g_timing.ticks;
        if (damp_loc.animframe < 0)
            damp_loc.animframe = anim->frames - 1;
    }
    return (byte *)anim + anim->offset[damp_loc.animframe];
}

byte *damp_run_anim_frame(Animation *anim, int direction, int *draw_flags)
{
    float stride;

    if (damp_loc.animlast != damp_loc.anim) {
        *draw_flags = 0;
        damp_loc.run_frame = 0;
    } else {
        if (damp_loc.forward > 0) {
            if (damp_loc.forward > 2.0 / 3.0)
                stride = damp_loc.forward * 1.5000000000000002 * 0.25 + 0.75;
            else
                stride = damp_loc.forward * 1.5000000000000002 * 0.75 + 0.25;
        } else {
            if (damp_loc.forward < -2.0 / 3.0)
                stride = damp_loc.forward * 1.5000000000000002 * 0.25 - 0.75;
            else
                stride = damp_loc.forward * 1.5000000000000002 * 0.75 - 0.25;
        }
        damp_loc.run_frame += g_timing.dt_ticks * stride;
        {
            float frames = anim->frames;
            if (damp_loc.run_frame >= frames)
                damp_loc.run_frame -= frames;
            else if (damp_loc.run_frame < 0)
                damp_loc.run_frame += frames;
        }
    }
    damp_loc.animframe = (int)damp_loc.run_frame;
    return (byte *)anim + anim->offset[damp_loc.animframe];
}

void read_damp_anims(void)
{
    binfile_get_abb("K_BANG", &anim_bang);
    binfile_get_abb("K_BFLIP", &anim_bflip);
    binfile_get_abb("K_CHUTE", &anim_chute);
    binfile_get_abb("K_CHUTEC", &anim_chutec);
    binfile_get_abb("K_CRASHL", &anim_crashl);
    binfile_get_abb("K_FALL", &anim_fall);
    binfile_get_abb("K_FLOATC", &anim_floatc);
    binfile_get_abb("K_HANG", &anim_hang);
    binfile_get_abb("K_IDLE", &anim_idle);
    binfile_get_abb("K_JUMP", &anim_jump);
    binfile_get_abb("K_LAND", &anim_land);
    binfile_get_abb("K_LOOKD", &anim_lookd);
    binfile_get_abb("K_LOOKU", &anim_looku);
    binfile_get_abb("K_MUZZF", &anim_muzzf);
    binfile_get_abb("K_RJMP", &anim_rjmp);
    binfile_get_abb("K_RUN", &anim_run);
    binfile_get_abb("K_RUNFIR", &anim_runfir);
    binfile_get_abb("K_SHOT", &anim_shot);
    binfile_get_abb("K_SIDE", &anim_side);
    binfile_get_abb("K_SPWEP", &anim_spwep);
    binfile_get_abb("K_STILL", &anim_still);
    binfile_get_abb("K_TAKEOF", &anim_takeof);
    binfile_get_abb("K_TRN45", &anim_trn45);
    sound_get_binfile_abb("K_BSLIDE", &anim_bslide);
    sound_get_binfile_abb("K_FSLIDE", &anim_fslide);
    sound_get_binfile_abb("K_SLIDE", &anim_slide);
    sound_get_binfile_abb("K_SLIP", &anim_slip);
    sound_get_binfile_abb("K_SURF", &anim_surf);
    sound_get_binfile_abb("K_SURFJ", &anim_surfj);
}

void free_damp_anims(void)
{
}

void DAMP_SniperControls(void)
{
    float accel, drag, s, c, dx, dy;
    Point3D delta;
    int axes = 0, side = 0;

    damp_loc.firing = 0;
    DAMP_ApplyGravity();
    if (damp_loc.standface) {
        if (damp_loc.standface->extra.flags & 4) {
            accel = .5f;
            drag = .1f;
        } else
            accel = drag = 1;
    } else
        drag = accel = .75f;
    if (control.sidestep_accel) {
        DAMP_AddToInertia(&damp_loc.turn, control.sidestep_accel * accel, control.sidestep_max * .25);
        side = 1;
    } else
        DAMP_LoseInertia2(&damp_loc.turn, drag * SLOW_DRAG, drag * FAST_DRAG, 2.f/3);
    if (damp_loc.turn != 0.0) {
        sincosd(damp_loc.vpn, &s, &c);
        delta.x = damp_loc.turn * DT * s;
        delta.y = -damp_loc.turn * DT * c;
        delta.z = 0;
        push_damp(delta.x, delta.y, 0, .75f, NULL, NULL);
    }
    if (damp_loc.gravity && (damp_loc.zvel < -30 || damp_loc.zvel > 0) && !(damp_loc.collis.flags & 1)) {
        sprintf(diagnostic_buffer, "Vel: %6.2f", damp_loc.zvel);
        sniper_forceout();
    }
    if (control.sniper_turn_accel && !side) {
        DAMP_AddToInertiaFD(&damp_loc.side, control.sniper_turn_accel, control.sniper_turn_max);
        axes |= 2;
    }
    if (control.sniper_pitch_accel) {
        DAMP_AddToInertiaFD(&damp_loc.forward, control.sniper_pitch_accel, control.sniper_pitch_max);
        axes |= 1;
    }
    if (!axes && config.mouseon && !side) {
        dx = mouse.mouse_dx * .12;
        dy = mouse.mouse_dy * .12;
        if (config.mouseyreversed) dy = -dy;
        VIEW.vpn_zang += dy * DT * VIEW.width * SCOPE_FACTOR;
        if (VIEW.vpn_zang < -50) VIEW.vpn_zang = -50;
        else if (VIEW.vpn_zang > 50.f) VIEW.vpn_zang = 50;
        damp_loc.vpn -= dx * DT * VIEW.width * SCOPE_FACTOR;
        if (damp_loc.vpn >= 360.f) damp_loc.vpn -= 360;
        if (damp_loc.vpn < 0) damp_loc.vpn += 360;
    }
    if (!(axes & 1))
        DAMP_LoseInertia2(&damp_loc.forward, 32.f/30, 1.6f, 4);
    if (!(axes & 2))
        DAMP_LoseInertia2(&damp_loc.side, 32.f/30, 1.6f, 4);
    if (damp_loc.forward != 0.0) {
        VIEW.vpn_zang += damp_loc.forward * DT * VIEW.width * SCOPE_FACTOR;
        if (VIEW.vpn_zang < -50) VIEW.vpn_zang = -50;
        else if (VIEW.vpn_zang > 50.f) VIEW.vpn_zang = 50;
    }
    if (damp_loc.side != 0.0) {
        damp_loc.vpn -= damp_loc.side * DT * VIEW.width * SCOPE_FACTOR;
        if (damp_loc.vpn >= 360.f) damp_loc.vpn -= 360;
        if (damp_loc.vpn < 0) damp_loc.vpn += 360;
    }
    if (damp_loc.snipergo) {
        if (control.sniper || FAN_FaceIsConveyor(damp_loc.arena, damp_loc.standface)) {
            damp_loc.sniper = 0;
            next_damp_anim = 900;
            next_damp_animpri = 9;
            if (!damp_loc.fadedout) {
                strike_fade_out(8, menu_palette);
                damp_loc.fadedout = 1;
            }
            clearVideo();
            VIEW.vpn_zang = damp_loc.arena->normalzang;
            damp_loc.lookud = 0;
            GAME_STATE.scope_view = 0;
            VIEW.width = 2.4f;
            SOUND_StopOne(traverse_sounds.breath_sample);
            SOUND_SpotEffectOne(traverse_sounds.scope_out, 1);
            damp_loc.pivot_distance = 8;
            damp_loc.pivot_height = 4.5f;
            damp_loc.active = -101;
            STOP_MOTION();
            SOUND_SetSphereSpace();
            SOUND_StopOne(traverse_sounds.sniper_lock_sample);
        }
        /* The original shot delay advances through draw_target calls. Preserve the draw-count threshold
         * in stereo. */
        if (control.fire && damp_loc.bullet_hyst >= 5 && player.load_time == 0.0)
            create_bullet();
        DAMP_HandleSniperLockManual();
    }
}

void DAMP_HandleSniperLockManual(void)
{
    float limit, height;

    if (!damp_loc.sniper || !damp_loc.snipergo)
        return;
    limit = 999;
    if (damp_loc.enemylock) {
        height = ALIEN_BOX(damp_loc.lockalien)->max.z - ALIEN_BOX(damp_loc.lockalien)->min.z;
        if (height < 10)
            height = 10;
        damp_loc.lock_scale = DISTANCE(&damp_loc.pos, &MOTION(damp_loc.lockalien).pos);
        damp_loc.lock_scale = height * 1.5 / damp_loc.lock_scale;
        limit = damp_loc.lock_scale * .25;
    }
    if (limit > .25)
        limit = .25f;

    if (control.sniper_zoomin_accel)
        DAMP_AddToInertia(&damp_loc.zoom_speed, control.sniper_zoomin_accel, control.sniper_zoomin_max);
    else
        DAMP_LoseInertia(&damp_loc.zoom_speed, .015f);

    if (damp_loc.zoom_speed < 0) {
        if (VIEW.width > limit) {
            VIEW.width *= 1.0 / (1.0 - damp_loc.zoom_speed);
            SOUND_SpotEffectOne(traverse_sounds.sniper_lock_sample, 0);
            if (VIEW.width <= limit)
                VIEW.width = limit;
        } else
            SOUND_StopOne(traverse_sounds.sniper_lock_sample);
    } else if (damp_loc.zoom_speed > 0 && VIEW.width < 1.0) {
        SOUND_SpotEffectOne(traverse_sounds.sniper_lock_sample, 0);
        VIEW.width *= 1.0 + damp_loc.zoom_speed;
    } else
        SOUND_StopOne(traverse_sounds.sniper_lock_sample);
    if (VIEW.width >= 1.0)
        VIEW.width = 1;
}
extern int force_edge_color;


void damp_debug_keys(void)
{
    if (GAME_STATE.view_codes && keys.values[47]) {
        eventPosition.z -= DT;
        if (eventPosition.z < 20.0) eventPosition.z = 20;
    }
    if (GAME_STATE.view_codes && keys.values[48]) {
        eventPosition.z += DT;
        if (eventPosition.z > 200.0) eventPosition.z = 200;
    }
    if (FIELD(hotkeys_enabled) && GAME_STATE.detail_codes && keys.values[14]) {
        damp_loc.gravity = !damp_loc.gravity;
        damp_loc.enable_control = damp_loc.gravity;
        if (!damp_loc.gravity && !FIELD(damp_snipergo)) {
            FIELD(damp_anim) = 100;
            next_damp_anim = 100;
            damp_loc.animlast = 0;
            damp_loc.animpri = 0;
            next_damp_animpri = 0;
            damp_loc.zvel = 0;
            damp_loc.hang = 0;
            damp_loc.chuting = 0;
            damp_loc.falling = 0;
            damp_loc.jumping = 0;
        }
    }
    if (GAME_STATE.cheat_mode && keys.values[24])
        FIELD(damp_enemies) = !FIELD(damp_enemies);
    if (GAME_STATE.cheat_mode && keys.values[16]) {
        if (++FIELD(sky_mode) > 1) FIELD(sky_mode) = -1;
    }
    if (FIELD(hotkeys_enabled) && GAME_STATE.detail_codes && keys.values[19]) {
        damp_loc.pos.z += SECONDS * 66.66667;
        damp_loc.zvel = 0;
    } else if (FIELD(hotkeys_enabled) && GAME_STATE.detail_codes && keys.values[22]) {
        damp_loc.pos.z -= SECONDS * 66.66667;
        damp_loc.zvel = 0;
    }
    if (GAME_STATE.view_codes && keys.values[29]) {
        float width = VIEW.width;
        VIEW.width = width * 1.05;
    } else if (GAME_STATE.view_codes && keys.values[30]) {
        float width = VIEW.width;
        VIEW.width = width * 0.95238095238095233;
    }
    if (GAME_STATE.view_codes && keys.values[27]) {
        damp_loc.arena->normalzang -= DT * 4.0 * .2;
        if (damp_loc.arena->normalzang < -30) damp_loc.arena->normalzang = -30;
        VIEW.vpn_zang = damp_loc.arena->normalzang;
    } else if (GAME_STATE.view_codes && keys.values[28]) {
        damp_loc.arena->normalzang += DT * 4.0 * .2;
        if (damp_loc.arena->normalzang > 30) damp_loc.arena->normalzang = 30;
        VIEW.vpn_zang = damp_loc.arena->normalzang;
    }
    if (GAME_STATE.view_codes && keys.values[26]) {
        VIEW.zoff -= DT * .1111111;
        if (VIEW.zoff < -25) VIEW.zoff = -25;
    } else if (GAME_STATE.view_codes && keys.values[25]) {
        VIEW.zoff += DT * .1111111;
        if (VIEW.zoff > 25) VIEW.zoff = 25;
    }
    if (GAME_STATE.view_codes && keys.values[45])
        damp_loc.active--;
    else if (GAME_STATE.view_codes && keys.values[46])
        damp_loc.active++;

    {
        char text[100];

        if (keys.values[41])
            FIELD(forcepcorrect) = !FIELD(forcepcorrect);
        if (GAME_STATE.cheat_mode && keys.values[38]) {
            FIELD(view_active) = !FIELD(view_active);
            view_reset = !view_reset;
        }
        if (GAME_STATE.cheat_mode && keys.values[39])
            GAME_STATE.quit_game = 1;
        if (GAME_STATE.cheat_mode && keys.values[37])
            force_edge_color = !force_edge_color;
        if (GAME_STATE.cheat_mode && keys.values[32]) {
            sprintf(text, "Stats arena %s", damp_loc.arena->name);
            debug_error(text);
            MemBlockStats();
        }
    }
}

/* Mac and PS1 name this DAMP_ShakeScreen. */
void DAMP_ShakeScreen(float amount)
{
    if (damp_loc.shakesize < amount)
        damp_loc.shakesize = amount;
}
void DAMP_StandardControls(void)
{
    int axes = 0, moving_forward = 0;
    float c, s, drag, accel, turn, y, x;
    Point3D delta;

    if (damp_loc.level_ending)
        return;
    if (damp_loc.standface) {
        if (damp_loc.standface->extra.flags & 4) {
            accel = .5f;
            drag = .1f;
        } else
            accel = drag = 1;
    } else
        drag = accel = .75f;
    sincosd(damp_loc.vpn, &s, &c);
    if (control.sidestep_accel) {
        DAMP_AddToInertia(&damp_loc.side, control.sidestep_accel * accel, control.sidestep_max);
        axes |= 2;
    }
    /* On foot and on the droid this counter holds a direction latch. The board uses it as elapsed
     * steering ticks. */
    if (control.turn_accel && !damp_loc.newturnhyst) {
        if (!control.mouse4turn)
            DAMP_AddToInertiaFD(&damp_loc.turn, control.turn_accel, control.turn_max);
        else
            DAMP_AddToInertia(&damp_loc.turn, control.turn_accel, control.turn_max);
        axes |= 8;
    }
    if (damp_loc.newturnhyst > 2)
        damp_loc.newturnhyst = 0;
    else if (damp_loc.newturnhyst == 1 && control.turn_accel >= 0)
        damp_loc.newturnhyst = 0;
    else if (damp_loc.newturnhyst == 2 && control.turn_accel <= 0)
        damp_loc.newturnhyst = 0;

    if (control.move_accel && (!damp_loc.alienplat || !damp_loc.platlocked)) {
        damp_loc.fwdbck = 1;
        DAMP_AddToInertia(&damp_loc.forward, control.move_accel, control.move_max);
        axes |= 1;
        moving_forward = control.move_accel > 0;
        turn = control.turn_accel * control.move_accel;
        if (turn < 0) {
            roll_set = 1;
            VIEW.vup_ang -= DT * .25;
            if (VIEW.vup_ang > 0) VIEW.vup_ang -= 2;
            if (VIEW.vup_ang < -10) VIEW.vup_ang = -10;
        } else if (turn > 0) {
            roll_set = 1;
            VIEW.vup_ang += DT * .25;
            if (VIEW.vup_ang < 0) VIEW.vup_ang += 2;
            if (VIEW.vup_ang > 10.f) VIEW.vup_ang = 10;
        }
    }
    if (!(axes & 1))
        DAMP_LoseInertia2(&damp_loc.forward, drag * SLOW_DRAG, drag * FAST_DRAG, 2.f/3);
    if (!(axes & 2))
        DAMP_LoseInertia2(&damp_loc.side, drag * SLOW_DRAG, drag * FAST_DRAG, 2.f/3);
    if (!(axes & 8))
        DAMP_LoseInertia2(&damp_loc.turn, .55f, 1.6f, 4);

    delta.x = delta.y = delta.z = 0;
    if (damp_loc.standface)
        FAN_CheckConveyors(damp_loc.arena, &damp_loc.pos, &delta, damp_loc.standface);
    if (damp_loc.forward != 0.0) {
        if (!(axes & 4)) {
            next_damp_anim = 600;
            next_damp_animpri = 6;
            if (damp_loc.forward < 0.0)
                damp_loc.animdir = -1;
            else
                damp_loc.animdir = 1;
            axes |= 4;
        }
        delta.x += damp_loc.forward * DT * c;
        delta.y += damp_loc.forward * DT * s;
    }
    if (damp_loc.side != 0.0) {
        if (!(axes & 4)) {
            next_damp_anim = 500;
            next_damp_animpri = 5;
        }
        delta.x += damp_loc.side * DT * s;
        delta.y -= damp_loc.side * DT * c;
    }
    if (damp_loc.turn != 0.0) {
        if (!(axes & 6)) {
            next_damp_anim = 400;
            next_damp_animpri = 4;
        }
        damp_loc.vpn -= damp_loc.turn * DT;
        if (damp_loc.vpn >= 360.f) damp_loc.vpn -= 360;
        if (damp_loc.vpn < 0) damp_loc.vpn += 360;
    }
    x = damp_loc.pos.x;
    y = damp_loc.pos.y;
    push_damp(delta.x, delta.y, delta.z, .75f, NULL, NULL);
    if (next_damp_anim == 600 && damp_loc.pos.x == x && damp_loc.pos.y == y)
        next_damp_animpri = next_damp_anim = 0;
    DAMP_HandleSliding();
    DAMP_HandleJumping(&delta);
    DAMP_HandleLooking();
    if (moving_forward && damp_loc.falling > 20.f) {
        if (damp_loc.falling > 60.f) damp_loc.falling = 60;
        damp_loc.falling -= DT * 1.75;
        if (damp_loc.falling < 20.f) damp_loc.falling = 20;
    }
    if (control.itemuse) {
        if (damp_loc.wmib)
            activate_wmib();
        else if (player.npickups) {
            if (player.pickups[player.activepickup].type != 6 &&
                (!damp_loc.activepowerup ||
                 player.pickups[player.activepickup].type == 1 ||
                 player.pickups[player.activepickup].type == 8 ||
                 player.pickups[player.activepickup].type == 9)) {
                if (!damp_loc.zvel && (damp_loc.collis.flags & 1)) {
                    next_damp_anim = 805;
                    next_damp_animpri = 8;
                } else if (damp_loc.anim == 701 || damp_loc.anim == 702 || damp_loc.anim == 703) {
                    player.pickupsvisible = 60;
                    activate_pickup();
                }
            }
        }
    }
    if (control.sniper && damp_loc.animpri < 8 && next_damp_animpri < 8 &&
        (!damp_loc.gravity || (!damp_loc.zvel && (damp_loc.collis.flags & 1) && !FAN_FaceIsConveyor(damp_loc.arena, damp_loc.standface)))) {
        damp_loc.firing = 0;
        damp_chaingunsound(0);
        damp_loc.sniper = !damp_loc.sniper;
        next_damp_anim = 803;
        next_damp_animpri = 8;
        damp_loc.snipergo = 0;
        STOP_MOTION();
    }
    if (control.fire && damp_loc.animpri <= 7 && next_damp_animpri <= 7) {
        if (!damp_loc.firing) {
            damp_loc.firing = 1;
            damp_chaingunsound(1);
        }
        if (next_damp_anim == 701 || next_damp_anim == 700 || next_damp_anim == 400 ||
            next_damp_anim == 500 || next_damp_anim == 703 || next_damp_anim == 702)
            return;
        if (next_damp_anim == 600) {
            next_damp_anim = 601;
            next_damp_animpri = 6;
        } else {
            next_damp_anim = 300;
            next_damp_animpri = 3;
        }
    } else if (damp_loc.firing) {
        damp_loc.firing = 0;
        damp_chaingunsound(0);
    }
}

void DAMP_LoseInertia(float *velocity, float friction)
{
    double previous = *velocity;
    float step = friction * g_timing.dt_ticks;

    if (previous > 0.0) {
        *velocity -= step;
        if (*velocity < 0.0)
            *velocity = 0;
    } else if (previous < 0.0) {
        *velocity += step;
        if (*velocity > 0.0)
            *velocity = 0;
    }
}

/* Mac and PS1 name this DAMP_LoseInertia2. */
void DAMP_LoseInertia2(float *velocity, float friction, float fast_friction, float threshold)
{
    float fast_step = fast_friction * g_timing.dt_ticks;
    float step;
    double previous;

    if (*velocity > threshold) {
        *velocity -= fast_step;
        if (*velocity < 0.0)
            *velocity = 0;
        return;
    }
    previous = *velocity;
    step = friction * g_timing.dt_ticks;
    if (previous > 0.0) {
        *velocity -= step;
        if (*velocity < 0.0)
            *velocity = 0;
    } else if (*velocity < -threshold) {
        *velocity += fast_step;
        if (*velocity > 0.0)
            *velocity = 0;
    } else if (previous < 0.0) {
        *velocity += step;
        if (*velocity > 0.0)
            *velocity = 0;
    }
}

void DAMP_AddToInertia(float *velocity, float acceleration, float limit)
{
    float step = acceleration * g_timing.dt_ticks;

    if (acceleration < 0.0) {
        if (*velocity > 0.0)
            *velocity = step;
        else
            *velocity += step;
        if (*velocity < limit)
            *velocity = limit;
    } else {
        if (*velocity < 0.0)
            *velocity = step;
        else
            *velocity += step;
        if (*velocity > limit)
            *velocity = limit;
    }
}

/* Mac and PS1 name this DAMP_AddToInertiaFD. */
void DAMP_AddToInertiaFD(float *velocity, float step, float limit)
{
    if (step < 0.0) {
        if (*velocity > 0.0)
            *velocity = step;
        else
            *velocity += step;
        if (*velocity < limit)
            *velocity = limit;
    } else {
        if (*velocity < 0.0)
            *velocity = step;
        else
            *velocity += step;
        if (*velocity > limit)
            *velocity = limit;
    }
}

void DAMP_HandleLooking(void)
{
    int lookok;
    float up, step, down;

    lookok = (damp_loc.animpri < 8 || damp_loc.anim == 804) &&
        damp_loc.zvel == 0 && (damp_loc.collis.flags & 1);

    if (lookok && control.lookup) {
        damp_loc.lookud -= g_timing.g_frame_dt * 90.0f;
        up = -60.0f - damp_loc.arena->normalzang;
        if (damp_loc.lookud < up)
            damp_loc.lookud = up;
        next_damp_anim = 804;
        next_damp_animpri = 8;
    } else if (lookok && control.lookdown) {
        damp_loc.lookud += g_timing.g_frame_dt * 90.0f;
        down = 90.0f - damp_loc.arena->normalzang;
        if (damp_loc.lookud > down)
            damp_loc.lookud = down;
        next_damp_anim = 804;
        next_damp_animpri = 8;
    } else {
        step = g_timing.g_frame_dt * 200.0f;
        if (damp_loc.lookud < 0) {
            damp_loc.lookud += step;
            if (damp_loc.lookud > 0)
                damp_loc.lookud = 0;
            next_damp_anim = 804;
            next_damp_animpri = 8;
        } else if (damp_loc.lookud > 0) {
            damp_loc.lookud -= step;
            if (damp_loc.lookud < 0)
                damp_loc.lookud = 0;
            next_damp_anim = 804;
            next_damp_animpri = 8;
        }
    }
}

void sliding_init(void)
{
    if (damp_loc.sliding)
        return;
    if (damp_loc.firing) {
        damp_loc.firing = 0;
        damp_chaingunsound(0);
    }
    damp_loc.sliding = 1;
    damp_loc.slide_limit = 50;
    damp_loc.slide_normal.y = 0;
    damp_loc.slide_normal.x = 0;
    damp_loc.slide_normal.z = 1.0f;
    damp_loc.slide_velocity[1] = 0;
    damp_loc.slide_velocity[0] = 0;
    damp_loc.anim = 807;
    damp_loc.animframe = 0;
}

void update_slide_speed(float slope, float side_slope)
{
    float friction_x, step_y, step_x, friction_y;
    double x = slope, y;

    step_x = slope * slope * SECONDS;

    /* The original x dead zone is 0.1 and the y dead zone is 0.01. */
    if (x > 0.1) {
        damp_loc.slide_velocity[0] += step_x;
    } else if (x < -0.1) {
        damp_loc.slide_velocity[0] -= step_x;
    } else {
        friction_x = SECONDS * 2.0f;
        if (damp_loc.slide_velocity[0] > 0) {
            damp_loc.slide_velocity[0] -= friction_x;
            if (damp_loc.slide_velocity[0] < 0)
                damp_loc.slide_velocity[0] = 0;
        } else if (damp_loc.slide_velocity[0] < 0) {
            damp_loc.slide_velocity[0] += friction_x;
            if (damp_loc.slide_velocity[0] > 0)
                damp_loc.slide_velocity[0] = 0;
        }
    }

    y = side_slope;
    step_y = side_slope * side_slope * SECONDS;
    if (y > 0.01) {
        damp_loc.slide_velocity[1] += step_y;
    } else if (y < -0.01) {
        damp_loc.slide_velocity[1] -= step_y;
    } else {
        friction_y = SECONDS * 2.0f;
        if (damp_loc.slide_velocity[1] > 0) {
            damp_loc.slide_velocity[1] -= friction_y;
            if (damp_loc.slide_velocity[1] < 0)
                damp_loc.slide_velocity[1] = 0;
        } else if (damp_loc.slide_velocity[1] < 0) {
            damp_loc.slide_velocity[1] += friction_y;
            if (damp_loc.slide_velocity[1] > 0)
                damp_loc.slide_velocity[1] = 0;
        }
    }
}
void DAMP_HandleSliding(void)
{
    static float slide_slope_x, slide_slope_y, slide_heading;
    float angle, sinta, speed, costa;

    if (!damp_loc.sliding) {
        if (slide_sample) SOUND_StopOne(slide_sample);
        if (brake_sample) SOUND_StopOne(brake_sample);
        slide_sample = brake_sample = NULL;
        return;
    }

    if (!slide_sample) slide_sample = SOUND_Lookup("BUTSLIDE");
    if (!brake_sample) brake_sample = SOUND_Lookup("BUTBRAKE");
    if ((damp_loc.sliding < 0 && (damp_loc.sliding += TICKS) >= 0) ||
        damp_loc.falling > 20.f) {
        damp_loc.animpri = damp_loc.sliding = 0;
        damp_loc.slide_velocity[0] = damp_loc.slide_velocity[1] = 0;
        next_damp_anim = 700;
        next_damp_animpri = 7;
        return;
    }

    if (!STAND_PLANE)
        damp_loc.falling += TICKS;
    else {
        damp_loc.slide_normal.x = STAND_PLANE->A * .2 + damp_loc.slide_normal.x * .8;
        damp_loc.slide_normal.y = STAND_PLANE->B * .2 + damp_loc.slide_normal.y * .8;
        damp_loc.slide_normal.z = STAND_PLANE->C * .5 + damp_loc.slide_normal.z * .5;
        slide_slope_x = damp_loc.slide_normal.x * 10;
        slide_slope_y = damp_loc.slide_normal.y * 10;
        damp_loc.falling = 0;
        if (!slide_slope_x && !slide_slope_y && !damp_loc.slide_velocity[0] && !damp_loc.slide_velocity[1]) {
            damp_loc.animpri = damp_loc.sliding = 0;
            next_damp_anim = 901;
            next_damp_animpri = 9;
            damp_loc.animlast = 901;
            damp_loc.animframe = COUNT(bang);
            return;
        }
    }

    update_slide_speed(slide_slope_x, slide_slope_y);
    slide_heading = atand2pos(damp_loc.slide_velocity[1], damp_loc.slide_velocity[0]);
    if (fabs(damp_loc.slide_velocity[0]) + fabs(damp_loc.slide_velocity[1]) > .5)
        damp_loc.vpn = slide_heading;
    if (control.slide_rot_speed) {
        angle = control.slide_rot_speed * SECONDS;
        slide_heading += angle;
        damp_loc.vpn += angle;
    }
    sincosd(slide_heading, &sinta, &costa);
    speed = SLIDE_SPEED();
    if (speed > damp_loc.slide_limit) speed = damp_loc.slide_limit;

    {
        float step = control.slide_go_speed * SECONDS;
        next_damp_anim = 808;
        if (control.slide_go_speed > 0) {
            if (speed >= 15) {
                speed += step;
            }
            damp_loc.slide_limit += SECONDS * 10;
            if (damp_loc.slide_limit > 80.f) damp_loc.slide_limit = 80;
            next_damp_anim = 809;
        } else if (control.slide_go_speed < 0) {
            if (speed > 15) {
                speed += step;
                if (speed < 15.f) speed = 15;
            }
            damp_loc.slide_limit -= SECONDS * 25;
            if (damp_loc.slide_limit < 15.f) damp_loc.slide_limit = 15;
            next_damp_anim = 810;
        } else {
            if (damp_loc.slide_limit > 50.f) {
                damp_loc.slide_limit -= SECONDS * 20;
                if (damp_loc.slide_limit < 50.f) damp_loc.slide_limit = 50;
            } else if (damp_loc.slide_limit < 50.f) {
                damp_loc.slide_limit += SECONDS * 20;
                if (damp_loc.slide_limit > 50.f) damp_loc.slide_limit = 50;
            }
        }
    }

    if (damp_loc.anim == 807) next_damp_anim = 807;
    next_damp_animpri = next_damp_anim / 100;
    damp_loc.animpri = 0;
    if (next_damp_anim == 809) {
        SOUND_StopOne(brake_sample);
        SOUND_SpotEffectOneFreq(slide_sample, 0, 15000);
    } else if (next_damp_anim == 810) {
        SOUND_StopOne(slide_sample);
        SOUND_SpotEffectOne(brake_sample, 0);
    } else {
        SOUND_StopOne(brake_sample);
        SOUND_SpotEffectOneFreq(slide_sample, 0, 11025);
    }
    if (speed > damp_loc.slide_limit) speed = damp_loc.slide_limit;
    damp_loc.slide_velocity[0] = costa * speed;
    damp_loc.slide_velocity[1] = sinta * speed;

    {
        float ypush, xpush, newspeed;
        xpush = damp_loc.slide_velocity[0] * SECONDS;
        ypush = damp_loc.slide_velocity[1] * SECONDS;
        {
            float movedx = damp_loc.pos.x;
            float movedy = damp_loc.pos.y;
            push_damp(xpush, ypush, 0, .75f, NULL, NULL);
            movedx = damp_loc.pos.x - movedx;
            movedy = damp_loc.pos.y - movedy;
            damp_loc.zvel -= SECONDS * 128.0;
            if ((xpush > .5 && movedx < xpush * .5f) ||
                (xpush < -.5 && movedx > xpush * .5f) ||
                (ypush > .5 && movedy < ypush * .5f) ||
                (ypush < -.5 && movedy > ypush * .5f)) {
                float pushspeed, pushvpn;
                pushvpn = atand2pos(movedy, movedx);
                pushspeed = sqrt(movedx * movedx + movedy * movedy) / SECONDS;
                angle = slide_heading * .5 + pushvpn * .5;
                newspeed = speed * .5 + pushspeed * .5;
                sincosd(angle, &sinta, &costa);
                damp_loc.slide_velocity[0] = costa * newspeed;
                damp_loc.slide_velocity[1] = sinta * newspeed;
            }
        }
    }

    {
        float cross, movex, facex, movey, facey, tilt, len;
        movex = movey = 0;
        len = SLIDE_SPEED();
        if (len > .01) {
            movex = damp_loc.slide_velocity[0] * (1.f / len);
            movey = damp_loc.slide_velocity[1] * (1.f / len);
        }
        facex = damp_loc.slide_normal.x;
        facey = damp_loc.slide_normal.y;
        cross = facex * movey - facey * movex;
        tilt = 90 - atand2pos(damp_loc.slide_normal.z, cross);
        VIEW.vup_ang = VIEW.vup_ang * .9 + tilt * .1;
        roll_set = 1;
    }
}

void DAMP_HandleJumping(Point3D *delta)
{
    Plane3D plane;
    float slope;
    if (damp_loc.sliding) {
        DAMP_ApplyGravity();
        return;
    }
    if (damp_loc.jumping && damp_loc.anim != 702 && damp_loc.anim != 703)
        damp_loc.jumping = 0;
    if (damp_loc.falling) {
        if ((damp_loc.anim != 701 && damp_loc.zvel > 0) || (!damp_loc.zvel && (damp_loc.collis.flags & 1)))
            damp_loc.falling = 0;
        else
            damp_loc.falling += DT;
    } else if (damp_loc.zvel < -16.0)
        damp_loc.falling++;
    if (damp_loc.jumping) {
        if (control.jump) {
            if (damp_loc.hold > 0) {
                damp_loc.hold -= TICKS;
                if (damp_loc.hold < 0) damp_loc.hold = 0;
            }
        } else {
            if (damp_loc.hold > 0) {
                damp_loc.zvel -= damp_loc.hold * 20.0 * 0.16666666666666666;
                damp_loc.hold = 0;
            }
            damp_loc.jump_lock = 0;
        }
    } else if (damp_loc.animpri < 7 && next_damp_animpri < 7 && !damp_loc.zvel && (damp_loc.collis.flags & 1)) {
        if (damp_loc.landing) {
            if (!control.jump) damp_loc.landing = 0;
        } else if (control.jump) {
            if (damp_loc.fwdbck) next_damp_anim = 703;
            else next_damp_anim = 702;
            next_damp_animpri = 7;
            damp_loc.jumping = 1;
            damp_loc.hold = 6;
            damp_loc.zvel = 40;
            damp_loc.landing = damp_loc.jump_lock = 1;
        }
    }
    damp_loc.chuting = 0;
    if (damp_loc.falling && !damp_loc.sliding) {
        if (control.jump && !damp_loc.wind_zone) {
            if (damp_loc.animpri == 7) damp_loc.animpri = 0;
            next_damp_anim = 701;
            next_damp_animpri = 7;
            damp_loc.chuting = 1;
        } else {
            next_damp_anim = 700;
            next_damp_animpri = 7;
            if (!control.jump) {
                damp_loc.jump_lock = 0;
                damp_loc.landing = 1;
            }
        }
    }
    if (damp_loc.standface && !damp_loc.sliding && !damp_loc.jumping && delta && !damp_loc.falling) {
        plane = *STAND_PLANE;
        if (plane.C < 0) {
            plane.A = -plane.A;
            plane.B = -plane.B;
            plane.C = -plane.C;
            plane.D = -plane.D;
        }
        if (plane.C > .25) {
            slope = delta->y * plane.B + delta->x * plane.A;
            if (slope > 0) {
                slope /= -SECONDS;
                if (damp_loc.zvel > slope)
                    damp_loc.zvel = slope;
            }
        }
    }
    DAMP_ApplyGravity();
    DAMP_CheckHang();
    damp_loc.wind_zone = 0;
}

void DAMP_CheckHang(void)
{
    Point3D high;
    Triangle *tri;
    Point3D offset, to;
    float yaw, turn;
    float best, fraction;
    int i, count;
    float u2, t2;
    float u3, t3;
    BspNode *node;
    float u1, t1;
    float s, c;
    arena_struct *arena = NULL;
    Point3D hit, from;
    Point3D *first, *second;

    if (control.move_accel <= 0 || damp_loc.zvel > -.25 || damp_loc.hang ||
        damp_loc.anim == 800 || damp_loc.animpri > 8)
        return;
    sincosd(damp_loc.vpn, &s, &c);
    offset.z = 4.6041665f;
    from.z = damp_loc.lastloc.z + offset.z;
    to.z = damp_loc.pos.z + offset.z;
    for (i = 1; i < 4; i++) {
        offset.x = i * c;
        offset.y = i * s;
        from.x = damp_loc.lastloc.x + offset.x;
        from.y = damp_loc.lastloc.y + offset.y;
        to.x = damp_loc.pos.x + offset.x;
        to.y = damp_loc.pos.y + offset.y;
        node = intersect_floor_bsp(&from, &to, BSP_DATA(damp_loc.arena), &hit);
        if (node) {
            arena = damp_loc.arena;
            break;
        }
        if (damp_loc.arenashow && !damp_loc.mat_loading) {
            node = intersect_floor_bsp(&from, &to, BSP_DATA(damp_loc.arenashow), &hit);
            if (node) {
                arena = damp_loc.arenashow;
                break;
            }
        }
    }
    if (!arena) return;
    to.x = hit.x - offset.x;
    to.y = hit.y - offset.y;
    to.z = hit.z;
    if (fabs(node->pln.C) < .85)
        return;
    if (node->pln.C > 0.0) {
        tri = arena->tris + node->sameidx;
        count = node->samecnt;
    } else {
        tri = arena->tris + node->oppidx;
        count = node->oppcnt;
    }
    best = -1;
    while (count--) {
        Point3D *b, *a;

        b = arena->verts;
        i = tri->t1;
        a = &b[i];
        i = tri->t2;
        b += i;
        t1 = line_intersect(&hit, &to, a, b);
        if (t1 > best) {
            u1 = line_intersect(a, b, &hit, &to);
            if (u1 >= 0.0 && u1 <= 1.0) {
                first = a;
                best = t1;
                second = b;
                fraction = u1;
            }
        }
        a = arena->verts;
        i = tri->t3;
        a += i;
        t2 = line_intersect(&hit, &to, a, b);
        if (t2 > best) {
            u2 = line_intersect(b, a, &hit, &to);
            if (u2 >= 0.0 && u2 <= 1.0) {
                first = b;
                best = t2;
                second = a;
                fraction = u2;
            }
        }
        b = arena->verts;
        i = tri->t1;
        b += i;
        t3 = line_intersect(&hit, &to, a, b);
        if (t3 > best) {
            u3 = line_intersect(a, b, &hit, &to);
            if (u3 >= 0.0 && u3 <= 1.0) {
                first = a;
                best = t3;
                second = b;
                fraction = u3;
            }
        }
        tri++;
    }
    if (best < 0.0) return;
    to.x = first->x + (second->x - first->x) * fraction;
    to.y = first->y + (second->y - first->y) * fraction;
    to.z = first->z + (second->z - first->z) * fraction;
    yaw = atand2pos(second->y - first->y, second->x - first->x) - 90.0;
    turn = yaw - damp_loc.vpn;
    while (turn < 0) turn += 360;
    while (turn >= 360.f) turn -= 360;
    if (turn > 180) turn = 360 - turn;
    if (turn > 30) return;

    {
        Point3D low;
        Point3D radius = {.5f, .5f, 2};

        low.x = to.x - (double)c;
        low.y = to.y - (double)s;
        low.z = to.z + 2.5;
        high.x = to.x + c * .5;
        high.y = to.y + s * .5;
        high.z = low.z;
        if (cyl_bsp_coll(&low, &high, &radius, &hit, 0, BSP_DATA(damp_loc.arena), 0, NULL, NULL))
            return;
    }
    damp_loc.hang = 2;
    damp_loc.vpn = yaw;
    damp_loc.pos.x = to.x - (double)c;
    damp_loc.pos.y = to.y - (double)s;
    damp_loc.pos.z = to.z - (double)offset.z;
    next_damp_anim = 800;
    next_damp_animpri = 8;
    damp_loc.animpri = 0;
    damp_loc.zvel = damp_loc.falling = 0;
}

float line_intersect(Point3D *a, Point3D *b, Point3D *c, Point3D *d)
{
    Point3D ab, cd;
    float t;

    ab.x = b->x - a->x;
    ab.y = b->y - a->y;
    cd.x = d->x - c->x;
    cd.y = d->y - c->y;
    t = cd.x * ab.y - cd.y * ab.x;
    if (t == 0.0)
        return -1;
    t = ((a->x - c->x) * cd.y - (a->y - c->y) * cd.x) / t;
    if (t < 0.0 || t > 1.0)
        return -1;
    return t;
}

void DAMP_ApplyGravity(void)
{
    Point3D before;
    float dz;
    float old_z;
    int landed;
    Point3D air;
    int i;

    if (!damp_loc.gravity || damp_loc.hang)
        return;
    landed = 0;
    if (damp_loc.zvel > 0.0 && !damp_loc.sliding) {
        dz = 0;
        for (i = 0; i < TICKS; i++) {
            if (damp_loc.chuting) {
                damp_loc.zvel -= 64.0 / 3 / 30;
                if (damp_loc.zvel < -8.0) {
                    damp_loc.zvel += 256.0 / 30;
                    if (damp_loc.zvel > -8.0) damp_loc.zvel = -8;
                }
                dz += damp_loc.zvel * (1.f/30);
            } else {
                damp_loc.zvel -= 64.0 / 30;
                if (damp_loc.zvel < -250.0) damp_loc.zvel = -250;
                dz += damp_loc.zvel * (1.f/30);
            }
        }
    } else {
        if (damp_loc.chuting) {
            damp_loc.zvel -= SECONDS * (64.0 / 3);
            if (damp_loc.zvel < -8.0) {
                damp_loc.zvel += SECONDS * 256.0;
                if (damp_loc.zvel > -8.0) damp_loc.zvel = -8;
            }
        } else {
            damp_loc.zvel -= SECONDS * 64.0;
            if (damp_loc.zvel < -250.0) damp_loc.zvel = -250;
        }
        dz = damp_loc.zvel * SECONDS;
    }
    air.y = air.x = 0;
    air.z = damp_loc.zvel;
    if (FAN_Check(damp_loc.arena, &damp_loc.pos, &air, 1) ||
        (damp_loc.arenashow && !damp_loc.mat_loading && FAN_Check(damp_loc.arenashow, &damp_loc.pos, &air, 1))) {
        damp_loc.zvel = air.z;
        if (damp_loc.animpri == 7) damp_loc.animpri = 0;
        next_damp_anim = 701;
        next_damp_animpri = 7;
        damp_loc.falling -= DT * 1.75;
        damp_loc.chuting = 1;
        if (damp_loc.falling < 1.f) damp_loc.falling = 1;
        dz = damp_loc.zvel * SECONDS;
        SOUND_SpotEffectOne(traverse_sounds.fan_sample, 0);
    } else {
        if (damp_loc.anim < 800 && !damp_loc.controlalien && damp_loc.zvel > 40.0) {
            damp_loc.zvel = 40;
            dz = 40 * SECONDS;
        }
        SOUND_StopOne(traverse_sounds.fan_sample);
    }
    before = damp_loc.pos;
    if (damp_loc.zvel <= 0.0 && (damp_loc.collis.flags & 2) && damp_loc.pos.z + dz <= damp_loc.collis.alplatheight) {
        dz = damp_loc.collis.alplatheight + .05 - damp_loc.pos.z;
        landed = 1;
    }
    old_z = damp_loc.pos.z;
    damp_loc.collis.flags &= ~1;
    damp_loc.standface = push_damp(0, 0, dz, .5f, NULL, &STAND_PLANE);
    if (damp_loc.standface || landed) {
        if (!damp_loc.standface) {
            damp_loc.alienplat = damp_loc.collis.alplat;
            damp_loc.platform_mask = damp_loc.collis.alplatobj;
            if (damp_loc.alienplat->flags & PLATFORM_LOCK)
                damp_loc.platlocked = 1;
            else if (damp_loc.platlocked) {
                sniper_forceout();
                damp_loc.platlocked = 0;
            }
        }
        if (damp_loc.sliding)
            damp_loc.zvel = (damp_loc.pos.z - old_z) / SECONDS;
        else if (damp_loc.zvel <= 0.0) {
            if (damp_loc.zvel < -100.0 && !damp_loc.wind_zone) {
                if (!damp_loc.controlalien || !(damp_loc.draw_flags & CONTROL_BOARD)) {
                    next_damp_anim = 806;
                    next_damp_animpri = 8;
                    damp_loc.animpri = 0;
                    hurt_damp2(10, NULL);
                    damp_loc.hurtmeter = 0;
                }
                damp_loc.zvel = damp_loc.falling = 0;
            } else {
                Point3D diff;
                float tolerance;
                tolerance = SECONDS * .35;
                diff.x = before.x - damp_loc.pos.x;
                diff.y = before.y - damp_loc.pos.y;
                diff.z = before.z - damp_loc.pos.z;
                if (diff.y*diff.y + diff.x*diff.x + diff.z*diff.z < tolerance*tolerance)
                    damp_loc.pos = before;
                damp_loc.zvel = 0;
            }
            damp_loc.collis.flags |= 1;
            if (!damp_loc.standface) damp_loc.pos.z = damp_loc.collis.alplatheight;
        } else {
            damp_loc.zvel = 0;
            damp_loc.standface = NULL;
            damp_loc.collis.flags &= ~1;
        }
    } else if (damp_loc.pos.z < before.z)
        damp_loc.zvel = (damp_loc.pos.z - before.z) / SECONDS;
    if (damp_loc.arena->bounds[0].z - 50 >= damp_loc.pos.z) {
        player.health = 0;
        damp_loc.zvel = 0;
        damp_loc.collis.flags |= 1;
    }
}

void hurt_damp(int damage, Point3D *hit)
/* The original has separate direct and impact damage entries, with the same scaling and player gates. */
{
    if (!player.health && !GAME_STATE.no_die)
        return;
    if (damp_loc.indestructible > 0 || damp_loc.anim == 806 || damp_loc.anim == 901 ||
        damp_loc.anim == 1002 || damp_loc.death_timer == 1) {
        damp_loc.hurtmeter = 0;
        return;
    }
    if (!config.skill) {
        damage = damage * 2 / 3;
        /* Easy difficulty truncates the scaled damage, then raises any result below one to one. */
        if (damage < 1)
            damage = 1;
    } else if (config.skill == 2) {
        damage *= 2;
    }
    if (damage > 0) {
        damp_loc.hurtlut += damage * 25;
        if (damp_loc.hurtlut > 180)
            damp_loc.hurtlut = 180;
        else if (damp_loc.hurtlut < 75)
            damp_loc.hurtlut = 75;
    }
    if (damp_loc.controlalien && (damp_loc.draw_flags & 1)) {
        if (damp_loc.controlalien->hitpts < INDESTRUCTIBLE_HP)
            damp_loc.controlalien->hitpts -= damage;
        if (damp_loc.controlalien->hitpts <= 0)
            destroy_alien1(damp_loc.controlalien);
    } else {
        player.health -= damage;
        if (player.health < 0)
            player.health = 0;
        damp_loc.hurtmeter += damage;
    }
}

void hurt_kurt(int damage, float impact)
{
    if (!player.health && !GAME_STATE.no_die)
        return;
    if (damp_loc.indestructible > 0 || damp_loc.anim == 806 || damp_loc.anim == 901 ||
        damp_loc.anim == 1002 || damp_loc.death_timer == 1) {
        damp_loc.hurtmeter = 0;
        return;
    }
    if (!config.skill) {
        damage = damage * 2 / 3;
        if (damage < 1)
            damage = 1;
    } else if (config.skill == 2) {
        damage *= 2;
    }
    if (damage > 0) {
        damp_loc.hurtlut += damage * 25;
        if (damp_loc.hurtlut > 180)
            damp_loc.hurtlut = 180;
        else if (damp_loc.hurtlut < 75)
            damp_loc.hurtlut = 75;
    }
    if (damp_loc.controlalien && (damp_loc.draw_flags & 1)) {
        if (damp_loc.controlalien->hitpts < INDESTRUCTIBLE_HP)
            damp_loc.controlalien->hitpts -= damage;
        if (damp_loc.controlalien->hitpts <= 0)
            destroy_alien1(damp_loc.controlalien);
    } else {
        player.health -= damage;
        if (player.health < 0)
            player.health = 0;
        damp_loc.hurtmeter += damage;
    }
}

void hurt_damp2(int damage, Point3D *hit)
{
    if (!player.health && !GAME_STATE.no_die)
        return;
    if (!config.skill) {
        damage = damage * 2 / 3;
        if (damage < 1)
            damage = 1;
    } else if (config.skill == 2) {
        damage *= 2;
    }
    if (damage > 0) {
        damp_loc.hurtlut += damage * 25;
        if (damp_loc.hurtlut > 180)
            damp_loc.hurtlut = 180;
        else if (damp_loc.hurtlut < 75)
            damp_loc.hurtlut = 75;
    }
    player.health -= damage;
    if (player.health < 0)
        player.health = 0;
    damp_loc.hurtmeter += damage;
}

void DAMP_ControlAlertDroid(void)
{
    float c, s, drag, accel;
    Point3D delta;
    int axes = 0;

    if (damp_loc.standface) {
        if (damp_loc.standface->extra.flags & 4) {
            accel = .5f;
            drag = .1f;
        } else
            accel = drag = 1;
    } else
        drag = accel = .75f;
    sincosd(damp_loc.targetvpn, &s, &c);
    if (control.droid_turn_accel && !damp_loc.newturnhyst) {
        DAMP_AddToInertia(&damp_loc.turn, control.droid_turn_accel, control.droid_turn_max);
        axes |= 8;
    }
    if (damp_loc.newturnhyst > 2)
        damp_loc.newturnhyst = 0;
    else if (damp_loc.newturnhyst == 1 && control.droid_turn_accel >= 0)
        damp_loc.newturnhyst = 0;
    else if (damp_loc.newturnhyst == 2 && control.droid_turn_accel <= 0)
        damp_loc.newturnhyst = 0;
    if (control.droid_move_accel) {
        damp_loc.fwdbck = 1;
        DAMP_AddToInertia(&damp_loc.forward, control.droid_move_accel * accel, control.droid_move_max);
        axes |= 1;
    }
    if (axes & 9) {
        if (!SOUND_GetPlay(traverse_sounds.droid_sound))
            SOUND_SetVolume(SOUND_SpotEffectOne(traverse_sounds.droid_sound, 0), 8192);
    } else
        SOUND_StopOne(traverse_sounds.droid_sound);
    if (!(axes & 1))
        DAMP_LoseInertia2(&damp_loc.forward, drag * SLOW_DRAG * .75, drag * FAST_DRAG, 2.f/3);
    if (!(axes & 8))
        DAMP_LoseInertia2(&damp_loc.turn, .4125f, 1.6f, 4);
    if (damp_loc.forward != 0.0 || damp_loc.turn != 0.0)
        TRANSFORM(damp_loc.controlalien).framespd = 30;
    else
        TRANSFORM(damp_loc.controlalien).framespd = 0;

    delta.x = delta.y = delta.z = 0;
    if (damp_loc.standface)
        FAN_CheckConveyors(damp_loc.arena, &damp_loc.pos, &delta, damp_loc.standface);
    if (damp_loc.forward != 0.0) {
        delta.x += damp_loc.forward * DT * c;
        delta.y += damp_loc.forward * DT * s;
    }
    if (damp_loc.turn != 0.0) {
        damp_loc.targetvpn -= damp_loc.turn * DT;
        if (damp_loc.targetvpn >= 360.f) damp_loc.targetvpn -= 360;
        if (damp_loc.targetvpn < 0) damp_loc.targetvpn += 360;
    }
    push_damp(delta.x, delta.y, delta.z, .75f, NULL, NULL);
    if (damp_loc.falling) {
        if (damp_loc.zvel > 0 || (!damp_loc.zvel && (damp_loc.collis.flags & 1)))
            damp_loc.falling = 0;
        else
            damp_loc.falling += DT;
    } else if (damp_loc.zvel < -16.0)
        damp_loc.falling++;
    DAMP_ApplyGravity();
    DAMP_HandleLooking();
    if (control.fire) {
        damp_loc.controlalien->flags |= 1;
        SOUND_SpotEffectOne(traverse_sounds.alarm_sample, 0);
        damp_loc.alerting = 10;
    } else {
        damp_loc.alerting = 0;
        damp_loc.controlalien->flags &= ~1;
    }
    MOTION(damp_loc.controlalien).vpn = damp_loc.targetvpn;
    MOTION(damp_loc.controlalien).pos = damp_loc.pos;
    next_damp_animpri = next_damp_anim = 0;
    damp_loc.vpn = TurnToAngle(damp_loc.targetvpn, damp_loc.vpn, SECONDS * 360.0);
}
/* Follow the board path and bank the view with the board. */
void DAMP_ControlSnowBoard(void)
{
    float costa, sinta, oldx, oldy, target_vup = 0, tvpnz;
    int movedflags = 0;
    float newvpn, speed;
    int onfloor = 0, ucontrol = 1;
    ssam *sfx, *sfx2, *sfx3;
    int hitflags = 0;

    if (!player.health && !GAME_STATE.no_die)
        damp_loc.controlalien->flags &= ~CONTROLLED;
    sfx = SOUND_Lookup("SKI");
    sfx2 = SOUND_Lookup("SKILAND");
    sfx3 = SOUND_Lookup("SKITURN");
    next_damp_anim = 201;
    next_damp_animpri = 2;
    damp_loc.controlalien->vpnz -= fabs(damp_loc.controlalien->pathangle) * .25;
    if (damp_loc.controlalien->flags & 0x4000000)
        ucontrol = 0;
    if (damp_loc.draw_flags & BOARD_GROUND)
        onfloor = 1;
    sincosd(damp_loc.targetvpn, &sinta, &costa);
    if (ucontrol && control.snow_turn_speed > 0) {
        damp_loc.newturnhyst += TICKS;
        if (damp_loc.controlalien->pathangle > 0)
            damp_loc.controlalien->pathangle = 0;
        else {
            if (onfloor && damp_loc.newturnhyst < 15)
                speed = control.snow_turn_speed * damp_loc.newturnhyst * 2.0 / 30.0;
            else
                speed = control.snow_turn_speed;
            damp_loc.controlalien->pathangle -= speed * DT;
            if (damp_loc.controlalien->pathangle < -30.0) damp_loc.controlalien->pathangle = -30;
        }
    } else if (ucontrol && control.snow_turn_speed < 0) {
        damp_loc.newturnhyst += TICKS;
        if (damp_loc.controlalien->pathangle < 0)
            damp_loc.controlalien->pathangle = 0;
        else {
            if (onfloor && damp_loc.newturnhyst < 15)
                speed = control.snow_turn_speed * damp_loc.newturnhyst * 2.0 / 30.0;
            else
                speed = control.snow_turn_speed;
            damp_loc.controlalien->pathangle -= speed * DT;
            if (damp_loc.controlalien->pathangle > 30.0) damp_loc.controlalien->pathangle = 30;
        }
    } else {
        damp_loc.newturnhyst = 0;
        if (damp_loc.controlalien->pathangle < 0.0) {
            damp_loc.controlalien->pathangle += DT * 3.0;
            if (damp_loc.controlalien->pathangle > 0.0) damp_loc.controlalien->pathangle = 0;
        } else if (damp_loc.controlalien->pathangle > 0.0) {
            damp_loc.controlalien->pathangle -= DT * 3.0;
            if (damp_loc.controlalien->pathangle < 0.0) damp_loc.controlalien->pathangle = 0;
        }
    }

    if (onfloor) {
        if (damp_loc.controlalien->pathangle != 0.0) {
            damp_loc.side = damp_loc.controlalien->pathangle * (-25.0 / 30) * damp_loc.forward * (1.0 / 80);
            movedflags |= 2;
        }
        if (!ucontrol) {
            if (damp_loc.forward < 2.5) {
                damp_loc.forward += DT * .05;
                if (damp_loc.forward > 2.5) damp_loc.forward = 2.5;
            }
            movedflags |= 1;
        } else if (ucontrol && control.snow_move_speed > 0) {
            if (damp_loc.forward < 2.5) {
                damp_loc.forward += control.snow_move_speed * DT;
                if (damp_loc.forward > 2.5) damp_loc.forward = 2.5;
            }
            movedflags |= 1;
        } else if (ucontrol && control.snow_move_speed < 0) {
            if (damp_loc.forward > BOARD_MIN) {
                damp_loc.forward += control.snow_move_speed * DT;
                if (damp_loc.forward < BOARD_MIN) damp_loc.forward = BOARD_MIN;
            }
            movedflags |= 1;
        } else if (damp_loc.forward < 1.5) {
            damp_loc.forward += DT * .05;
            if (damp_loc.forward > 1.5) damp_loc.forward = 1.5;
        } else if (damp_loc.forward > 1.5) {
            damp_loc.forward -= DT * (1.0 / 360);
            if (damp_loc.forward < 1.5) damp_loc.forward = 1.5;
        }
    }
    if (!(movedflags & 2) && !onfloor)
        DAMP_LoseInertia(&damp_loc.side, 1.f / 180);

    {
        Point3D dvel;
        Plane3D *wall;

        dvel.x = dvel.y = dvel.z = 0;
        oldx = damp_loc.pos.x;
        oldy = damp_loc.pos.y;
        if (damp_loc.forward != 0.0) {
            dvel.x += damp_loc.forward * DT * costa;
            dvel.y += damp_loc.forward * DT * sinta;
            push_damp(damp_loc.forward * DT * costa, damp_loc.forward * DT * sinta,
                      0, .75f, NULL, &wall);
        }
        if (damp_loc.side != 0.0) {
            push_damp(damp_loc.side * DT * sinta, -damp_loc.side * DT * costa,
                      0, .75f, NULL, &wall);
            dvel.x += damp_loc.side * DT * sinta;
            dvel.y -= damp_loc.side * DT * costa;
        }
        if (damp_loc.standface && !damp_loc.jumping) {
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
                dotty = dvel.x * pl.A + dvel.y * pl.B;
                if (dotty > 0) {
                    dotty /= -SECONDS;
                    if (damp_loc.zvel > dotty) damp_loc.zvel = dotty;
                }
            }
        }
    }
    DAMP_ApplyGravity();
    if (damp_loc.standface)
        damp_loc.draw_flags |= BOARD_GROUND;
    else
        damp_loc.draw_flags &= ~BOARD_GROUND;

    /* Sample the ground under both ends of the board. */
    {
        Point3D offs, frnt, rear, inter;

        frnt.x = damp_loc.controlalien->pos.x + damp_loc.controlalien->rmat[0] * 4.0;
        frnt.y = damp_loc.controlalien->pos.y + damp_loc.controlalien->rmat[4] * 4.0;
        frnt.z = damp_loc.controlalien->pos.z + damp_loc.controlalien->rmat[8] * 4.0 - .01;
        rear.x = -damp_loc.controlalien->rmat[0] * 4.0 + damp_loc.controlalien->pos.x;
        rear.y = -damp_loc.controlalien->rmat[4] * 4.0 + damp_loc.controlalien->pos.y;
        rear.z = -damp_loc.controlalien->rmat[8] * 4.0 + damp_loc.controlalien->pos.z - .01;
        offs = frnt;
        offs.z += 3.0;
        if (intersect_floor_bsp(&offs, &frnt, BSP_DATA(damp_loc.arena), &inter) ||
            (damp_loc.arenashow && !damp_loc.mat_loading &&
             intersect_bsp(&offs, &frnt, BSP_DATA(damp_loc.arenashow), &inter))) {
            hitflags |= 1;
            frnt = inter;
        }
        offs = rear;
        offs.z += 3.0;
        if (intersect_floor_bsp(&offs, &rear, BSP_DATA(damp_loc.arena), &inter) ||
            (damp_loc.arenashow && !damp_loc.mat_loading &&
             intersect_bsp(&offs, &rear, BSP_DATA(damp_loc.arenashow), &inter))) {
            hitflags |= 2;
            rear = inter;
        }
        if (hitflags == 3) {
            offs.x = frnt.x - rear.x;
            offs.y = frnt.y - rear.y;
            offs.z = frnt.z - rear.z;
        } else if (hitflags == 1) {
            offs.x = frnt.x - damp_loc.controlalien->pos.x;
            offs.y = frnt.y - damp_loc.controlalien->pos.y;
            offs.z = frnt.z - damp_loc.controlalien->pos.z;
        } else if (hitflags == 2) {
            offs.x = damp_loc.controlalien->pos.x - rear.x;
            offs.y = damp_loc.controlalien->pos.y - rear.y;
            offs.z = damp_loc.controlalien->pos.z - rear.z;
        }
        if (hitflags) {
            offs.x = sqrt(offs.y * offs.y + offs.x * offs.x);
            tvpnz = atand2pos(offs.z, offs.x);
            if (damp_loc.controlalien->vpnz > 45.0 && damp_loc.controlalien->vpnz < 180.0)
                tvpnz = 45;
            else if (damp_loc.controlalien->vpnz < 315.0 && damp_loc.controlalien->vpnz >= 180.0)
                tvpnz = 315;
            damp_loc.draw_flags |= BOARD_GROUND;
            if (tvpnz > 180.0) tvpnz -= 360.0;
            if (damp_loc.controlalien->vpnz > 180.0) damp_loc.controlalien->vpnz -= 360.0;

            if (damp_loc.controlalien->vpnz > tvpnz) {
                damp_loc.controlalien->vpnz -= SECONDS * 90.f;
                if (damp_loc.controlalien->vpnz < tvpnz) damp_loc.controlalien->vpnz = tvpnz;
            } else {
                damp_loc.controlalien->vpnz += SECONDS * 90.f;
                if (damp_loc.controlalien->vpnz > tvpnz) damp_loc.controlalien->vpnz = tvpnz;
            }
            if (damp_loc.controlalien->vpnz < 0.0) damp_loc.controlalien->vpnz += 360.0;
        }
    }
    if (damp_loc.draw_flags & BOARD_GROUND) {
        float sine;

        sine = sind(damp_loc.controlalien->vpnz);
        if (damp_loc.controlalien->vpnz < 0.0 || damp_loc.controlalien->vpnz > 180.0) {
            if (damp_loc.forward < BOARD_MAX) {
                damp_loc.forward -= sine * (2.0 / 30) * DT;
                if (damp_loc.forward > BOARD_MAX) damp_loc.forward = BOARD_MAX;
            }
        } else if (damp_loc.controlalien->vpnz > 0.0 && damp_loc.forward > BOARD_MIN) {
            damp_loc.forward -= sine * (2.0 / 30) * DT;
            if (damp_loc.forward < BOARD_MIN) damp_loc.forward = BOARD_MIN;
        }
    }
    if (ucontrol && control.jump &&
        (!strmatch(damp_loc.arena->name, "CMEAT_1") || damp_loc.pos.y < 2131.f)) {
        if (onfloor && damp_loc.landing <= 12) {
            damp_loc.zvel = 28.5f;
            damp_loc.standface = NULL;
            damp_loc.landing = 50;
            damp_loc.animpri = damp_loc.animframe = 0;
            next_damp_anim = 801;
            next_damp_animpri = 8;
            damp_loc.pos.z += 1.0;
        }
        damp_loc.landing += TICKS;
    } else
        damp_loc.landing = 0;

    if (onfloor) {
        if (board_airtime >= 15) SOUND_SpotEffectOne(sfx2, 1);
        board_airtime = 0;
        SOUND_SpotEffectOne(sfx, 0);
        if (fabs(damp_loc.controlalien->pathangle) > 22.5)
            SOUND_SpotEffectOne(sfx3, 0);
        else
            SOUND_StopOne(sfx3);
    } else {
        board_airtime += DT;
        if (board_airtime >= 7 && SOUND_IsPlayingOne(sfx)) {
            SOUND_StopOne(sfx);
            SOUND_StopOne(sfx3);
        }
    }

    if (control.fire && damp_loc.animpri <= 7 && next_damp_animpri <= 7) {
        if (!damp_loc.firing) {
            damp_loc.firing = 1;
            damp_chaingunsound(1);
        }
    } else if (damp_loc.firing) {
        damp_loc.firing = 0;
        damp_chaingunsound(0);
    }

    /* Both PC and Mac leave newvpn unset at the end of the path or when
     * the nearest point has the same index. The turn below still uses it. */
    {
        PathData *path = damp_loc.controlalien->path;
        float t = damp_loc.controlalien->pathidx;

        if (path->keys[path->nkeys - 1].time > t) {
            Point3D pos;
            float lastd, d, dx, dy;

            /* Find the nearest path time in whole steps, then refine it in fifths. */
            tpath_get_point(path, t, &pos);
            dx = pos.x - damp_loc.pos.x;
            dy = pos.y - damp_loc.pos.y;
            d = dx * dx + dy * dy;
            do {
                lastd = d;
                t += 1.0;
                tpath_get_point(path, t, &pos);
                dx = pos.x - damp_loc.pos.x;
                dy = pos.y - damp_loc.pos.y;
                d = dx * dx + dy * dy;
            } while (d < lastd);
            t -= 1.0;

            d = lastd;
            do {
                lastd = d;
                t += .2;
                tpath_get_point(path, t, &pos);
                dx = pos.x - damp_loc.pos.x;
                dy = pos.y - damp_loc.pos.y;
                d = dx * dx + dy * dy;
            } while (d < lastd);
            t -= .2;

            /* pos still contains the sample just beyond the minimum. */
            if (t != damp_loc.controlalien->pathidx) {
                Point3D pos2;

                tpath_get_point(path, damp_loc.controlalien->pathidx, &pos2);
                damp_loc.controlalien->pathidx = t;
                damp_loc.controlalien->pathpause = (int)t;
                pos.x -= pos2.x;
                pos.y -= pos2.y;
                newvpn = atand2pos(pos.y, pos.x);
                if (damp_loc.forward >= BOARD_MIN) {
                    oldx -= damp_loc.pos.x;
                    oldy -= damp_loc.pos.y;
                    oldx /= DT;
                    oldy /= DT;
                    /* Only x and y matter here. Use z for the planar length calculation. */
                    pos2.z = oldx * oldx + oldy * oldy;
                    if (pos2.z < .25) {
                        /* Push back towards the old path point if the board barely moved. */
                        oldx = pos2.x - damp_loc.pos.x;
                        oldy = pos2.y - damp_loc.pos.y;
                        pos2.z = 2.0 / sqrt(oldx * oldx + oldy * oldy);
                        oldx *= pos2.z;
                        oldy *= pos2.z;
                        push_damp(oldx, oldy, 0, .75f, NULL, NULL);
                    }
                }
            }
        }
    }

    /* Reuse speed for the heading error, then the turn rate. */
    if (onfloor) {
        speed = newvpn - damp_loc.targetvpn;
        if (speed < -180)
            speed = BOARD_TURN + damp_loc.controlalien->pathangle * BOARD_TURN / 30.0 * .75;
        else if (speed < 0)
            speed = BOARD_TURN - damp_loc.controlalien->pathangle * BOARD_TURN / 30.0 * .75;
        else if (speed < 180)
            speed = BOARD_TURN + damp_loc.controlalien->pathangle * BOARD_TURN / 30.0 * .75;
        else
            speed = BOARD_TURN - damp_loc.controlalien->pathangle * BOARD_TURN / 30.0 * .75;
    } else
        speed = .4f;
    damp_loc.targetvpn = TurnToAngle(newvpn, damp_loc.targetvpn, speed * DT);
    damp_loc.vpn = TurnToAngle(damp_loc.targetvpn, damp_loc.vpn, SECONDS * 360.0);
    damp_loc.controlalien->pos.x = damp_loc.pos.x;
    damp_loc.controlalien->pos.y = damp_loc.pos.y;
    damp_loc.controlalien->pos.z = damp_loc.pos.z - .25;
    damp_loc.controlalien->vpn = damp_loc.targetvpn + damp_loc.controlalien->pathangle;
    damp_loc.controlalien->vpnz += fabs(damp_loc.controlalien->pathangle) * .25;
    roll_set = 1;
    target_vup = damp_loc.controlalien->tilt;
    if (VIEW.vup_ang > target_vup) {
        VIEW.vup_ang -= SECONDS * 45.0;
        if (VIEW.vup_ang < target_vup) VIEW.vup_ang = target_vup;
    } else if (VIEW.vup_ang < target_vup) {
        VIEW.vup_ang += SECONDS * 45.0;
        if (VIEW.vup_ang > target_vup) VIEW.vup_ang = target_vup;
    }
    if (damp_loc.aliencoll && !(damp_loc.aliencoll->flags & 0x40304000) &&
        damp_loc.aliencoll->hitpts > 0 && damp_loc.aliencoll->hitpts < 65000) {
        destroy_alien1(damp_loc.aliencoll);
        hurt_damp(5, &damp_loc.aliencoll->pos);
    }
}

void DAMP_DrawBombTarget(void)
{
    char count[3];              /* Up to ten bombs and a terminator. */

    if (damp_loc.controlalien->flags & 0x04000000UL)
        return;
    draw_anim(300, 180, (char *)bomb_target + bomb_target->offset[0]);
    draw_anim((int)damp_loc.forward, (int)damp_loc.side,
                     (char *)scope_target_anim + scope_target_anim->offset[0]);
    sprintf(count, "%d", damp_loc.brun_bombs);
    gf_text_bigleft(0, 472 - gf_text_bigwidth(count), 56, count);
}
void DAMP_ControlBomber(void)
{
    int axes = 0;

    damp_loc.vpn = MOTION(damp_loc.controlalien).vpn;
    damp_loc.pos = MOTION(damp_loc.controlalien).pos;
    eventPosition.z -= SECONDS * 25.0;
    if (eventPosition.z < 0.0) {
        damp_loc.controlalien->flags |= 16;
        eventPosition.z = 0;
    }
    if (!(damp_loc.controlalien->flags & MOUNT_NO_STEERING)) {
        if (control.bomber_x_accel) {
            DAMP_AddToInertia(&damp_loc.turn, control.bomber_x_accel, control.bomber_x_max);
            axes |= 4;
        }
        if (control.bomber_y_accel) {
            DAMP_AddToInertia(&damp_loc.zoom_speed, control.bomber_y_accel, control.bomber_y_max);
            axes |= 8;
        }
        if (!axes && (mouse.mouse_dx || mouse.mouse_dy) && config.mouseon) {
            damp_loc.forward += mouse.mouse_dx * (1.0/3);
            damp_loc.side += mouse.mouse_dy * (1.0/3);
            damp_loc.zoom_speed = damp_loc.turn = 0;
        }
        if (!(axes & 4)) DAMP_LoseInertia(&damp_loc.turn, 2.f/3);
        if (!(axes & 8)) DAMP_LoseInertia(&damp_loc.zoom_speed, 2.f/3);
        damp_loc.forward += damp_loc.turn * DT;
        if (damp_loc.forward < 128.f) damp_loc.forward = 128;
        else if (damp_loc.forward > 472.f) damp_loc.forward = 472;
        damp_loc.side += damp_loc.zoom_speed * DT;
        if (damp_loc.side < 64.f) damp_loc.side = 64;
        else if (damp_loc.side > 296.f) damp_loc.side = 296;
        if (control.fire) {
            if (damp_loc.bullet_hyst == 999 && damp_loc.brun_bombs > 0) {
                float time, x, y;
                Point3D origin, target, ray;
                int enemy;

                --damp_loc.brun_bombs;
                origin = damp_loc.pos;
                origin.z -= 5.0;
                x = damp_loc.forward - 300.0;
                y = damp_loc.side - 180.0;
                ray.x = VIEW.norm_mat[0][0] * x + VIEW.norm_mat[0][1] * y;
                ray.y = VIEW.norm_mat[1][0] * x + VIEW.norm_mat[1][1] * y;
                ray.z = -600.f / VIEW.width;
                if (BULLET_TraceTarget(&damp_loc.pos, &ray, 1000, &target, NULL, NULL, 3, 48, 0))
                    time = sqrt((origin.z - target.z) * 2.0 / MOTION(damp_loc.controlalien).ginertia);
                else
                    time = 2.5f;
                ray.x = (target.x - origin.x) * (1.f / time);
                ray.y = (target.y - origin.y) * (1.f / time);
                ray.z = 0;
                enemy = find_named_enemy("XBN_BOMB");
                if (enemy >= 0) {
                    alien_data *bomb;
                    ssam *sample;

                    bomb = gen_alien(damp_loc.arena, origin.x, origin.y, origin.z, 1, enemy, NULL, 0);
                    bomb->pickup.ticks = 900;
                    MOTION(bomb).scale = 1;
                    bomb->pickup.kind = 129;
                    MOTION(bomb).ainertia = 0;
                    bomb->flags |= 0x818a6;
                    MOTION(bomb).vel = ray;
                    MOTION(bomb).vpn = damp_loc.vpn;
                    setup_alien_draw(bomb);
                    bomb->ambname = bomb_sound_name;
                    sample = SOUND_Lookup(bomb_sound_name);
                    if (sample)
                        bomb->ambient = SOUND_Start3DDup(&bomb->ambient, sample, 0x2000e,
                                                     &MOTION(bomb).pos, &MOTION(bomb).pos,
                                                     NULL, 32767, 1, 50);
                }
            }
            damp_loc.bullet_hyst -= TICKS;
        } else
            damp_loc.bullet_hyst = 999;
        if (damp_loc.brun_bombs < 10) {
            damp_loc.brun_bomb_timer -= SECONDS;
            if (damp_loc.brun_bomb_timer <= 0) {
                damp_loc.brun_bomb_timer = 1;
                damp_loc.brun_bombs++;
            }
        } else
            damp_loc.brun_bomb_timer = 1;
    } else
        damp_loc.zoom_speed = damp_loc.lookud = 0;
    if (damp_loc.controlalien->hitpts != 10000) {
        hurt_damp2(10000 - damp_loc.controlalien->hitpts, NULL);
        damp_loc.controlalien->hitpts = 10000;
        if (player.health <= 0) {
            damp_loc.controlalien->hitpts = 0;
            destroy_alien1(damp_loc.controlalien);
        }
    }
}

void damp_chaingunsound(int playing)
{
    if (playing) {
        if (player.bullets[0] > 0) {
            SOUND_StopOne(traverse_sounds.chaingun_sample);
            SOUND_SpotEffectOne(traverse_sounds.super_chaingun_sample, 0);
        } else {
            SOUND_StopOne(traverse_sounds.super_chaingun_sample);
            SOUND_SpotEffectOne(traverse_sounds.chaingun_sample, 0);
        }
    } else {
        SOUND_StopOne(traverse_sounds.chaingun_sample);
        SOUND_StopOne(traverse_sounds.super_chaingun_sample);
    }
}
