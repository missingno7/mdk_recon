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
#include "fields.h"
#include "game.h"
void sniper_forceout(void)
{
    if (!DAMP_VIEW.sniper_mode)
        return;

    DAMP_VIEW.sniper_mode = 0;
    clearVideo();
    if (CONTROL_STATE.fadedout) {
        strike_fade_in(1, menu_palette);
        CONTROL_STATE.fadedout = 0;
    }
    VIEW.vpn_zang = damp_loc.player_arena->normalzang;
    GAME_STATE.scope_view = 0;
    VIEW.width = 2.4f;
    STOP_MOTION();
    SOUND_SetSphereSpace();
    SOUND_StopOne(traverse_sounds.sniper_lock_sample);
    SOUND_StopOne(traverse_sounds.breath_sample);
    DAMP_VIEW.sniper_ready = 0;
    DAMP_FLASH.return_height = 8;
    DAMP_FLASH.pivot_height = 4.5f;
    damp_loc.active = -101;
    DAMP_AXES.pitch = 0;
    DAMP_ANIM.priority = 0;
    DAMP_CAMERA.anim = 100;
}

#define MUZZLE(x, y) do { \
    if (DAMP_AIR.firing && (DAMP_SIGHT.phase & 1)) { \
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

    if (!stereo_eye || !stereo) {
        previous = DAMP_ANIM.frame;
        muzzle_sprite = NULL;
        switch (DAMP_CAMERA.anim) {
        case 1000:
            if (NEW_ANIM)
                RESET_FRAME();
            player_sprite = anim_step_dir(ANIM(takeof), 1, &previous);
            if (DAMP_ANIM.frame < previous) {
                DAMP_ANIM.frame = 0;
                DAMP_CAMERA.anim = 1001;
                DAMP_FLASH.flight = 1;
            }
            break;
        case 1001:
            player_sprite = anim_step_dir(ANIM(floatc), 1, &previous);
            break;
        case 600:
            player_sprite = damp_run_anim_frame(ANIM(run), DAMP_ANIM.direction, &previous);
            if (detecttriggerframe(0, DAMP_ANIM.direction, previous, DAMP_ANIM.frame))
                SOUND_SpotEffectDup(traversal_timer ? traverse_sounds.footstep1 : traverse_sounds.footstep3);
            if (detecttriggerframe(13, DAMP_ANIM.direction, previous, DAMP_ANIM.frame)) {
                SOUND_SpotEffectDup(traversal_timer ? traverse_sounds.footstep2 : traverse_sounds.footstep4);
                traversal_timer = !traversal_timer;
            }
            break;
        case 601:
            player_sprite = anim_step_dir(ANIM(runfir), DAMP_ANIM.direction, &previous);
            if (detecttriggerframe(4, DAMP_ANIM.direction, previous, DAMP_ANIM.frame))
                SOUND_SpotEffectDup(traversal_timer ? traverse_sounds.footstep1 : traverse_sounds.footstep3);
            if (detecttriggerframe(17, DAMP_ANIM.direction, previous, DAMP_ANIM.frame)) {
                SOUND_SpotEffectDup(traversal_timer ? traverse_sounds.footstep2 : traverse_sounds.footstep4);
                traversal_timer = !traversal_timer;
            }
            break;
        case 400:
            ifr = (int)(DAMP_MOVE.vpn * (1.0 / 180.0) * COUNT(trn45));
            ifr %= COUNT(trn45);
            if (ifr < 0)
                ifr += COUNT(trn45);
            previous = DAMP_ANIM.frame = ifr;
            MUZZLE(0, 0);
            player_sprite = FRAME(trn45, DAMP_ANIM.frame);
            break;
        case 700:
            if (NEW_ANIM) {
                RESET_FRAME();
                player_sprite = FRAME(fall, DAMP_ANIM.frame);
            } else if (!DAMP_AIR.zvel && (DAMP_SCREEN.flags & 1)) {
                SOUND_SpotEffectDup(traverse_sounds.land_sound);
                DAMP_CAMERA.anim = 200;
                DAMP_ANIM.priority = 2;
                DAMP_ANIM.frame = 0;
                player_sprite = FRAME(land, DAMP_ANIM.frame);
                if (!control.jump)
                    DAMP_AIR.landing = 0;
            } else {
                DAMP_ANIM.frame += TICKS;
                if (DAMP_ANIM.frame >= COUNT(fall))
                    DAMP_ANIM.frame -= COUNT(fall);
                player_sprite = FRAME(fall, DAMP_ANIM.frame);
            }
            MUZZLE(40, 6);
            break;
        case 200:
            if (NEW_ANIM) {
                RESET_FRAME();
            } else if ((DAMP_ANIM.frame += TICKS) >= COUNT(land)) {
                DAMP_ANIM.priority = 0;
                {
                    int count = COUNT(land);
                    DAMP_ANIM.frame = count - 1;
                }
            }
            player_sprite = FRAME(land, DAMP_ANIM.frame);
            break;
        case 806:
            if (NEW_ANIM) {
                RESET_FRAME();
            } else {
                DAMP_ANIM.frame += TICKS;
                if (previous <= 8 && DAMP_ANIM.frame >= 8 && !FLOOR_FACE &&
                    DAMP_AIR.zvel <= 0.0 && !DAMP_AIR.chute) {
                    DAMP_ANIM.frame = 8;
                } else if (DAMP_ANIM.frame >= COUNT(crashl) * 2) {
                    DAMP_ANIM.frame = COUNT(crashl) * 2 - 1;
                    DAMP_ANIM.priority = 0;
                }
            }
            player_sprite = FRAME(crashl, DAMP_ANIM.frame / 2);
            break;
        case 800:
            if (NEW_ANIM) {
                SOUND_StopOne(traverse_sounds.chute_loop);
                RESET_FRAME();
            } else {
                if (DAMP_AIR.hang != 1) {
                    float costa, sinta, bwd;
                    int i, idx;
                    for (i = 0; i < TICKS; i++) {
                        DAMP_ANIM.frame++;
                        sincosd(DAMP_MOVE.vpn, &sinta, &costa);
                        idx = (DAMP_ANIM.frame + 1) >> 1;
                        if (idx < 15) {
                            damp_loc.pos.z += (climb_height[idx+1] - climb_height[idx]) * (17.0/24) * .5;
                            bwd = (climb_offset[idx+1] - climb_offset[idx]) * (17.0/24) * .5;
                            damp_loc.pos.x -= costa * bwd;
                            damp_loc.pos.y -= sinta * bwd;
                        }
                    }
                }
                if (DAMP_ANIM.frame >= COUNT(hang) * 2 - 1) {
                    DAMP_ANIM.frame = COUNT(hang) * 2 - 1;
                    DAMP_AIR.hang = DAMP_ANIM.priority = 0;
                }
            }
            player_sprite = FRAME(hang, DAMP_ANIM.frame / 2);
            break;
        case 804:
            if (DAMP_AXES.pitch < 0) {
                DAMP_ANIM.frame = DAMP_AXES.pitch / (-60.f - damp_loc.player_arena->normalzang) * (COUNT(looku) - 1);
                player_sprite = FRAME(looku, DAMP_ANIM.frame);
            } else if (DAMP_AXES.pitch <= 0) {
                DAMP_ANIM.frame = 0;
                DAMP_ANIM.priority = 0;
                player_sprite = FRAME(looku, DAMP_ANIM.frame);
            } else {
                DAMP_ANIM.frame = DAMP_AXES.pitch / (90.f - damp_loc.player_arena->normalzang) * (COUNT(lookd) - 1);
                player_sprite = FRAME(lookd, DAMP_ANIM.frame);
            }
            break;
        case 701:
            if (NEW_ANIM) {
                RESET_FRAME();
                SOUND_SpotEffectDup(traverse_sounds.chute_start);
                player_sprite = FRAME(chute, DAMP_ANIM.frame);
            } else if (DAMP_ANIM.frame < 4) {
                DAMP_ANIM.frame += TICKS;
                if (DAMP_ANIM.frame > 4)
                    DAMP_ANIM.frame = 4;
                player_sprite = FRAME(chute, DAMP_ANIM.frame);
            } else if (DAMP_AIR.chute) {
                DAMP_ANIM.frame += TICKS;
                if (DAMP_ANIM.frame >= COUNT(chutec) * 2 + 2)
                    DAMP_ANIM.frame = 4;
                if (DAMP_ANIM.frame >= COUNT(chutec) + 4)
                    player_sprite = FRAME(chutec, COUNT(chutec) * 2 + 4 - DAMP_ANIM.frame - 2);
                else
                    player_sprite = FRAME(chutec, DAMP_ANIM.frame - 4);
                SOUND_SpotEffectOne(traverse_sounds.chute_loop, 0);
                MUZZLE(20, 0);
            } else {
                if (SOUND_GetPlay(traverse_sounds.chute_loop)) {
                    SOUND_StopOne(traverse_sounds.chute_loop);
                    SOUND_SpotEffectDup(traverse_sounds.chute_stop);
                }
                DAMP_ANIM.frame += TICKS;
                if (DAMP_ANIM.frame >= COUNT(chute) - 1) {
                    DAMP_ANIM.frame = COUNT(chute) - 1;
                    DAMP_ANIM.priority = 0;
                }
                player_sprite = FRAME(chute, DAMP_ANIM.frame);
            }
            break;
        case 702:
            if (NEW_ANIM) {
                RESET_FRAME();
            } else if (DAMP_ANIM.frame < 10) {
                DAMP_ANIM.frame++;
            } else {
                int step;
                while (DAMP_AIR.zvel <= jump_speeds[step = DAMP_ANIM.frame] && step < 16)
                    DAMP_ANIM.frame = step + 1;
                if (DAMP_ANIM.frame == 16) {
                    DAMP_CAMERA.anim = 700;
                    DAMP_ANIM.priority = 7;
                    DAMP_ANIM.frame = 0;
                    player_sprite = FRAME(fall, 0);
                }
                if (DAMP_AIR.zvel <= 0)
                    DAMP_AIR.falling++;
            }
            if (!DAMP_AIR.zvel && (DAMP_SCREEN.flags & 1)) {
                SOUND_SpotEffectDup(traverse_sounds.land_sound);
                DAMP_CAMERA.anim = 200;
                DAMP_ANIM.priority = 2;
                DAMP_ANIM.frame = 0;
                player_sprite = FRAME(land, 0);
            }
            if (DAMP_CAMERA.anim == 702) {
                MUZZLE(0, 0);
                player_sprite = FRAME(jump, DAMP_ANIM.frame);
            }
            break;
        case 703:
            if (NEW_ANIM) {
                RESET_FRAME();
            } else if (DAMP_ANIM.frame < 7) {
                DAMP_ANIM.frame++;
            } else {
                int step;
                while (DAMP_AIR.zvel <= jump_speeds_2[step = DAMP_ANIM.frame] && step < 12)
                    DAMP_ANIM.frame = step + 1;
                if (DAMP_ANIM.frame == 12) {
                    DAMP_CAMERA.anim = 700;
                    DAMP_ANIM.priority = 7;
                    DAMP_ANIM.frame = 0;
                    player_sprite = FRAME(fall, 0);
                }
                if (DAMP_AIR.zvel <= 0)
                    DAMP_AIR.falling++;
            }
            if (!DAMP_AIR.zvel && (DAMP_SCREEN.flags & 1)) {
                SOUND_SpotEffectDup(traverse_sounds.land_sound);
                DAMP_CAMERA.anim = 200;
                DAMP_ANIM.priority = 2;
                DAMP_ANIM.frame = 0;
                player_sprite = FRAME(land, 0);
            }
            if (DAMP_CAMERA.anim == 703) {
                MUZZLE(0, -10);
                player_sprite = FRAME(rjmp, DAMP_ANIM.frame + 4);
            }
            break;
        case 500:
            if (NEW_ANIM)
                RESET_FRAME();
            else if ((DAMP_ANIM.frame += TICKS) >= COUNT(side))
                DAMP_ANIM.frame = 0;
            player_sprite = FRAME(side, DAMP_ANIM.frame);
            MUZZLE(0, 0);
            break;
        case 807:
            if (NEW_ANIM) {
                RESET_FRAME();
                player_sprite = FRAME(slip, DAMP_ANIM.frame);
            } else if (++DAMP_ANIM.frame >= COUNT(slip)) {
                DAMP_ANIM.frame = 0;
                DAMP_CAMERA.anim = 808;
                player_sprite = FRAME(slide, DAMP_ANIM.frame);
            } else {
                player_sprite = FRAME(slip, DAMP_ANIM.frame);
            }
            break;
        case 808:
            if (NEW_ANIM)
                RESET_FRAME();
            else if ((DAMP_ANIM.frame += TICKS) >= COUNT(slide))
                DAMP_ANIM.frame -= COUNT(slide);
            player_sprite = FRAME(slide, DAMP_ANIM.frame);
            break;
        case 810:
            if (NEW_ANIM)
                RESET_FRAME();
            else if ((++DAMP_ANIM.frame) >= COUNT(bslide))
                DAMP_ANIM.frame = COUNT(bslide) - 1;
            player_sprite = FRAME(bslide, DAMP_ANIM.frame);
            break;
        case 809:
            if (NEW_ANIM)
                RESET_FRAME();
            else if ((DAMP_ANIM.frame += TICKS) >= COUNT(fslide))
                DAMP_ANIM.frame -= COUNT(fslide);
            player_sprite = FRAME(fslide, DAMP_ANIM.frame);
            break;
        case 300:
            if (NEW_ANIM)
                RESET_FRAME();
            else if ((DAMP_ANIM.frame += TICKS) >= COUNT(shot) - 1)
                DAMP_ANIM.frame = 0;
            player_sprite = FRAME(shot, DAMP_ANIM.frame);
            break;
        case 803:
            if (NEW_ANIM)
                RESET_FRAME();
            else
                DAMP_ANIM.frame += TICKS;
            SOUND_SpotEffectOne(traverse_sounds.scope_in, 1);
            DAMP_FLASH.return_height = 0;
            damp_loc.active = DAMP_FLASH.sprite_scale * DAMP_FLASH.pivot_height + 29;
            DAMP_FLASH.pivot_height = 4;
            if (!DAMP_VIEW.sniper_ready) {
                SOUND_SetConicSpace();
                DAMP_VIEW.sniper_ready = 1;
            }
            player_sprite = FRAME(still, 0);
            break;
        case 900:
            if (NEW_ANIM) {
                RESET_FRAME();
                SOUND_StopOne(traverse_sounds.breath_sample);
                SOUND_SpotEffectOne(traverse_sounds.scope_out, 1);
                DAMP_FLASH.return_height = 8;
                DAMP_FLASH.pivot_height = 4.5f;
                damp_loc.active = -101;
            } else {
                strike_fade_in(8, menu_palette);
                CONTROL_STATE.fadedout = 0;
                DAMP_ANIM.frame += TICKS;
                DAMP_ANIM.priority = 0;
                DAMP_FLASH.return_height = 8;
                DAMP_FLASH.pivot_height = 4.5f;
                damp_loc.active = -101;
            }
            player_sprite = FRAME(still, 0);
            break;
        case 901:
            if (NEW_ANIM) {
                RESET_FRAME();
                SOUND_StopOne(traverse_sounds.breath_sample);
            } else if ((DAMP_ANIM.frame += TICKS) >= COUNT(bang) + COUNT(bflip) - 1) {
                DAMP_ANIM.frame = COUNT(bang) + COUNT(bflip) - 1;
                DAMP_ANIM.priority = 0;
            }
            if (DAMP_ANIM.frame < COUNT(bang)) {
                player_sprite = FRAME(bang, DAMP_ANIM.frame);
            } else {
                DAMP_SLIDE.push_x = DAMP_SLIDE.push_y = 0;
                player_sprite = FRAME(bflip, DAMP_ANIM.frame - COUNT(bang));
            }
            break;
        case 1002:
            if (NEW_ANIM) {
                RESET_FRAME();
                SOUND_StopOne(traverse_sounds.breath_sample);
            } else if ((DAMP_ANIM.frame += TICKS) >= COUNT(bang))
                DAMP_ANIM.frame = COUNT(bang) - 1;
            player_sprite = FRAME(bang, DAMP_ANIM.frame);
            break;
        case 805:
            if (NEW_ANIM) {
                player.pickupsvisible = 60;
                RESET_FRAME();
            } else {
                DAMP_ANIM.frame += TICKS;
                if (detecttriggerframe(8, 1, previous, DAMP_ANIM.frame)) {
                    player.pickupsvisible = 60;
                    activate_pickup();
                }
                if (DAMP_ANIM.frame >= COUNT(spwep) - 1) {
                    DAMP_ANIM.frame = COUNT(spwep) - 1;
                    DAMP_ANIM.priority = 0;
                }
            }
            player_sprite = FRAME(spwep, DAMP_ANIM.frame);
            break;
        case 101:
            if (NEW_ANIM)
                RESET_FRAME();
            else if ((DAMP_ANIM.frame += TICKS) >= COUNT(idle) - 1) {
                DAMP_ANIM.priority = 0;
                DAMP_ANIM.frame = COUNT(idle) - 1;
            }
            player_sprite = FRAME(idle, DAMP_ANIM.frame);
            break;
        case 100:
            if (NEW_ANIM)
                RESET_FRAME();
            else if ((DAMP_ANIM.frame += TICKS) >= COUNT(still) - 1) {
                DAMP_ANIM.priority = 0;
                DAMP_ANIM.frame = COUNT(still) - 1;
            }
            player_sprite = FRAME(still, DAMP_ANIM.frame);
            break;
        case 201:
            if (NEW_ANIM)
                RESET_FRAME();
            else if ((DAMP_ANIM.frame += TICKS) >= COUNT(surf) - 1)
                DAMP_ANIM.frame = 0;
            DAMP_FLASH.pivot_height = 4.5f;
            player_sprite = FRAME(surf, DAMP_ANIM.frame);
            MUZZLE(-42, 12);
            break;
        case 801:
            if (NEW_ANIM) {
                RESET_FRAME();
            } else {
                if (DAMP_ANIM.frame > COUNT(surfj) / 2) {
                    if ((DAMP_ANIM.frame += TICKS) >= COUNT(surfj)) {
                        DAMP_ANIM.frame = COUNT(surfj) - 1;
                        DAMP_CAMERA.anim = 201;
                        DAMP_ANIM.priority = 2;
                        DAMP_FLASH.pivot_height = 4.5f;
                    }
                } else {
                    if ((DAMP_ANIM.frame += TICKS) > COUNT(surfj) / 2)
                        DAMP_ANIM.frame = COUNT(surfj) / 2;
                }
                if (DAMP_ANIM.frame >= COUNT(surfj) / 2) {
                    if ((DAMP_FLASH.pivot_height += SECONDS) > 4.5)
                        DAMP_FLASH.pivot_height = 4.5f;
                } else
                    DAMP_FLASH.pivot_height = 4.5 - DAMP_ANIM.frame * .2;
                if (FLOOR_FACE) {
                    if (DAMP_ANIM.frame > COUNT(surfj) / 2 - 2) {
                        if (DAMP_ANIM.frame < COUNT(surfj) / 2 + 1)
                            DAMP_ANIM.frame = COUNT(surfj) / 2 + 1;
                    } else {
                        DAMP_CAMERA.anim = 201;
                        DAMP_ANIM.priority = 2;
                        DAMP_FLASH.pivot_height = 4.5f;
                    }
                }
            }
            player_sprite = FRAME(surfj, DAMP_ANIM.frame);
            break;
        default:
            debug_error("Unknown Damp Animation");
            DAMP_ANIM.priority = 0;
        }
        DAMP_ANIM.last = DAMP_CAMERA.anim;
    }
    if ((!eventState || (DAMP_VIEW.sniper_mode && DAMP_VIEW.sniper_ready < 2)) && GAME_STATE.drawscreen) {
        sprite_depth = object->avgz;
        draw_damp_anim(DAMP_SCREEN.x, DAMP_SCREEN.y + damp_loc.active, player_sprite, muzzle_sprite, muzzle_x, muzzle_y);
    }
    if (DAMP_SIGHT.active)
        DrawAxisBox(&object->bbox.min, &object->bbox.max);
}

Triangle *push_damp(float dx, float dy, float dz, float step, Point3D *radius, Plane3D **plane)
{
    Point3D correction, end;
    struct { Point3D start, result; } trace;
    alien_data *alien;
    Object *part;
    int hits, i, contact;
    Triangle *flags = NULL;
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
    if (DAMP_AIR.collision) {
        end.x = trace.start.x + dx;
        end.y = trace.start.y + dy;
        end.z = trace.start.z + dz;
        flags = cyl_bsp_coll(&trace.start, &end, radius, &trace.result, 4, BSP_DATA(damp_loc.player_arena),
                             step, plane, pushdampcallback);
        if (!flags && damp_loc.arenashow && !damp_loc.mat_loading && DAMP_CAMERA.arenaShowOn && !damp_loc.mount) {
            end = trace.result;
            flags = cyl_bsp_coll(&trace.start, &end, radius, &trace.result, 0, BSP_DATA(damp_loc.arenashow),
                                 step, plane, pushdampcallback);
        }
        dx = trace.result.x - trace.start.x;
        dy = trace.result.y - trace.start.y;
        dz = trace.result.z - trace.start.z;
    } else if (plane)
        *plane = NULL;

    damp_loc.bounds.min.x = trace.start.x - radius->x;
    damp_loc.bounds.max.x = trace.start.x + radius->x;
    damp_loc.bounds.min.y = trace.start.y - radius->y;
    damp_loc.bounds.max.y = trace.start.y + radius->y;
    damp_loc.bounds.min.z = trace.start.z - radius->z;
    damp_loc.bounds.max.z = trace.start.z + radius->z;
    if (DAMP_AIR.enemies && collide_aliens) {
        BoundBox sweep, expanded;
        hits = 0;
        sweep = damp_loc.bounds;
        if (dx < 0.0) sweep.min.x += dx;
        else sweep.max.x += dx;
        if (dy < 0.0) sweep.min.y += dy;
        else sweep.max.y += dy;
        if (dz < 0.0) sweep.min.z += dz;
        else sweep.max.z += dz;
        end.x = trace.start.x + dx;
        end.y = trace.start.y + dy;
        end.z = trace.start.z + dz;
        for (alien = damp_loc.player_arena->alive_alien; alien; alien = alien->next) {
            if (!ALIEN_KIND(alien).alive || !alien->hitpts || (alien->flags & 0x810) ||
                alien == damp_loc.mount)
                continue;
            if (damp_loc.platform_object == alien)
                sweep.min.z = damp_loc.pos.z + 1;
            else {
                sweep.min.z = damp_loc.bounds.min.z;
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
                damp_loc.touched_objects = alien;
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
        if (DAMP_AIR.collision && hits) {
            cyl_bsp_coll(&trace.start, &end, radius, &trace.result, 0, BSP_DATA(damp_loc.player_arena), step, NULL, NULL);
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
    return flags;
}

void pushdampcallback(Plane3D *plane, Triangle *tri, Point3D *hit, int flags)
{
    BSP_RegisterHit(damp_loc.player_arena, tri, 0, 8, -11, hit, &damp_loc.pos, &DAMP_MOVE.lastloc);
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

    damp_loc.touched_objects = NULL;
    DAMP_ANIM.forward = roll_set = 0;
    if (DAMP_FLASH.flight) {
        ENDLEV_HandleDamp();
        return;
    }
    next_damp_animpri = next_damp_anim = 0;
    if (DAMP_CAMERA.anim == 600 || DAMP_CAMERA.anim == 601 || DAMP_CAMERA.anim == 300 ||
        DAMP_CAMERA.anim == 400 || DAMP_CAMERA.anim == 500)
        DAMP_ANIM.priority = 0;

    if (damp_loc.mount) {
        if (!(damp_loc.mount->flags & CONTROLLED)) {
            sincosd(DAMP_MOVE.vpn, &s, &c);
            if (CONTROL_STATE.flags & CONTROL_BOARD) {
                DAMP_CAMERA.anim = 100;
                DAMP_ANIM.priority = 0;
                MOTION(damp_loc.mount).vel.x = (DAMP_AXES.forward*c + DAMP_AXES.side*s) * 30 * 1.1;
                MOTION(damp_loc.mount).vel.y = (DAMP_AXES.forward*s - DAMP_AXES.side*c) * 30 * 1.1;
                MOTION(damp_loc.mount).vel.z = DAMP_AIR.zvel;
                MOTION(damp_loc.mount).ginertia = 64;
                MOTION(damp_loc.mount).ainertia = 0;
                MOTION(damp_loc.mount).pos.x = damp_loc.pos.x;
                MOTION(damp_loc.mount).pos.y = damp_loc.pos.y;
                MOTION(damp_loc.mount).pos.z = damp_loc.pos.z;
                DAMP_AIR.falling = 1;
                SOUND_StopOne(SOUND_Lookup("SKI"));
                SOUND_StopOne(SOUND_Lookup("SKILAND"));
                SOUND_StopOne(SOUND_Lookup("SKITURN"));
            } else if (CONTROL_STATE.flags & CONTROL_BOMBER) {
                damp_loc.mount->flags &= ~16;
                eventState = 0;
                STOP_MOTION();
            } else if (CONTROL_STATE.flags & CONTROL_DROID) {
                DAMP_CAMERA.anim = 703;
                DAMP_ANIM.priority = 7;
                DAMP_AIR.jumping = 1;
                DAMP_AIR.hold = 0;
                DAMP_AIR.zvel = 40;
                DAMP_AIR.landing = DAMP_AIR.jump_lock = 1;
                DAMP_AXES.forward = 2.f/3;
                SOUND_StopOne(traverse_sounds.droid_sound);
            }
            damp_loc.mount = NULL;
        } else if (CONTROL_STATE.flags & CONTROL_DROID) {
            DAMP_ControlAlertDroid();
            DAMP_PickupControls();
        } else if (CONTROL_STATE.flags & CONTROL_BOARD) {
            DAMP_ControlSnowBoard();
            DAMP_PickupControls();
        } else if (CONTROL_STATE.flags & CONTROL_BOMBER) {
            DAMP_ControlBomber();
            DAMP_PickupControls();
        } else {
            debug_error("Unrecognised controlalien");
            damp_loc.mount->flags &= ~CONTROLLED;
            damp_loc.mount = NULL;
        }
    } else if (DAMP_VIEW.sniper_mode) {
        if (!DAMP_VIEW.sniper_ready)
            STOP_MOTION();
        else {
            DAMP_SniperControls();
            DAMP_SniperPickupControls();
        }
    } else if (DAMP_CAMERA.anim >= 800) {
        STOP_MOTION();
        if (DAMP_CAMERA.anim == 901 && (DAMP_SLIDE.push_x || DAMP_SLIDE.push_y)) {
            Point3D delta = {0, 0, 0};
            delta.x = DAMP_SLIDE.push_x;
            delta.y = DAMP_SLIDE.push_y;
            if (FLOOR_FACE)
                FAN_CheckConveyors(damp_loc.player_arena, &damp_loc.pos, &delta, FLOOR_FACE);
            push_damp(delta.x, delta.y, delta.z, .75f, NULL, NULL);
            DAMP_LoseInertia(&DAMP_SLIDE.push_x, .1f);
            DAMP_LoseInertia(&DAMP_SLIDE.push_y, .1f);
        }
        DAMP_HandleSliding();
        DAMP_HandleJumping(NULL);
        DAMP_HandleLooking();
        DAMP_PickupControls();
    } else {
        DAMP_StandardControls();
        DAMP_PickupControls();
        if (damp_loc.platform_object && DAMP_PLATFORM.ledge)
            damp_loc.touched_objects = damp_loc.platform_object;
        if (damp_loc.touched_objects && ALIEN_KIND(damp_loc.touched_objects).alive &&
            (damp_loc.touched_objects->flags & CONTROLLED) && !damp_loc.mount && !DAMP_AIR.firing) {
            damp_loc.mount = damp_loc.touched_objects;
            if ((strmatch("XD", damp_loc.mount->model->ename) ||
                 strmatch("XD2", damp_loc.mount->model->ename)) && !DAMP_AIR.firing && !DAMP_AIR.falling) {
                CONTROL_STATE.flags = 0x10039;
                damp_loc.mount->flags |= 0x80000;
                BOARD_HEADING = MOTION(damp_loc.mount).vpn;
                damp_loc.pos = MOTION(damp_loc.mount).pos;
                next_damp_animpri = next_damp_anim = 0;
                STOP_MOTION();
            } else if (strmatch("XSNOWB", damp_loc.mount->model->ename)) {
                CONTROL_STATE.flags = 0x20002;
                damp_loc.mount->flags |= 0x80800;
                if (DAMP_PLATFORM.ledge) {
                    sniper_forceout();
                    DAMP_PLATFORM.ledge = 0;
                }
                damp_loc.mount->flags &= ~0x800100;
                next_damp_animpri = next_damp_anim = 0;
                BOARD_HEADING = MOTION(damp_loc.mount).vpn;
                STOP_MOTION();
            } else if (strmatch("X_STRIKE", damp_loc.mount->model->ename) ||
                       strmatch("XE", damp_loc.mount->model->ename)) {
                CONTROL_STATE.flags = 0x40031;
                DAMP_MOVE.vpn = MOTION(damp_loc.mount).vpn;
                next_damp_anim = 0;
                next_damp_animpri = 0;
                eventState = 1;
                view_reset = 0;
                damp_loc.pos = MOTION(damp_loc.mount).pos;
                eventPosition.x = eventPosition.y = 0;
                DAMP_SIGHT.active = 0;
                eventPosition.z = 50;
                DAMP_AXES.forward = 300;
                DAMP_AXES.side = 180;
                DAMP_AXES.turn = DAMP_AXES.zoom_speed = 0;
                CONTROL_STATE.bombs = 10;
                CONTROL_STATE.bomb_delay = 1;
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
    input_read_axes();
    if (!GAME_STATE.no_die && !player.health) {
        memset(&control, 0, sizeof(control));
        if (!damp_loc.delay)
            damp_loc.delay = 240;
        else {
            damp_loc.delay -= TICKS;
            if (damp_loc.delay < 210 && damp_loc.pos.z >= DAMP_MOVE.lastloc.z)
                damp_loc.delay -= 30;
            if (damp_loc.delay < 1)
                damp_loc.delay = 1;
        }
    }
    DAMP_HandlePickups();
    if (!DAMP_ANIM.priority && !next_damp_animpri) {
        if ((DAMP_SIGHT.idle || rndint(100) < 5) && !damp_loc.mount) {
            DAMP_SIGHT.idle = 0;
            next_damp_anim = 101;
            next_damp_animpri = 1;
        } else {
            DAMP_ANIM.last = 0;
            next_damp_anim = 100;
            next_damp_animpri = 1;
        }
    }
    if (DAMP_CAMERA.anim == 1002 || damp_loc.delay == 1) {
        DAMP_FLASH.red += SECONDS * 100;
        if (DAMP_FLASH.red > 255) {
            DAMP_FLASH.red = 0;
            player.deaths++;
            captureThumbnail(&save_preview);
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
            DAMP_AXES.hurt = 5;
        react = DAMP_AXES.hurt >= 5.f && !DAMP_AIR.hang && !damp_loc.mount;
        if (react && (DAMP_AIR.zvel || !(DAMP_SCREEN.flags & 1))) {
            test = damp_loc.pos;
            test.z -= 13;
            if (!intersect_bsp(&damp_loc.pos, &test, BSP_DATA(damp_loc.player_arena), &hit))
                react = 0;
            else if (DAMP_AIR.zvel > -64.0)
                DAMP_AIR.zvel = -64;
        }
        if (react) {
            if (DAMP_VIEW.sniper_mode)
                sniper_forceout();
            if (CONTROL_STATE.fadedout) {
                strike_fade_in(1, menu_palette);
                CONTROL_STATE.fadedout = 0;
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
            DAMP_AXES.hurt = DAMP_AXES.pitch = 0;
            DAMP_SLIDE.immunity = 3;
            if (DAMP_AIR.firing) {
                DAMP_AIR.firing = 0;
                damp_chaingunsound(0);
            }
        }
        if (DAMP_AXES.hurt > 5.f)
            DAMP_AXES.hurt = 5;
        if (DAMP_AXES.hurt > 0)
            DAMP_AXES.hurt -= SECONDS * 2;
        if (DAMP_SLIDE.immunity > 0)
            DAMP_SLIDE.immunity -= SECONDS;
    }
    if (next_damp_animpri > DAMP_ANIM.priority) {
        DAMP_CAMERA.anim = next_damp_anim;
        DAMP_ANIM.priority = next_damp_animpri;
    }
    if (damp_loc.platform_object && DAMP_PLATFORM.ledge) {
        damp_loc.pos.x = MOTION(damp_loc.platform_object).pos.x;
        damp_loc.pos.y = MOTION(damp_loc.platform_object).pos.y;
        floor_z = MOTION(damp_loc.platform_object).pos.z + DAMP_SCREEN.foot_offset;
        if (damp_loc.pos.z < floor_z)
            damp_loc.pos.z = floor_z;
    }
    if (damp_loc.level_ending) {
        if (DAMP_CAMERA.anim != 1000) {
            if (DAMP_VIEW.sniper_mode) sniper_forceout();
            STOP_MOTION();
            DAMP_ANIM.last = 0;
            DAMP_CAMERA.anim = 1000;
            DAMP_ANIM.frame = 0;
            DAMP_ANIM.priority = 10;
        }
        if (!(DAMP_SCREEN.flags & 1)) {
            DAMP_FLASH.flight = 1;
            DAMP_CAMERA.anim = 1001;
            DAMP_ANIM.priority = 10;
        }
    }
}

/* Mac suggests dampanim. Keep the PC catalog name for the claim. */
byte *anim_step_dir(Animation *anim, int direction, int *draw_flags)
{
    if (DAMP_ANIM.last != DAMP_CAMERA.anim) {
        DAMP_ANIM.frame = 0;
        *draw_flags = 0;
    } else if (direction > 0) {
        DAMP_ANIM.frame += g_timing.g_frame_ticks;
        if (DAMP_ANIM.frame >= anim->frames)
            DAMP_ANIM.frame = 0;
    } else {
        DAMP_ANIM.frame -= g_timing.g_frame_ticks;
        if (DAMP_ANIM.frame < 0)
            DAMP_ANIM.frame = anim->frames - 1;
    }
    return (byte *)anim + anim->offset[DAMP_ANIM.frame];
}

byte *damp_run_anim_frame(Animation *anim, int direction, int *draw_flags)
{
    float stride;

    if (DAMP_ANIM.last != DAMP_CAMERA.anim) {
        *draw_flags = 0;
        DAMP_ANIM.run_frame = 0;
    } else {
        if (DAMP_AXES.forward > 0) {
            if (DAMP_AXES.forward > 2.0 / 3.0)
                stride = DAMP_AXES.forward * 1.5000000000000002 * 0.25 + 0.75;
            else
                stride = DAMP_AXES.forward * 1.5000000000000002 * 0.75 + 0.25;
        } else {
            if (DAMP_AXES.forward < -2.0 / 3.0)
                stride = DAMP_AXES.forward * 1.5000000000000002 * 0.25 - 0.75;
            else
                stride = DAMP_AXES.forward * 1.5000000000000002 * 0.75 - 0.25;
        }
        DAMP_ANIM.run_frame += g_timing.g_frame_dt_ticks * stride;
        {
            float frames = anim->frames;
            if (DAMP_ANIM.run_frame >= frames)
                DAMP_ANIM.run_frame -= frames;
            else if (DAMP_ANIM.run_frame < 0)
                DAMP_ANIM.run_frame += frames;
        }
    }
    DAMP_ANIM.frame = (int)DAMP_ANIM.run_frame;
    return (byte *)anim + anim->offset[DAMP_ANIM.frame];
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

    DAMP_AIR.firing = 0;
    DAMP_ApplyGravity();
    if (FLOOR_FACE) {
        if (FLOOR_FACE->extra.flags & 4) {
            accel = .5f;
            drag = .1f;
        } else
            accel = drag = 1;
    } else
        drag = accel = .75f;
    if (control.sidestep_accel) {
        DAMP_AddToInertia(&DAMP_AXES.turn, control.sidestep_accel * accel, control.sidestep_max * .25);
        side = 1;
    } else
        DAMP_LoseInertia2(&DAMP_AXES.turn, drag * SLOW_DRAG, drag * FAST_DRAG, 2.f/3);
    if (DAMP_AXES.turn != 0.0) {
        sincosd(DAMP_MOVE.vpn, &s, &c);
        delta.x = DAMP_AXES.turn * DT * s;
        delta.y = -DAMP_AXES.turn * DT * c;
        delta.z = 0;
        push_damp(delta.x, delta.y, 0, .75f, NULL, NULL);
    }
    if (DAMP_AIR.gravity && (DAMP_AIR.zvel < -30 || DAMP_AIR.zvel > 0) && !(DAMP_SCREEN.flags & 1)) {
        sprintf(diagnostic_buffer, "Vel: %6.2f", DAMP_AIR.zvel);
        sniper_forceout();
    }
    if (control.sniper_turn_accel && !side) {
        DAMP_AddToInertiaFD(&DAMP_AXES.side, control.sniper_turn_accel, control.sniper_turn_max);
        axes |= 2;
    }
    if (control.sniper_pitch_accel) {
        DAMP_AddToInertiaFD(&DAMP_AXES.forward, control.sniper_pitch_accel, control.sniper_pitch_max);
        axes |= 1;
    }
    if (!axes && config.mouseon && !side) {
        dx = mouse.mouse_dx * .12;
        dy = mouse.mouse_dy * .12;
        if (config.mouseyreversed) dy = -dy;
        VIEW.vpn_zang += dy * DT * VIEW.width * SCOPE_FACTOR;
        if (VIEW.vpn_zang < -50) VIEW.vpn_zang = -50;
        else if (VIEW.vpn_zang > 50.f) VIEW.vpn_zang = 50;
        DAMP_MOVE.vpn -= dx * DT * VIEW.width * SCOPE_FACTOR;
        if (DAMP_MOVE.vpn >= 360.f) DAMP_MOVE.vpn -= 360;
        if (DAMP_MOVE.vpn < 0) DAMP_MOVE.vpn += 360;
    }
    if (!(axes & 1))
        DAMP_LoseInertia2(&DAMP_AXES.forward, 32.f/30, 1.6f, 4);
    if (!(axes & 2))
        DAMP_LoseInertia2(&DAMP_AXES.side, 32.f/30, 1.6f, 4);
    if (DAMP_AXES.forward != 0.0) {
        VIEW.vpn_zang += DAMP_AXES.forward * DT * VIEW.width * SCOPE_FACTOR;
        if (VIEW.vpn_zang < -50) VIEW.vpn_zang = -50;
        else if (VIEW.vpn_zang > 50.f) VIEW.vpn_zang = 50;
    }
    if (DAMP_AXES.side != 0.0) {
        DAMP_MOVE.vpn -= DAMP_AXES.side * DT * VIEW.width * SCOPE_FACTOR;
        if (DAMP_MOVE.vpn >= 360.f) DAMP_MOVE.vpn -= 360;
        if (DAMP_MOVE.vpn < 0) DAMP_MOVE.vpn += 360;
    }
    if (DAMP_VIEW.sniper_ready) {
        if (control.sniper || FAN_FaceIsConveyor(damp_loc.player_arena, FLOOR_FACE)) {
            DAMP_VIEW.sniper_mode = 0;
            next_damp_anim = 900;
            next_damp_animpri = 9;
            if (!CONTROL_STATE.fadedout) {
                strike_fade_out(8, menu_palette);
                CONTROL_STATE.fadedout = 1;
            }
            clearVideo();
            VIEW.vpn_zang = damp_loc.player_arena->normalzang;
            DAMP_AXES.pitch = 0;
            GAME_STATE.scope_view = 0;
            VIEW.width = 2.4f;
            SOUND_StopOne(traverse_sounds.breath_sample);
            SOUND_SpotEffectOne(traverse_sounds.scope_out, 1);
            DAMP_FLASH.return_height = 8;
            DAMP_FLASH.pivot_height = 4.5f;
            damp_loc.active = -101;
            STOP_MOTION();
            SOUND_SetSphereSpace();
            SOUND_StopOne(traverse_sounds.sniper_lock_sample);
        }
        if (control.fire && DAMP_SIGHT.ready >= 5 && player.load_time == 0.0)
            create_bullet();
        DAMP_HandleSniperLockManual();
    }
}

void DAMP_HandleSniperLockManual(void)
{
    float limit, height;

    if (!DAMP_VIEW.sniper_mode || !DAMP_VIEW.sniper_ready)
        return;
    limit = 999;
    if (DAMP_ANIM.locked) {
        height = ALIEN_BOX(damp_loc.focus)->max.z - ALIEN_BOX(damp_loc.focus)->min.z;
        if (height < 10)
            height = 10;
        DAMP_SIGHT.lock_scale = DISTANCE(&damp_loc.pos, &MOTION(damp_loc.focus).pos);
        DAMP_SIGHT.lock_scale = height * 1.5 / DAMP_SIGHT.lock_scale;
        limit = DAMP_SIGHT.lock_scale * .25;
    }
    if (limit > .25)
        limit = .25f;

    if (control.sniper_zoomin_accel)
        DAMP_AddToInertia(&DAMP_AXES.zoom_speed, control.sniper_zoomin_accel, control.sniper_zoomin_max);
    else
        DAMP_LoseInertia(&DAMP_AXES.zoom_speed, .015f);

    if (DAMP_AXES.zoom_speed < 0) {
        if (VIEW.width > limit) {
            VIEW.width *= 1.0 / (1.0 - DAMP_AXES.zoom_speed);
            SOUND_SpotEffectOne(traverse_sounds.sniper_lock_sample, 0);
            if (VIEW.width <= limit)
                VIEW.width = limit;
        } else
            SOUND_StopOne(traverse_sounds.sniper_lock_sample);
    } else if (DAMP_AXES.zoom_speed > 0 && VIEW.width < 1.0) {
        SOUND_SpotEffectOne(traverse_sounds.sniper_lock_sample, 0);
        VIEW.width *= 1.0 + DAMP_AXES.zoom_speed;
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
    if (hotkeys_enabled && GAME_STATE.detail_codes && keys.values[14]) {
        DAMP_AIR.gravity = !DAMP_AIR.gravity;
        DAMP_AIR.collision = DAMP_AIR.gravity;
        if (!DAMP_AIR.gravity && !damp_snipergo) {
            damp_anim = 100;
            next_damp_anim = 100;
            DAMP_ANIM.last = 0;
            DAMP_ANIM.priority = 0;
            next_damp_animpri = 0;
            DAMP_AIR.zvel = 0;
            DAMP_AIR.hang = 0;
            DAMP_AIR.chute = 0;
            DAMP_AIR.falling = 0;
            DAMP_AIR.jumping = 0;
        }
    }
    if (GAME_STATE.cheat_mode && keys.values[24])
        damp_enemies = !damp_enemies;
    if (GAME_STATE.cheat_mode && keys.values[16]) {
        if (++sky_mode > 1) sky_mode = -1;
    }
    if (hotkeys_enabled && GAME_STATE.detail_codes && keys.values[19]) {
        damp_loc.pos.z += SECONDS * 66.66667;
        DAMP_AIR.zvel = 0;
    } else if (hotkeys_enabled && GAME_STATE.detail_codes && keys.values[22]) {
        damp_loc.pos.z -= SECONDS * 66.66667;
        DAMP_AIR.zvel = 0;
    }
    if (GAME_STATE.view_codes && keys.values[29]) {
        float width = VIEW.width;
        VIEW.width = width * 1.05;
    } else if (GAME_STATE.view_codes && keys.values[30]) {
        float width = VIEW.width;
        VIEW.width = width * 0.95238095238095233;
    }
    if (GAME_STATE.view_codes && keys.values[27]) {
        damp_loc.player_arena->normalzang -= DT * 4.0 * .2;
        if (damp_loc.player_arena->normalzang < -30) damp_loc.player_arena->normalzang = -30;
        VIEW.vpn_zang = damp_loc.player_arena->normalzang;
    } else if (GAME_STATE.view_codes && keys.values[28]) {
        damp_loc.player_arena->normalzang += DT * 4.0 * .2;
        if (damp_loc.player_arena->normalzang > 30) damp_loc.player_arena->normalzang = 30;
        VIEW.vpn_zang = damp_loc.player_arena->normalzang;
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
            forcepcorrect = !forcepcorrect;
        if (GAME_STATE.cheat_mode && keys.values[38]) {
            view_active = !view_active;
            view_reset = !view_reset;
        }
        if (GAME_STATE.cheat_mode && keys.values[39])
            GAME_STATE.quit_game = 1;
        if (GAME_STATE.cheat_mode && keys.values[37])
            force_edge_color = !force_edge_color;
        if (GAME_STATE.cheat_mode && keys.values[32]) {
            sprintf(text, "Stats arena %s", damp_loc.player_arena->name);
            debug_error(text);
            MemBlockStats();
        }
    }
}

/* Mac and PS1 name this DAMP_ShakeScreen. */
void DAMP_ShakeScreen(float amount)
{
    if (DAMP_SIGHT.shake < amount)
        DAMP_SIGHT.shake = amount;
}
void DAMP_StandardControls(void)
{
    int axes = 0, moving_forward = 0;
    float c, s, drag, accel, turn, y, x;
    Point3D delta;

    if (damp_loc.level_ending)
        return;
    if (FLOOR_FACE) {
        if (FLOOR_FACE->extra.flags & 4) {
            accel = .5f;
            drag = .1f;
        } else
            accel = drag = 1;
    } else
        drag = accel = .75f;
    sincosd(DAMP_MOVE.vpn, &s, &c);
    if (control.sidestep_accel) {
        DAMP_AddToInertia(&DAMP_AXES.side, control.sidestep_accel * accel, control.sidestep_max);
        axes |= 2;
    }
    if (control.turn_accel && !DAMP_AIR.turn_lock) {
        if (!control.mouse4turn)
            DAMP_AddToInertiaFD(&DAMP_AXES.turn, control.turn_accel, control.turn_max);
        else
            DAMP_AddToInertia(&DAMP_AXES.turn, control.turn_accel, control.turn_max);
        axes |= 8;
    }
    if (DAMP_AIR.turn_lock > 2)
        DAMP_AIR.turn_lock = 0;
    else if (DAMP_AIR.turn_lock == 1 && control.turn_accel >= 0)
        DAMP_AIR.turn_lock = 0;
    else if (DAMP_AIR.turn_lock == 2 && control.turn_accel <= 0)
        DAMP_AIR.turn_lock = 0;

    if (control.move_accel && (!damp_loc.platform_object || !DAMP_PLATFORM.ledge)) {
        DAMP_ANIM.forward = 1;
        DAMP_AddToInertia(&DAMP_AXES.forward, control.move_accel, control.move_max);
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
        DAMP_LoseInertia2(&DAMP_AXES.forward, drag * SLOW_DRAG, drag * FAST_DRAG, 2.f/3);
    if (!(axes & 2))
        DAMP_LoseInertia2(&DAMP_AXES.side, drag * SLOW_DRAG, drag * FAST_DRAG, 2.f/3);
    if (!(axes & 8))
        DAMP_LoseInertia2(&DAMP_AXES.turn, .55f, 1.6f, 4);

    delta.x = delta.y = delta.z = 0;
    if (FLOOR_FACE)
        FAN_CheckConveyors(damp_loc.player_arena, &damp_loc.pos, &delta, FLOOR_FACE);
    if (DAMP_AXES.forward != 0.0) {
        if (!(axes & 4)) {
            next_damp_anim = 600;
            next_damp_animpri = 6;
            if (DAMP_AXES.forward < 0.0)
                DAMP_ANIM.direction = -1;
            else
                DAMP_ANIM.direction = 1;
            axes |= 4;
        }
        delta.x += DAMP_AXES.forward * DT * c;
        delta.y += DAMP_AXES.forward * DT * s;
    }
    if (DAMP_AXES.side != 0.0) {
        if (!(axes & 4)) {
            next_damp_anim = 500;
            next_damp_animpri = 5;
        }
        delta.x += DAMP_AXES.side * DT * s;
        delta.y -= DAMP_AXES.side * DT * c;
    }
    if (DAMP_AXES.turn != 0.0) {
        if (!(axes & 6)) {
            next_damp_anim = 400;
            next_damp_animpri = 4;
        }
        DAMP_MOVE.vpn -= DAMP_AXES.turn * DT;
        if (DAMP_MOVE.vpn >= 360.f) DAMP_MOVE.vpn -= 360;
        if (DAMP_MOVE.vpn < 0) DAMP_MOVE.vpn += 360;
    }
    x = damp_loc.pos.x;
    y = damp_loc.pos.y;
    push_damp(delta.x, delta.y, delta.z, .75f, NULL, NULL);
    if (next_damp_anim == 600 && damp_loc.pos.x == x && damp_loc.pos.y == y)
        next_damp_animpri = next_damp_anim = 0;
    DAMP_HandleSliding();
    DAMP_HandleJumping(&delta);
    DAMP_HandleLooking();
    if (moving_forward && DAMP_AIR.falling > 20.f) {
        if (DAMP_AIR.falling > 60.f) DAMP_AIR.falling = 60;
        DAMP_AIR.falling -= DT * 1.75;
        if (DAMP_AIR.falling < 20.f) DAMP_AIR.falling = 20;
    }
    if (control.itemuse) {
        if (damp_loc.interesting_bomb)
            activate_wmib();
        else if (player.npickups) {
            if (player.pickups[player.activepickup].type != 6 &&
                (!damp_loc.activepowerup ||
                 player.pickups[player.activepickup].type == 1 ||
                 player.pickups[player.activepickup].type == 8 ||
                 player.pickups[player.activepickup].type == 9)) {
                if (!DAMP_AIR.zvel && (DAMP_SCREEN.flags & 1)) {
                    next_damp_anim = 805;
                    next_damp_animpri = 8;
                } else if (DAMP_CAMERA.anim == 701 || DAMP_CAMERA.anim == 702 || DAMP_CAMERA.anim == 703) {
                    player.pickupsvisible = 60;
                    activate_pickup();
                }
            }
        }
    }
    if (control.sniper && DAMP_ANIM.priority < 8 && next_damp_animpri < 8 &&
        (!DAMP_AIR.gravity || (!DAMP_AIR.zvel && (DAMP_SCREEN.flags & 1) && !FAN_FaceIsConveyor(damp_loc.player_arena, FLOOR_FACE)))) {
        DAMP_AIR.firing = 0;
        damp_chaingunsound(0);
        DAMP_VIEW.sniper_mode = !DAMP_VIEW.sniper_mode;
        next_damp_anim = 803;
        next_damp_animpri = 8;
        DAMP_VIEW.sniper_ready = 0;
        STOP_MOTION();
    }
    if (control.fire && DAMP_ANIM.priority <= 7 && next_damp_animpri <= 7) {
        if (!DAMP_AIR.firing) {
            DAMP_AIR.firing = 1;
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
    } else if (DAMP_AIR.firing) {
        DAMP_AIR.firing = 0;
        damp_chaingunsound(0);
    }
}

void DAMP_LoseInertia(float *velocity, float friction)
{
    double previous = *velocity;
    float step = friction * g_timing.g_frame_dt_ticks;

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
    float fast_step = fast_friction * g_timing.g_frame_dt_ticks;
    float step;
    double previous;

    if (*velocity > threshold) {
        *velocity -= fast_step;
        if (*velocity < 0.0)
            *velocity = 0;
        return;
    }
    previous = *velocity;
    step = friction * g_timing.g_frame_dt_ticks;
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
    float step = acceleration * g_timing.g_frame_dt_ticks;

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

    lookok = (DAMP_ANIM.priority < 8 || DAMP_CAMERA.anim == 804) &&
        DAMP_AIR.zvel == 0 && (DAMP_SCREEN.flags & 1);

    if (lookok && control.lookup) {
        DAMP_AXES.pitch -= g_timing.g_frame_dt * 90.0f;
        up = -60.0f - damp_loc.player_arena->normalzang;
        if (DAMP_AXES.pitch < up)
            DAMP_AXES.pitch = up;
        next_damp_anim = 804;
        next_damp_animpri = 8;
    } else if (lookok && control.lookdown) {
        DAMP_AXES.pitch += g_timing.g_frame_dt * 90.0f;
        down = 90.0f - damp_loc.player_arena->normalzang;
        if (DAMP_AXES.pitch > down)
            DAMP_AXES.pitch = down;
        next_damp_anim = 804;
        next_damp_animpri = 8;
    } else {
        step = g_timing.g_frame_dt * 200.0f;
        if (DAMP_AXES.pitch < 0) {
            DAMP_AXES.pitch += step;
            if (DAMP_AXES.pitch > 0)
                DAMP_AXES.pitch = 0;
            next_damp_anim = 804;
            next_damp_animpri = 8;
        } else if (DAMP_AXES.pitch > 0) {
            DAMP_AXES.pitch -= step;
            if (DAMP_AXES.pitch < 0)
                DAMP_AXES.pitch = 0;
            next_damp_anim = 804;
            next_damp_animpri = 8;
        }
    }
}

void sliding_init(void)
{
    if (DAMP_SLIDE.active)
        return;
    if (DAMP_AIR.firing) {
        DAMP_AIR.firing = 0;
        damp_chaingunsound(0);
    }
    DAMP_SLIDE.active = 1;
    DAMP_SLIDE.limit = 50;
    DAMP_SLIDE.normal.y = 0;
    DAMP_SLIDE.normal.x = 0;
    DAMP_SLIDE.normal.z = 1.0f;
    DAMP_SLIDE.vy = 0;
    DAMP_SLIDE.vx = 0;
    DAMP_CAMERA.anim = 807;
    DAMP_ANIM.frame = 0;
}

void update_slide_speed(float slope, float side_slope)
{
    float friction_x, step_y, step_x, friction_y;
    double x = slope, y;

    step_x = slope * slope * SECONDS;

    if (x > 0.1) {
        DAMP_SLIDE.vx += step_x;
    } else if (x < -0.1) {
        DAMP_SLIDE.vx -= step_x;
    } else {
        friction_x = SECONDS * 2.0f;
        if (DAMP_SLIDE.vx > 0) {
            DAMP_SLIDE.vx -= friction_x;
            if (DAMP_SLIDE.vx < 0)
                DAMP_SLIDE.vx = 0;
        } else if (DAMP_SLIDE.vx < 0) {
            DAMP_SLIDE.vx += friction_x;
            if (DAMP_SLIDE.vx > 0)
                DAMP_SLIDE.vx = 0;
        }
    }

    y = side_slope;
    step_y = side_slope * side_slope * SECONDS;
    if (y > 0.01) {
        DAMP_SLIDE.vy += step_y;
    } else if (y < -0.01) {
        DAMP_SLIDE.vy -= step_y;
    } else {
        friction_y = SECONDS * 2.0f;
        if (DAMP_SLIDE.vy > 0) {
            DAMP_SLIDE.vy -= friction_y;
            if (DAMP_SLIDE.vy < 0)
                DAMP_SLIDE.vy = 0;
        } else if (DAMP_SLIDE.vy < 0) {
            DAMP_SLIDE.vy += friction_y;
            if (DAMP_SLIDE.vy > 0)
                DAMP_SLIDE.vy = 0;
        }
    }
}
void DAMP_HandleSliding(void)
{
    float angle, sinta, speed, costa;

    if (!DAMP_SLIDE.active) {
        if (slide_sample) SOUND_StopOne(slide_sample);
        if (brake_sample) SOUND_StopOne(brake_sample);
        slide_sample = brake_sample = NULL;
        return;
    }

    if (!slide_sample) slide_sample = SOUND_Lookup("BUTSLIDE");
    if (!brake_sample) brake_sample = SOUND_Lookup("BUTBRAKE");
    if ((DAMP_SLIDE.active < 0 && (DAMP_SLIDE.active += TICKS) >= 0) ||
        DAMP_AIR.falling > 20.f) {
        DAMP_ANIM.priority = DAMP_SLIDE.active = 0;
        DAMP_SLIDE.vx = DAMP_SLIDE.vy = 0;
        next_damp_anim = 700;
        next_damp_animpri = 7;
        return;
    }

    if (!STAND_PLANE)
        DAMP_AIR.falling += TICKS;
    else {
        DAMP_SLIDE.normal.x = STAND_PLANE->A * .2 + DAMP_SLIDE.normal.x * .8;
        DAMP_SLIDE.normal.y = STAND_PLANE->B * .2 + DAMP_SLIDE.normal.y * .8;
        DAMP_SLIDE.normal.z = STAND_PLANE->C * .5 + DAMP_SLIDE.normal.z * .5;
        slide_slope_x = DAMP_SLIDE.normal.x * 10;
        slide_slope_y = DAMP_SLIDE.normal.y * 10;
        DAMP_AIR.falling = 0;
        if (!slide_slope_x && !slide_slope_y && !DAMP_SLIDE.vx && !DAMP_SLIDE.vy) {
            DAMP_ANIM.priority = DAMP_SLIDE.active = 0;
            next_damp_anim = 901;
            next_damp_animpri = 9;
            DAMP_ANIM.last = 901;
            DAMP_ANIM.frame = COUNT(bang);
            return;
        }
    }

    update_slide_speed(slide_slope_x, slide_slope_y);
    slide_heading = atand2pos(DAMP_SLIDE.vy, DAMP_SLIDE.vx);
    if (fabs(DAMP_SLIDE.vx) + fabs(DAMP_SLIDE.vy) > .5)
        DAMP_MOVE.vpn = slide_heading;
    if (control.slide_rot_speed) {
        angle = control.slide_rot_speed * SECONDS;
        slide_heading += angle;
        DAMP_MOVE.vpn += angle;
    }
    sincosd(slide_heading, &sinta, &costa);
    speed = SLIDE_SPEED();
    if (speed > DAMP_SLIDE.limit) speed = DAMP_SLIDE.limit;

    {
        float step = control.slide_go_speed * SECONDS;
        next_damp_anim = 808;
        if (control.slide_go_speed > 0) {
            if (speed >= 15) {
                speed += step;
            }
            DAMP_SLIDE.limit += SECONDS * 10;
            if (DAMP_SLIDE.limit > 80.f) DAMP_SLIDE.limit = 80;
            next_damp_anim = 809;
        } else if (control.slide_go_speed < 0) {
            if (speed > 15) {
                speed += step;
                if (speed < 15.f) speed = 15;
            }
            DAMP_SLIDE.limit -= SECONDS * 25;
            if (DAMP_SLIDE.limit < 15.f) DAMP_SLIDE.limit = 15;
            next_damp_anim = 810;
        } else {
            if (DAMP_SLIDE.limit > 50.f) {
                DAMP_SLIDE.limit -= SECONDS * 20;
                if (DAMP_SLIDE.limit < 50.f) DAMP_SLIDE.limit = 50;
            } else if (DAMP_SLIDE.limit < 50.f) {
                DAMP_SLIDE.limit += SECONDS * 20;
                if (DAMP_SLIDE.limit > 50.f) DAMP_SLIDE.limit = 50;
            }
        }
    }

    if (DAMP_CAMERA.anim == 807) next_damp_anim = 807;
    next_damp_animpri = next_damp_anim / 100;
    DAMP_ANIM.priority = 0;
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
    if (speed > DAMP_SLIDE.limit) speed = DAMP_SLIDE.limit;
    DAMP_SLIDE.vx = costa * speed;
    DAMP_SLIDE.vy = sinta * speed;

    {
        float ypush, xpush, newspeed;
        xpush = DAMP_SLIDE.vx * SECONDS;
        ypush = DAMP_SLIDE.vy * SECONDS;
        {
            float movedx = damp_loc.pos.x;
            float movedy = damp_loc.pos.y;
            push_damp(xpush, ypush, 0, .75f, NULL, NULL);
            movedx = damp_loc.pos.x - movedx;
            movedy = damp_loc.pos.y - movedy;
            DAMP_AIR.zvel -= SECONDS * 128.0;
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
                DAMP_SLIDE.vx = costa * newspeed;
                DAMP_SLIDE.vy = sinta * newspeed;
            }
        }
    }

    {
        float cross, movex, facex, movey, facey, tilt, len;
        movex = movey = 0;
        len = SLIDE_SPEED();
        if (len > .01) {
            movex = DAMP_SLIDE.vx * (1.f / len);
            movey = DAMP_SLIDE.vy * (1.f / len);
        }
        facex = DAMP_SLIDE.normal.x;
        facey = DAMP_SLIDE.normal.y;
        cross = facex * movey - facey * movex;
        tilt = 90 - atand2pos(DAMP_SLIDE.normal.z, cross);
        VIEW.vup_ang = VIEW.vup_ang * .9 + tilt * .1;
        roll_set = 1;
    }
}

void DAMP_HandleJumping(Point3D *delta)
{
    Plane3D plane;
    float slope;
    if (DAMP_SLIDE.active) {
        DAMP_ApplyGravity();
        return;
    }
    if (DAMP_AIR.jumping && DAMP_CAMERA.anim != 702 && DAMP_CAMERA.anim != 703)
        DAMP_AIR.jumping = 0;
    if (DAMP_AIR.falling) {
        if ((DAMP_CAMERA.anim != 701 && DAMP_AIR.zvel > 0) || (!DAMP_AIR.zvel && (DAMP_SCREEN.flags & 1)))
            DAMP_AIR.falling = 0;
        else
            DAMP_AIR.falling += DT;
    } else if (DAMP_AIR.zvel < -16.0)
        DAMP_AIR.falling++;
    if (DAMP_AIR.jumping) {
        if (control.jump) {
            if (DAMP_AIR.hold > 0) {
                DAMP_AIR.hold -= TICKS;
                if (DAMP_AIR.hold < 0) DAMP_AIR.hold = 0;
            }
        } else {
            if (DAMP_AIR.hold > 0) {
                DAMP_AIR.zvel -= DAMP_AIR.hold * 20.0 * 0.16666666666666666;
                DAMP_AIR.hold = 0;
            }
            DAMP_AIR.jump_lock = 0;
        }
    } else if (DAMP_ANIM.priority < 7 && next_damp_animpri < 7 && !DAMP_AIR.zvel && (DAMP_SCREEN.flags & 1)) {
        if (DAMP_AIR.landing) {
            if (!control.jump) DAMP_AIR.landing = 0;
        } else if (control.jump) {
            if (DAMP_ANIM.forward) next_damp_anim = 703;
            else next_damp_anim = 702;
            next_damp_animpri = 7;
            DAMP_AIR.jumping = 1;
            DAMP_AIR.hold = 6;
            DAMP_AIR.zvel = 40;
            DAMP_AIR.landing = DAMP_AIR.jump_lock = 1;
        }
    }
    DAMP_AIR.chute = 0;
    if (DAMP_AIR.falling && !DAMP_SLIDE.active) {
        if (control.jump && !DAMP_SLIDE.wind) {
            if (DAMP_ANIM.priority == 7) DAMP_ANIM.priority = 0;
            next_damp_anim = 701;
            next_damp_animpri = 7;
            DAMP_AIR.chute = 1;
        } else {
            next_damp_anim = 700;
            next_damp_animpri = 7;
            if (!control.jump) {
                DAMP_AIR.jump_lock = 0;
                DAMP_AIR.landing = 1;
            }
        }
    }
    if (FLOOR_FACE && !DAMP_SLIDE.active && !DAMP_AIR.jumping && delta && !DAMP_AIR.falling) {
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
                if (DAMP_AIR.zvel > slope)
                    DAMP_AIR.zvel = slope;
            }
        }
    }
    DAMP_ApplyGravity();
    DAMP_CheckHang();
    DAMP_SLIDE.wind = 0;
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

    if (control.move_accel <= 0 || DAMP_AIR.zvel > -.25 || DAMP_AIR.hang ||
        DAMP_CAMERA.anim == 800 || DAMP_ANIM.priority > 8)
        return;
    sincosd(DAMP_MOVE.vpn, &s, &c);
    offset.z = 4.6041665f;
    from.z = DAMP_MOVE.lastloc.z + offset.z;
    to.z = damp_loc.pos.z + offset.z;
    for (i = 1; i < 4; i++) {
        offset.x = i * c;
        offset.y = i * s;
        from.x = DAMP_MOVE.lastloc.x + offset.x;
        from.y = DAMP_MOVE.lastloc.y + offset.y;
        to.x = damp_loc.pos.x + offset.x;
        to.y = damp_loc.pos.y + offset.y;
        node = intersect_floor_bsp(&from, &to, BSP_DATA(damp_loc.player_arena), &hit);
        if (node) {
            arena = damp_loc.player_arena;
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
    turn = yaw - DAMP_MOVE.vpn;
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
        if (cyl_bsp_coll(&low, &high, &radius, &hit, 0, BSP_DATA(damp_loc.player_arena), 0, NULL, NULL))
            return;
    }
    DAMP_AIR.hang = 2;
    DAMP_MOVE.vpn = yaw;
    damp_loc.pos.x = to.x - (double)c;
    damp_loc.pos.y = to.y - (double)s;
    damp_loc.pos.z = to.z - (double)offset.z;
    next_damp_anim = 800;
    next_damp_animpri = 8;
    DAMP_ANIM.priority = 0;
    DAMP_AIR.zvel = DAMP_AIR.falling = 0;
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

    if (!DAMP_AIR.gravity || DAMP_AIR.hang)
        return;
    landed = 0;
    if (DAMP_AIR.zvel > 0.0 && !DAMP_SLIDE.active) {
        dz = 0;
        for (i = 0; i < TICKS; i++) {
            if (DAMP_AIR.chute) {
                DAMP_AIR.zvel -= 64.0 / 3 / 30;
                if (DAMP_AIR.zvel < -8.0) {
                    DAMP_AIR.zvel += 256.0 / 30;
                    if (DAMP_AIR.zvel > -8.0) DAMP_AIR.zvel = -8;
                }
                dz += DAMP_AIR.zvel * (1.f/30);
            } else {
                DAMP_AIR.zvel -= 64.0 / 30;
                if (DAMP_AIR.zvel < -250.0) DAMP_AIR.zvel = -250;
                dz += DAMP_AIR.zvel * (1.f/30);
            }
        }
    } else {
        if (DAMP_AIR.chute) {
            DAMP_AIR.zvel -= SECONDS * (64.0 / 3);
            if (DAMP_AIR.zvel < -8.0) {
                DAMP_AIR.zvel += SECONDS * 256.0;
                if (DAMP_AIR.zvel > -8.0) DAMP_AIR.zvel = -8;
            }
        } else {
            DAMP_AIR.zvel -= SECONDS * 64.0;
            if (DAMP_AIR.zvel < -250.0) DAMP_AIR.zvel = -250;
        }
        dz = DAMP_AIR.zvel * SECONDS;
    }
    air.y = air.x = 0;
    air.z = DAMP_AIR.zvel;
    if (FAN_Check(damp_loc.player_arena, &damp_loc.pos, &air, 1) ||
        (damp_loc.arenashow && !damp_loc.mat_loading && FAN_Check(damp_loc.arenashow, &damp_loc.pos, &air, 1))) {
        DAMP_AIR.zvel = air.z;
        if (DAMP_ANIM.priority == 7) DAMP_ANIM.priority = 0;
        next_damp_anim = 701;
        next_damp_animpri = 7;
        DAMP_AIR.falling -= DT * 1.75;
        DAMP_AIR.chute = 1;
        if (DAMP_AIR.falling < 1.f) DAMP_AIR.falling = 1;
        dz = DAMP_AIR.zvel * SECONDS;
        SOUND_SpotEffectOne(traverse_sounds.fan_sample, 0);
    } else {
        if (DAMP_CAMERA.anim < 800 && !damp_loc.mount && DAMP_AIR.zvel > 40.0) {
            DAMP_AIR.zvel = 40;
            dz = 40 * SECONDS;
        }
        SOUND_StopOne(traverse_sounds.fan_sample);
    }
    before = damp_loc.pos;
    if (DAMP_AIR.zvel <= 0.0 && (DAMP_SCREEN.flags & 2) && damp_loc.pos.z + dz <= DAMP_SCREEN.platform_z) {
        dz = DAMP_SCREEN.platform_z + .05 - damp_loc.pos.z;
        landed = 1;
    }
    old_z = damp_loc.pos.z;
    DAMP_SCREEN.flags &= ~1;
    FLOOR_FACE = push_damp(0, 0, dz, .5f, NULL, &STAND_PLANE);
    if (FLOOR_FACE || landed) {
        if (!FLOOR_FACE) {
            damp_loc.platform_object = damp_loc.attachment;
            DAMP_PLATFORM.index = DAMP_AIR.contact;
            if (damp_loc.platform_object->flags & 0x800000)
                DAMP_PLATFORM.ledge = 1;
            else if (DAMP_PLATFORM.ledge) {
                sniper_forceout();
                DAMP_PLATFORM.ledge = 0;
            }
        }
        if (DAMP_SLIDE.active)
            DAMP_AIR.zvel = (damp_loc.pos.z - old_z) / SECONDS;
        else if (DAMP_AIR.zvel <= 0.0) {
            if (DAMP_AIR.zvel < -100.0 && !DAMP_SLIDE.wind) {
                if (!damp_loc.mount || !(CONTROL_STATE.flags & CONTROL_BOARD)) {
                    next_damp_anim = 806;
                    next_damp_animpri = 8;
                    DAMP_ANIM.priority = 0;
                    hurt_damp2(10, NULL);
                    DAMP_AXES.hurt = 0;
                }
                DAMP_AIR.zvel = DAMP_AIR.falling = 0;
            } else {
                Point3D diff;
                float tolerance;
                tolerance = SECONDS * .35;
                diff.x = before.x - damp_loc.pos.x;
                diff.y = before.y - damp_loc.pos.y;
                diff.z = before.z - damp_loc.pos.z;
                if (diff.y*diff.y + diff.x*diff.x + diff.z*diff.z < tolerance*tolerance)
                    damp_loc.pos = before;
                DAMP_AIR.zvel = 0;
            }
            DAMP_SCREEN.flags |= 1;
            if (!FLOOR_FACE) damp_loc.pos.z = DAMP_SCREEN.platform_z;
        } else {
            DAMP_AIR.zvel = 0;
            FLOOR_FACE = NULL;
            DAMP_SCREEN.flags &= ~1;
        }
    } else if (damp_loc.pos.z < before.z)
        DAMP_AIR.zvel = (damp_loc.pos.z - before.z) / SECONDS;
    if (damp_loc.player_arena->bounds[0].z - 50 >= damp_loc.pos.z) {
        player.health = 0;
        DAMP_AIR.zvel = 0;
        DAMP_SCREEN.flags |= 1;
    }
}

void hurt_damp(int damage, Point3D *hit)
{
    if (!player.health && !GAME_STATE.no_die)
        return;
    if (DAMP_SLIDE.immunity > 0 || DAMP_CAMERA.anim == 806 || DAMP_CAMERA.anim == 901 ||
        DAMP_CAMERA.anim == 1002 || damp_loc.delay == 1) {
        DAMP_AXES.hurt = 0;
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
        DAMP_FLASH.red += damage * 25;
        if (DAMP_FLASH.red > 180)
            DAMP_FLASH.red = 180;
        else if (DAMP_FLASH.red < 75)
            DAMP_FLASH.red = 75;
    }
    if (damp_loc.mount && (CONTROL_STATE.flags & 1)) {
        if (damp_loc.mount->hitpts < 65000)
            damp_loc.mount->hitpts -= damage;
        if (damp_loc.mount->hitpts <= 0)
            destroy_alien1(damp_loc.mount);
    } else {
        player.health -= damage;
        if (player.health < 0)
            player.health = 0;
        DAMP_AXES.hurt += damage;
    }
}

void hurt_kurt(int damage, float impact)
{
    if (!player.health && !GAME_STATE.no_die)
        return;
    if (DAMP_SLIDE.immunity > 0 || DAMP_CAMERA.anim == 806 || DAMP_CAMERA.anim == 901 ||
        DAMP_CAMERA.anim == 1002 || damp_loc.delay == 1) {
        DAMP_AXES.hurt = 0;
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
        DAMP_FLASH.red += damage * 25;
        if (DAMP_FLASH.red > 180)
            DAMP_FLASH.red = 180;
        else if (DAMP_FLASH.red < 75)
            DAMP_FLASH.red = 75;
    }
    if (damp_loc.mount && (CONTROL_STATE.flags & 1)) {
        if (damp_loc.mount->hitpts < 65000)
            damp_loc.mount->hitpts -= damage;
        if (damp_loc.mount->hitpts <= 0)
            destroy_alien1(damp_loc.mount);
    } else {
        player.health -= damage;
        if (player.health < 0)
            player.health = 0;
        DAMP_AXES.hurt += damage;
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
        DAMP_FLASH.red += damage * 25;
        if (DAMP_FLASH.red > 180)
            DAMP_FLASH.red = 180;
        else if (DAMP_FLASH.red < 75)
            DAMP_FLASH.red = 75;
    }
    player.health -= damage;
    if (player.health < 0)
        player.health = 0;
    DAMP_AXES.hurt += damage;
}

void DAMP_ControlAlertDroid(void)
{
    float c, s, drag, accel;
    Point3D delta;
    int axes = 0;

    if (FLOOR_FACE) {
        if (FLOOR_FACE->extra.flags & 4) {
            accel = .5f;
            drag = .1f;
        } else
            accel = drag = 1;
    } else
        drag = accel = .75f;
    sincosd(BOARD_HEADING, &s, &c);
    if (control.droid_turn_accel && !DAMP_AIR.turn_lock) {
        DAMP_AddToInertia(&DAMP_AXES.turn, control.droid_turn_accel, control.droid_turn_max);
        axes |= 8;
    }
    if (DAMP_AIR.turn_lock > 2)
        DAMP_AIR.turn_lock = 0;
    else if (DAMP_AIR.turn_lock == 1 && control.droid_turn_accel >= 0)
        DAMP_AIR.turn_lock = 0;
    else if (DAMP_AIR.turn_lock == 2 && control.droid_turn_accel <= 0)
        DAMP_AIR.turn_lock = 0;
    if (control.droid_move_accel) {
        DAMP_ANIM.forward = 1;
        DAMP_AddToInertia(&DAMP_AXES.forward, control.droid_move_accel * accel, control.droid_move_max);
        axes |= 1;
    }
    if (axes & 9) {
        if (!SOUND_GetPlay(traverse_sounds.droid_sound))
            SOUND_SetVolume(SOUND_SpotEffectOne(traverse_sounds.droid_sound, 0), 8192);
    } else
        SOUND_StopOne(traverse_sounds.droid_sound);
    if (!(axes & 1))
        DAMP_LoseInertia2(&DAMP_AXES.forward, drag * SLOW_DRAG * .75, drag * FAST_DRAG, 2.f/3);
    if (!(axes & 8))
        DAMP_LoseInertia2(&DAMP_AXES.turn, .4125f, 1.6f, 4);
    if (DAMP_AXES.forward != 0.0 || DAMP_AXES.turn != 0.0)
        TRANSFORM(damp_loc.mount).framespd = 30;
    else
        TRANSFORM(damp_loc.mount).framespd = 0;

    delta.x = delta.y = delta.z = 0;
    if (FLOOR_FACE)
        FAN_CheckConveyors(damp_loc.player_arena, &damp_loc.pos, &delta, FLOOR_FACE);
    if (DAMP_AXES.forward != 0.0) {
        delta.x += DAMP_AXES.forward * DT * c;
        delta.y += DAMP_AXES.forward * DT * s;
    }
    if (DAMP_AXES.turn != 0.0) {
        BOARD_HEADING -= DAMP_AXES.turn * DT;
        if (BOARD_HEADING >= 360.f) BOARD_HEADING -= 360;
        if (BOARD_HEADING < 0) BOARD_HEADING += 360;
    }
    push_damp(delta.x, delta.y, delta.z, .75f, NULL, NULL);
    if (DAMP_AIR.falling) {
        if (DAMP_AIR.zvel > 0 || (!DAMP_AIR.zvel && (DAMP_SCREEN.flags & 1)))
            DAMP_AIR.falling = 0;
        else
            DAMP_AIR.falling += DT;
    } else if (DAMP_AIR.zvel < -16.0)
        DAMP_AIR.falling++;
    DAMP_ApplyGravity();
    DAMP_HandleLooking();
    if (control.fire) {
        damp_loc.mount->flags |= 1;
        SOUND_SpotEffectOne(traverse_sounds.alarm_sample, 0);
        DAMP_SIGHT.alarm = 10;
    } else {
        DAMP_SIGHT.alarm = 0;
        damp_loc.mount->flags &= ~1;
    }
    MOTION(damp_loc.mount).vpn = BOARD_HEADING;
    MOTION(damp_loc.mount).pos = damp_loc.pos;
    next_damp_animpri = next_damp_anim = 0;
    DAMP_MOVE.vpn = TurnToAngle(BOARD_HEADING, DAMP_MOVE.vpn, SECONDS * 360.0);
}
/* UNRESOLVED: shape */
void DAMP_ControlSnowBoard(void)
{
    int ground = 0, can_steer = 1, axes = 0, contacts = 0;
    float s, c, dx, dy, start_x, start_y, step, pitch, slope, angle, turn, bank;
    float idx, distance, previous, scale, fine, last_fine;
    /* The PC path only writes this local on advance. Its other path is unresolved. */
    float heading = BOARD_HEADING;
    PathData *path;
    Plane3D *wall;
    Point3D delta, front, rear, probe, hit, point, origin;
    ssam *ski, *land, *carve;

    if (!player.health && !GAME_STATE.no_die)
        damp_loc.mount->flags &= ~CONTROLLED;
    ski = SOUND_Lookup("SKI");
    land = SOUND_Lookup("SKILAND");
    carve = SOUND_Lookup("SKITURN");
    next_damp_anim = 201;
    next_damp_animpri = 2;
    damp_loc.mount->vpnz -= fabs(BOARD_STEER) * .25;
    if (damp_loc.mount->flags & 0x4000000) can_steer = 0;
    if (CONTROL_STATE.flags & BOARD_GROUND) ground = 1;
    sincosd(BOARD_HEADING, &s, &c);

    if (can_steer && control.snow_turn_speed > 0) {
        DAMP_AIR.turn_lock += TICKS;
        if (BOARD_STEER > 0)
            BOARD_STEER = 0;
        else {
            float rate = control.snow_turn_speed;
            if (ground && DAMP_AIR.turn_lock < 15)
                rate = DAMP_AIR.turn_lock * control.snow_turn_speed * 2.0 * 0.03333333333333333;
            BOARD_STEER -= rate * DT;
            if (BOARD_STEER < -30.0) BOARD_STEER = -30;
        }
    } else if (can_steer && control.snow_turn_speed < 0) {
        DAMP_AIR.turn_lock += TICKS;
        if (BOARD_STEER < 0)
            BOARD_STEER = 0;
        else {
            float rate = control.snow_turn_speed;
            if (ground && DAMP_AIR.turn_lock < 15)
                rate = DAMP_AIR.turn_lock * control.snow_turn_speed * 2.0 * 0.03333333333333333;
            BOARD_STEER -= rate * DT;
            if (BOARD_STEER > 30.0) BOARD_STEER = 30;
        }
    } else {
        double steering = BOARD_STEER;
        DAMP_AIR.turn_lock = 0;
        if (steering < 0) {
            BOARD_STEER = steering + DT * 3.0;
            if (BOARD_STEER > 0) BOARD_STEER = 0;
        } else if (steering > 0) {
            BOARD_STEER = steering - DT * 3.0;
            if (BOARD_STEER < 0) BOARD_STEER = 0;
        }
    }
    if (ground) {
        double steering = BOARD_STEER;
        if (steering) {
            DAMP_AXES.side = steering * (-25.0 / 30) * DAMP_AXES.forward * (1.0 / 80);
            axes |= 2;
        }
        if (!can_steer) {
            if (DAMP_AXES.forward < 2.5) {
                DAMP_AXES.forward += DT * .05;
                if (DAMP_AXES.forward > 2.5) DAMP_AXES.forward = 2.5f;
            }
            axes |= 1;
        } else if (control.snow_move_speed > 0) {
            if (DAMP_AXES.forward < 2.5) {
                DAMP_AXES.forward += control.snow_move_speed * DT;
                if (DAMP_AXES.forward > 2.5) DAMP_AXES.forward = 2.5f;
            }
            axes |= 1;
        } else if (control.snow_move_speed < 0) {
            if (DAMP_AXES.forward > BOARD_MIN) {
                DAMP_AXES.forward += control.snow_move_speed * DT;
                if (DAMP_AXES.forward < BOARD_MIN) DAMP_AXES.forward = BOARD_MIN;
            }
            axes |= 1;
        } else if (DAMP_AXES.forward < 1.5) {
            DAMP_AXES.forward += DT * .05;
            if (DAMP_AXES.forward > 1.5) DAMP_AXES.forward = 1.5f;
        } else if (DAMP_AXES.forward > 1.5) {
            DAMP_AXES.forward -= DT * (1.0/360);
            if (DAMP_AXES.forward < 1.5) DAMP_AXES.forward = 1.5f;
        }
    }
    if (!(axes & 2) && !ground)
        DAMP_LoseInertia(&DAMP_AXES.side, 1.f/180);
    start_x = damp_loc.pos.x;
    start_y = damp_loc.pos.y;
    delta.x = delta.y = delta.z = 0;
    if (DAMP_AXES.forward) {
        delta.x = dx = DAMP_AXES.forward * DT * c;
        delta.y = dy = DAMP_AXES.forward * DT * s;
        push_damp(dx, dy, 0, .75f, NULL, &wall);
    }
    if (DAMP_AXES.side) {
        push_damp(DAMP_AXES.side * DT * s, -DAMP_AXES.side * DT * c, 0, .75f, NULL, &wall);
        delta.x += DAMP_AXES.side * DT * s;
        delta.y -= DAMP_AXES.side * DT * c;
    }
    if (FLOOR_FACE && !DAMP_AIR.jumping) {
        Plane3D plane = *STAND_PLANE;
        if (plane.C < 0) {
            plane.A = -plane.A;
            plane.B = -plane.B;
            plane.C = -plane.C;
            plane.D = -plane.D;
        }
        if (plane.C > .25) {
            slope = delta.y * plane.B + delta.x * plane.A;
            if (slope > 0) {
                slope /= -SECONDS;
                if (DAMP_AIR.zvel > slope) DAMP_AIR.zvel = slope;
            }
        }
    }
    DAMP_ApplyGravity();
    if (FLOOR_FACE) CONTROL_STATE.flags |= BOARD_GROUND;
    else CONTROL_STATE.flags &= ~BOARD_GROUND;

    /* Sample the ground under both ends of the board. */
    front.x = MOTION(damp_loc.mount).pos.x + TRANSFORM(damp_loc.mount).rmat[0] * 4.0;
    front.y = MOTION(damp_loc.mount).pos.y + TRANSFORM(damp_loc.mount).rmat[4] * 4.0;
    front.z = MOTION(damp_loc.mount).pos.z + TRANSFORM(damp_loc.mount).rmat[8] * 4.0 - .01;
    rear.x = MOTION(damp_loc.mount).pos.x - TRANSFORM(damp_loc.mount).rmat[0] * 4.0;
    rear.y = MOTION(damp_loc.mount).pos.y - TRANSFORM(damp_loc.mount).rmat[4] * 4.0;
    rear.z = MOTION(damp_loc.mount).pos.z - TRANSFORM(damp_loc.mount).rmat[8] * 4.0 - .01;
    probe = front;
    probe.z += 3.0;
    if (intersect_floor_bsp(&probe, &front, BSP_DATA(damp_loc.player_arena), &hit) ||
        (damp_loc.arenashow && !damp_loc.mat_loading && intersect_bsp(&probe, &front, BSP_DATA(damp_loc.arenashow), &hit))) {
        front = hit;
        contacts |= 1;
    }
    probe = rear;
    probe.z += 3.0;
    if (intersect_floor_bsp(&probe, &rear, BSP_DATA(damp_loc.player_arena), &hit) ||
        (damp_loc.arenashow && !damp_loc.mat_loading && intersect_bsp(&probe, &rear, BSP_DATA(damp_loc.arenashow), &hit))) {
        rear = hit;
        contacts |= 2;
    }
    if (contacts == 3) {
        probe.x = front.x - rear.x;
        probe.y = front.y - rear.y;
        probe.z = front.z - rear.z;
    } else if (contacts == 1) {
        probe.x = front.x - MOTION(damp_loc.mount).pos.x;
        probe.y = front.y - MOTION(damp_loc.mount).pos.y;
        probe.z = front.z - MOTION(damp_loc.mount).pos.z;
    } else if (contacts == 2) {
        probe.x = MOTION(damp_loc.mount).pos.x - rear.x;
        probe.y = MOTION(damp_loc.mount).pos.y - rear.y;
        probe.z = MOTION(damp_loc.mount).pos.z - rear.z;
    }
    if (contacts) {
        probe.x = sqrt(probe.y*probe.y + probe.x*probe.x);
        pitch = atand2pos(probe.z, probe.x);
        if (damp_loc.mount->vpnz > 45.0 && damp_loc.mount->vpnz < 180.0)
            pitch = 45;
        else if (damp_loc.mount->vpnz < 315.0 && damp_loc.mount->vpnz >= 180.0)
            pitch = 315;
        CONTROL_STATE.flags |= BOARD_GROUND;
        if (pitch > 180.0) pitch -= 360.0;
        if (damp_loc.mount->vpnz > 180.0) damp_loc.mount->vpnz -= 360.0;
        step = SECONDS * 90;
        if (damp_loc.mount->vpnz > pitch) {
            damp_loc.mount->vpnz -= step;
            if (damp_loc.mount->vpnz < pitch) damp_loc.mount->vpnz = pitch;
        } else {
            damp_loc.mount->vpnz += step;
            if (damp_loc.mount->vpnz > pitch) damp_loc.mount->vpnz = pitch;
        }
        if (damp_loc.mount->vpnz < 0.0) damp_loc.mount->vpnz += 360.0;
    }
    if (CONTROL_STATE.flags & BOARD_GROUND) {
        slope = sind(damp_loc.mount->vpnz);
        if (damp_loc.mount->vpnz < 0.0 || damp_loc.mount->vpnz > 180.0) {
            if (DAMP_AXES.forward < BOARD_MAX) {
                DAMP_AXES.forward -= slope * (2.0/30) * DT;
                if (DAMP_AXES.forward > BOARD_MAX) DAMP_AXES.forward = BOARD_MAX;
            }
        } else if (damp_loc.mount->vpnz > 0.0 && DAMP_AXES.forward > BOARD_MIN) {
            DAMP_AXES.forward -= slope * (2.0/30) * DT;
            if (DAMP_AXES.forward < BOARD_MIN) DAMP_AXES.forward = BOARD_MIN;
        }
    }
    if (can_steer && control.jump &&
        (!strmatch(damp_loc.player_arena->name, "CMEAT_1") || damp_loc.pos.y < 2131.f)) {
        if (ground && DAMP_AIR.landing <= 12) {
            DAMP_AIR.zvel = 28.5f;
            FLOOR_FACE = NULL;
            DAMP_AIR.landing = 50;
            DAMP_ANIM.frame = DAMP_ANIM.priority = 0;
            next_damp_anim = 801;
            next_damp_animpri = 8;
            damp_loc.pos.z++;
        }
        DAMP_AIR.landing += TICKS;
    } else
        DAMP_AIR.landing = 0;
    if (ground) {
        if (board_airtime >= 15) SOUND_SpotEffectOne(land, 1);
        board_airtime = 0;
        SOUND_SpotEffectOne(ski, 0);
        if (fabs(BOARD_STEER) > 22.5)
            SOUND_SpotEffectOne(carve, 0);
        else
            SOUND_StopOne(carve);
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

    /* Find the nearest point along the path in two passes. */
    path = damp_loc.mount->path;
    idx = PATH_STATE(damp_loc.mount).pathidx;
    if (path->keys[path->nkeys - 1].time > idx) {
        tpath_get_point(path, idx, &point);
        distance = DIST2_XY(point);
        do {
            previous = distance;
            idx += 1.0;
            tpath_get_point(path, idx, &point);
            distance = DIST2_XY(point);
        } while (distance < previous);
        idx -= 1.0;
        fine = previous;
        do {
            last_fine = fine;
            idx += .2;
            tpath_get_point(path, idx, &point);
            fine = DIST2_XY(point);
        } while (fine < last_fine);
        idx -= .2;
        if (idx != PATH_STATE(damp_loc.mount).pathidx) {
            tpath_get_point(path, PATH_STATE(damp_loc.mount).pathidx, &origin);
            PATH_STATE(damp_loc.mount).pathidx = idx;
            PATH_PAUSE(damp_loc.mount) = (short)idx;
            point.x -= origin.x;
            point.y -= origin.y;
            heading = atand2pos(point.y, point.x);
            if (DAMP_AXES.forward >= BOARD_MIN) {
                start_x -= damp_loc.pos.x;
                start_y -= damp_loc.pos.y;
                scale = 1.f / DT;
                start_x *= scale;
                start_y *= scale;
                if (start_x*start_x + start_y*start_y < .25) {
                    dx = origin.x - damp_loc.pos.x;
                    dy = origin.y - damp_loc.pos.y;
                    scale = 2.0 / sqrt(dx*dx + dy*dy);
                    push_damp(dx * scale, dy * scale, 0, .75f, NULL, NULL);
                }
            }
        }
    }
    if (ground) {
        angle = heading - BOARD_HEADING;
        if (angle < -180 || (angle >= 0 && angle < 180))
            turn = BOARD_TURN + BOARD_STEER * BOARD_TURN * 0.03333333333333333 * .75;
        else
            turn = BOARD_TURN - BOARD_STEER * BOARD_TURN * 0.03333333333333333 * .75;
    } else
        turn = .4f;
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
        if (VIEW.vup_ang < bank) VIEW.vup_ang = bank;
    } else if (VIEW.vup_ang < bank) {
        VIEW.vup_ang += SECONDS * 45.0;
        if (VIEW.vup_ang > bank) VIEW.vup_ang = bank;
    }
    if (damp_loc.touched_objects && !(damp_loc.touched_objects->flags & 0x40304000) &&
        damp_loc.touched_objects->hitpts > 0 && damp_loc.touched_objects->hitpts < 65000) {
        destroy_alien1(damp_loc.touched_objects);
        hurt_damp(5, &MOTION(damp_loc.touched_objects).pos);
    }
}

void DAMP_DrawBombTarget(void)
{
    char count[3];              /* Up to ten bombs and a terminator. */

    if (damp_loc.mount->flags & 0x04000000UL)
        return;
    draw_anim(300, 180, (char *)bomb_target + bomb_target->offset[0]);
    draw_anim((int)DAMP_AXES.forward, (int)DAMP_AXES.side,
                     (char *)scope_target_anim + scope_target_anim->offset[0]);
    sprintf(count, "%d", CONTROL_STATE.bombs);
    gf_text_bigleft(0, 472 - gf_text_bigwidth(count), 56, count);
}
void DAMP_ControlBomber(void)
{
    int axes = 0;

    DAMP_MOVE.vpn = MOTION(damp_loc.mount).vpn;
    damp_loc.pos = MOTION(damp_loc.mount).pos;
    eventPosition.z -= SECONDS * 25.0;
    if (eventPosition.z < 0.0) {
        damp_loc.mount->flags |= 16;
        eventPosition.z = 0;
    }
    if (!(damp_loc.mount->flags & 0x4000000)) {
        if (control.bomber_x_accel) {
            DAMP_AddToInertia(&DAMP_AXES.turn, control.bomber_x_accel, control.bomber_x_max);
            axes |= 4;
        }
        if (control.bomber_y_accel) {
            DAMP_AddToInertia(&DAMP_AXES.zoom_speed, control.bomber_y_accel, control.bomber_y_max);
            axes |= 8;
        }
        if (!axes && (mouse.mouse_dx || mouse.mouse_dy) && config.mouseon) {
            DAMP_AXES.forward += mouse.mouse_dx * (1.0/3);
            DAMP_AXES.side += mouse.mouse_dy * (1.0/3);
            DAMP_AXES.zoom_speed = DAMP_AXES.turn = 0;
        }
        if (!(axes & 4)) DAMP_LoseInertia(&DAMP_AXES.turn, 2.f/3);
        if (!(axes & 8)) DAMP_LoseInertia(&DAMP_AXES.zoom_speed, 2.f/3);
        DAMP_AXES.forward += DAMP_AXES.turn * DT;
        if (DAMP_AXES.forward < 128.f) DAMP_AXES.forward = 128;
        else if (DAMP_AXES.forward > 472.f) DAMP_AXES.forward = 472;
        DAMP_AXES.side += DAMP_AXES.zoom_speed * DT;
        if (DAMP_AXES.side < 64.f) DAMP_AXES.side = 64;
        else if (DAMP_AXES.side > 296.f) DAMP_AXES.side = 296;
        if (control.fire) {
            if (DAMP_SIGHT.ready == 999 && CONTROL_STATE.bombs > 0) {
                float time, x, y;
                Point3D origin, target, ray;
                int enemy;

                --CONTROL_STATE.bombs;
                origin = damp_loc.pos;
                origin.z -= 5.0;
                x = DAMP_AXES.forward - 300.0;
                y = DAMP_AXES.side - 180.0;
                ray.x = VIEW.norm_mat[0][0] * x + VIEW.norm_mat[0][1] * y;
                ray.y = VIEW.norm_mat[1][0] * x + VIEW.norm_mat[1][1] * y;
                ray.z = -600.f / VIEW.width;
                if (BULLET_TraceTarget(&damp_loc.pos, &ray, 1000, &target, NULL, NULL, 3, 48, 0))
                    time = sqrt((origin.z - target.z) * 2.0 / MOTION(damp_loc.mount).ginertia);
                else
                    time = 2.5f;
                ray.x = (target.x - origin.x) * (1.f / time);
                ray.y = (target.y - origin.y) * (1.f / time);
                ray.z = 0;
                enemy = find_named_enemy("XBN_BOMB");
                if (enemy >= 0) {
                    alien_data *bomb;
                    ssam *sample;

                    bomb = gen_alien(damp_loc.player_arena, origin.x, origin.y, origin.z, 1, enemy, NULL, 0);
                    bomb->pickup.ticks = 900;
                    MOTION(bomb).scale = 1;
                    bomb->pickup.kind = 129;
                    MOTION(bomb).ainertia = 0;
                    bomb->flags |= 0x818a6;
                    MOTION(bomb).vel = ray;
                    MOTION(bomb).vpn = DAMP_MOVE.vpn;
                    setup_alien_draw(bomb);
                    bomb->ambname = bomb_sound_name;
                    sample = SOUND_Lookup(bomb_sound_name);
                    if (sample)
                        bomb->ambient = SOUND_Start3DDup((s3d **)&bomb->ambient, sample, 0x2000e,
                                                     &MOTION(bomb).pos, &MOTION(bomb).pos,
                                                     NULL, 32767, 1, 50);
                }
            }
            DAMP_SIGHT.ready -= TICKS;
        } else
            DAMP_SIGHT.ready = 999;
        if (CONTROL_STATE.bombs < 10) {
            CONTROL_STATE.bomb_delay -= SECONDS;
            if (CONTROL_STATE.bomb_delay <= 0) {
                CONTROL_STATE.bomb_delay = 1;
                CONTROL_STATE.bombs++;
            }
        } else
            CONTROL_STATE.bomb_delay = 1;
    } else
        DAMP_AXES.zoom_speed = DAMP_AXES.pitch = 0;
    if (damp_loc.mount->hitpts != 10000) {
        hurt_damp2(10000 - damp_loc.mount->hitpts, NULL);
        damp_loc.mount->hitpts = 10000;
        if (player.health <= 0) {
            damp_loc.mount->hitpts = 0;
            destroy_alien1(damp_loc.mount);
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
