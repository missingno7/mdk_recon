/* Inferred path: main/muse5.c. */
#include "traverse.h"
#include "chunks.h"
#include "camera.h"
#include "alien_views.h"
#include "state.h"
#include "xform3d.h"
#include "drawtri.h"
#include "world.h"
#include "materials.h"
#include "3d_snd2.h"
#include "menu.h"
#include "video.h"
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include "glass.h"
#include "fields.h"

/* The DB labels at either end of the camera state correspond to
 * last_vpn and camera_alien in the console symbols. */
alien_data *cutscene_camera_end;
#define camera_alien cutscene_camera_end

#pragma pack(1)
typedef struct bsp_object {
    struct bsp_object *next;
    void (*func)(struct bsp_object *);
    float avgz;
    int flags;
    BoundBox bbox;
    void *id;
    int partflags;
} BspObject;
#pragma pack()



extern void sniper_forceout(void), damp_chaingunsound(int), airstrike_anim(int);
extern void finish_init(int show_flic);
extern float DISTANCE2(Point3D *a, Point3D *b);
extern void tcmd_alien(alien_data *), tpath_alien(alien_data *), toper_alien(alien_data *);
extern void tgrav_alien(alien_data *), tinertia_alien(alien_data *), animate_alien(alien_data *);
extern void MDK_UpdateGameTimer(void);
extern void CHUNK_ProcessChunkList(arena_struct *), FAN_HandleFans(arena_struct *);
extern void save_stereo_camera(void), restore_stereo_camera(void), set_eye(int), draw_hud(void);

#include "palette.h"
extern void move_video_view(long, long, long, long);

int camera_state, camera_smooth;

extern Point3D2D *DRAW_GetVertexSpace(int count);
extern void DRAW_ReleaseVertexSpace(void *, int);
extern void draw_damp(BspObject *), draw_alien(BspObject *), draw_blit_alien(BspObject *);
extern void CHUNK_DrawDebris(BspObject *);
extern void draw_bsp(Point3D *, struct BspNode *, Triangle *, void *, int, BspObject *);
extern void FatalError(const char *);

extern arena_struct *draw_arena_current;
extern badguy enemies[];

extern int damp_platobj, damp_controlalienflags;

extern Point3D2D projected_damp;
extern int damp_ix, damp_iy, damp_height, split_parts;
void muse_draw_arena(arena_struct *arena);

float cutscene_camera, last_zang, last_camdist;
Point3D last_pos;
#define last_vpn cutscene_camera

#include "win_api.h"

#define MUSE_PLANE_ACTION 71
#define MUSE_PLANE_COMMAND 51
#define CINEMATIC_ITEM_MASK 0x201000

extern void sky_draw(POINT *, const POINT *);
extern POINT sky_viewport;

void cinematic_init(void)
{
    sniper_forceout();
    if (damp_loc.firing) {
        damp_loc.firing = 0;
        damp_chaingunsound(0);
    }
}








void muse5_plane(alien_data *alien)
{
    airstrike_anim(1);
    if (damp_loc.fadedout) {
        strike_fade_in(8, menu_palette);
        damp_loc.fadedout = 0;
    }
    camera_alien = alien;
    damp_loc.pos = MOTION(alien).pos;
    damp_loc.vpn = MOTION(alien).vpn;
    MOTION(alien).pos.y += 4;
    last_camdist = 10;
    last_pos = damp_loc.pos;
    last_pos.x -= last_camdist;
    last_pos.z += 8;
    last_zang = 0;
    last_vpn = 90 - damp_loc.vpn;
    damp_loc.animlast = 100;
    damp_loc.anim = 100;
    damp_loc.animframe = 0;
    damp_loc.muse_action = MUSE_PLANE_ACTION;
}


void muse5_bones_free(void)
{
    alien_data *alien;
    for (alien = damp_loc.arena->alive_alien; alien; alien = alien->next)
        if (ALIEN_KIND(alien).alive && strmatch("XBN", alien->model->ename))
            break;
    if (alien) {
        cinematic_init();
        camera_alien = alien;
        damp_loc.muse_action = 52;
        camera_state = 0;
    }
}

/* Command 53 repeats this original end-of-sequence reset inline. */
void muse5_bones_free_end(void)
{
    damp_loc.muse_action = 0;
}


void muse5_gunta_die(void)
{
    alien_data *alien;
    float sinta, costa;
    for (alien = damp_loc.arena->alive_alien; alien; alien = alien->next)
        if (ALIEN_KIND(alien).alive && strmatch("XGUNTAM", alien->model->ename))
            break;
    if (alien) {
        cinematic_init();
        camera_alien = alien;
        damp_loc.muse_action = 61;
        camera_state = 11;
        last_camdist = 45;
        sincosd(MOTION(camera_alien).vpn, &sinta, &costa);
        last_pos.x = MOTION(camera_alien).pos.x + costa * last_camdist;
        last_pos.y = MOTION(camera_alien).pos.y + sinta * last_camdist;
        last_pos.z = MOTION(camera_alien).pos.z + 3;
        last_vpn = 90 - MOTION(camera_alien).vpn + 180;
        last_zang = -20;
    }
}


void dant10_dant_die(void)
{
    cinematic_init();
    damp_loc.muse_action = 93;
    camera_state = 12;
    last_pos.x = 1158;
    last_pos.y = 5006;
    last_pos.z = 315;
}


void gunt10_gunta_leave(void)
{
    cinematic_init();
    damp_loc.muse_action = 91;
    camera_state = 12;
    last_pos.x = -121;
    last_pos.y = 3347;
    last_pos.z = -350;
}

/* Command 81 repeats the original finish handoff inline. */
void muse5_do_flic(void)
{
    damp_loc.muse_action = 81;
    finish_init(1);
}


void muse5_command(alien_data *alien, int command)
{
    if (command == MUSE_PLANE_COMMAND) muse5_plane(alien);
    else if (command == 52) muse5_bones_free();
    else if (command == 53) damp_loc.muse_action = 0;
    else if (command == 54) return;
    else if (command == 55) camera_state = 2;
    else if (command == 61) muse5_gunta_die();
    else if (command == 81) {
        damp_loc.muse_action = 81;
        finish_init(1);
    } else if (command == 91) {
        camera_alien = alien;
        gunt10_gunta_leave();
    } else if (command == 93) {
        camera_alien = alien;
        dant10_dant_die();
    } else if (command == 92) damp_loc.muse_action = 0;
}


#define CROSS(r,a,b) { \
    (r).x = (a).y * (b).z - (a).z * (b).y; \
    (r).y = (a).z * (b).x - (a).x * (b).z; \
    (r).z = (a).x * (b).y - (a).y * (b).x; \
}
#define DOT(a,b) ((a).x * (b).x + (a).y * (b).y + (a).z * (b).z)
#define ROW(m,a,s) { \
    (m)[0] = (a).x * (s); (m)[1] = (a).y * (s); (m)[2] = (a).z * (s); \
    (m)[3] = -DOT(a,VIEW.vrp) * (s); \
}


void muse_calc_camera(void)
{
    float costa, sinta, cosza, sinza;
    float newzang, xdiff, ydiff, zdiff, xydiff;
    float umag, vmag, nmag, newvpn, newcamdist;
    Point3D u, v, n, pos;

    /* The event handlers select states 0, 1, 2, 11 and 12. */
    if (camera_state == 0) {
        pos.x = 423;
        pos.y = 85;
        pos.z = MOTION(camera_alien).pos.z - 25;
        if (pos.z < -2260) pos.z = -2260;
        xdiff = MOTION(camera_alien).pos.x - pos.x;
        ydiff = MOTION(camera_alien).pos.y - pos.y;
        newvpn = 90 - atand2pos(ydiff, xdiff);
        zdiff = MOTION(camera_alien).pos.z + 3 - pos.z;
        xydiff = DISTANCE2(&pos, &MOTION(camera_alien).pos);
        newzang = -atand2pos(zdiff, xydiff);
        if (newzang < -180) newzang += 360;
        newcamdist = xydiff;
        if (xydiff >= 12) camera_state = 1;
        camera_smooth = 1800;
    } else if (camera_state < 11) {
        int distance = camera_state == 1 ? 12 : 25;
        newcamdist = 0.9 * last_camdist + 0.1 * distance;
        sincosd(MOTION(camera_alien).vpn + 150, &sinta, &costa);
        pos.x = MOTION(camera_alien).pos.x + costa * newcamdist;
        pos.y = MOTION(camera_alien).pos.y + sinta * newcamdist;
        if (camera_state == 2) {
            pos.z = last_pos.z + g_timing.dt_ticks;
            if (pos.z > -2246) pos.z = -2246;
        } else pos.z = -2258;
        if (camera_smooth > 0) {
            pos.x = last_pos.x * 0.8 + pos.x * 0.2;
            pos.y = last_pos.y * 0.8 + pos.y * 0.2;
            pos.z = last_pos.z * 0.8 + pos.z * 0.2;
        }
        {
            Point3D *target = &MOTION(camera_alien).pos;
            zdiff = target->z + 3 - pos.z;
            xydiff = DISTANCE2(&pos, target);
        }
        newzang = -atand2pos(zdiff, xydiff);
        if (newzang < -180) newzang += 360;
        newvpn = 90 - MOTION(camera_alien).vpn + 30;
        if (camera_smooth > 0) {
            newzang = last_zang * 0.8 + newzang * 0.2;
            newvpn = last_vpn * 0.8 + newvpn * 0.2;
            camera_smooth -= g_timing.ticks;
        } else {
            /* The original keeps different weights for old pitch and old yaw. */
            newzang = last_zang * 0.3 + newzang * 0.7;
            newvpn = newvpn * 0.3 + last_vpn * 0.7;
        }
    } else if (camera_state == 11) {
        newcamdist = last_camdist;
        newzang = last_zang;
        newvpn = last_vpn;
        pos = last_pos;
    } else if (camera_state == 12) {
        pos = last_pos;
        xdiff = MOTION(camera_alien).pos.x - pos.x;
        ydiff = MOTION(camera_alien).pos.y - pos.y;
        newvpn = 90 - atand2pos(ydiff, xdiff);
        zdiff = MOTION(camera_alien).pos.z + 3 - pos.z;
        xydiff = DISTANCE2(&pos, &MOTION(camera_alien).pos);
        newzang = -atand2pos(zdiff, xydiff);
        if (newzang < -180) newzang += 360;
        newcamdist = xydiff;
        camera_smooth = 1800;
    }
    last_camdist = newcamdist;
    last_zang = newzang;
    last_vpn = newvpn;
    VIEW.vpn_ang = newvpn;
    sincosd(newvpn, &sinta, &costa);
    sincosd(last_zang, &sinza, &cosza);
    VIEW.vpn.x = -sinta * cosza;
    VIEW.vpn.y = -costa * cosza;
    VIEW.vpn.z = sinza;
    VIEW.vrp = pos;
    if (FIELD(cutscene) != 93) last_pos = pos;
    VIEW.vup.x = sinta * sinza;
    VIEW.vup.y = costa * sinza;
    VIEW.vup.z = cosza;

    if (FIELD(scope_view)) {
        camera.scale[0] = 1.0 / (FIELD(zoom) * 0.5f);
        camera.scale[1] = 1.0 / (FIELD(zoom) * 280 * (1.0f / 384) * 0.5);
    } else {
        camera.scale[0] = 1.0 / (FIELD(zoom) * 0.5f);
        camera.scale[1] = 1.0 / (FIELD(zoom) * 360 * (1.0f / 600) * 0.5);
    }
    camera.scale[2] = -1;
    CROSS(u, VIEW.vup, VIEW.vpn);
    n = VIEW.vpn;
    CROSS(v, n, u);
    ROW(VIEW.orth_mat[0], u, camera.scale[0]);
    v.x = -v.x;
    v.y = -v.y;
    v.z = -v.z;
    ROW(VIEW.orth_mat[1], v, camera.scale[1]);
    ROW(VIEW.orth_mat[2], n, camera.scale[2]);
    umag = (float)sqrt(DOT(u,u));
    vmag = (float)sqrt(DOT(v,v));
    nmag = (float)sqrt(DOT(n,n));
    ROW(VIEW.norm_mat[0], u, umag);
    ROW(VIEW.norm_mat[1], v, vmag);
    ROW(VIEW.norm_mat[2], n, nmag);
    VIEW.defwidth = 2.4;
    VIEW.size[0] = 600;
    VIEW.size[1] = 360;
    VIEW.topleft[0] = VIEW.topleft[1] = 0;
    VIEW.centre[0] = 300;
    VIEW.centre[1] = 180;
}

void muse_move_alien(alien_data *alien)
{
    if (alien->cmdptr) tcmd_alien(alien);
    if (!ALIEN_KIND(alien).alive) return;
    if (alien->path) tpath_alien(alien);
    toper_alien(alien);
    if (!ALIEN_KIND(alien).alive) return;
    tgrav_alien(alien);
    tinertia_alien(alien);
    if (!ALIEN_KIND(alien).alive) return;
    animate_alien(alien);
    if (!ALIEN_KIND(alien).alive) return;
    CONTACT(alien).lastpos = MOTION(alien).pos;
}


#define NAMED(model_name) strmatch(model_name, alien->model->ename)

void muse_action(void)
{
    alien_data *alien, *next;
    int i, x, y;

    MDK_UpdateGameTimer();
    if (damp_loc.muse_action == 81) return;
    if (damp_loc.muse_action >= 61) {
        for (alien = damp_loc.arena->alive_alien; alien; alien = next) {
            next = alien->next;
            if (!ALIEN_KIND(alien).alive) continue;
            if (damp_loc.muse_action != 91 && (alien->flags & CINEMATIC_ITEM_MASK)) continue;
            muse_move_alien(alien);
        }
    } else {
        for (alien = damp_loc.arena->alive_alien; alien; alien = next) {
            next = alien->next;
            /* The original moves BOLT and BIGBOLT here but omits both from the draw list. Preserve the
             * two lists. */
            if (ALIEN_KIND(alien).alive && (NAMED("XM5_FLAP") || NAMED("XBN") ||
                NAMED("BOLT") || NAMED("BIGBOLT") || NAMED("SW_SBONE") || NAMED("SW_SEAL")))
                muse_move_alien(alien);
        }
    }

    muse_calc_camera();
    GAME_STATE.camera_noroll = VIEW.vup_ang + VIEW.vup_off == 0;
    xform_set_scr(0);
    CHUNK_ProcessChunkList(damp_loc.arena);
    FAN_HandleFans(damp_loc.arena);
    for (i = 0; i < 2; i++) {
        if (GAME_STATE.stereo) {
            if (i == 0) {
                save_stereo_camera();
                set_eye(-1);
            } else {
                restore_stereo_camera();
                set_eye(1);
            }
        } else if (i == 1) break;
        if (GAME_STATE.drawscreen) sky_draw(0, &sky_viewport);
        muse_draw_arena(damp_loc.arena);
        draw_hud();
    }

    SOUND_Process(VIEW.norm_mat[0]);
    /* Compute the offset before the palette update, then sample shake again. */
    if (damp_loc.shakesize != 0.0) {
        if (damp_loc.shakesize > 1.0) {
            x = 20 + (rand() - 16384) * damp_loc.shakesize * 0.0001f;
            y = 60 + (rand() - 16384) * damp_loc.shakesize * 0.0001f;
            if (x < 1) x = 1;
            else if (x > 39) x = 39;
            if (y < 1) y = 1;
            else if (y > 119) y = 119;
        } else {
            x = 20;
            y = 60;
        }
    }
    if (GAME_STATE.drawscreen) {
        if (damp_loc.flashlut != damp_loc.flashlutlast || damp_loc.hurtlut != damp_loc.hurtlutlast) {
            set_palette_effect(damp_loc.flashlut, damp_loc.hurtlut);
            damp_loc.flashlutlast = damp_loc.flashlut;
            damp_loc.hurtlutlast = damp_loc.hurtlut;
        } else palette_effect.rgbReserved = 0;
        flush_palette();
    }
    if (damp_loc.shakesize == 0.0) end_frame();
    else {
        if (damp_loc.sniper && damp_loc.snipergo) {
            damp_loc.sshakex = x - 20;
            damp_loc.sshakey = y - 60;
            end_frame();
        } else if (GAME_STATE.double_buffer) {
            move_video_view(x, y, damp_loc.shake_lx[1], damp_loc.shake_ly[1]);
        } else {
            move_video_view(x, y, damp_loc.shake_lx[0], damp_loc.shake_ly[0]);
        }
        damp_loc.shakesize -= g_timing.dt_ticks * 0.25;
        if (damp_loc.shakesize < 0.25) damp_loc.shakesize = 0.25;
        if (damp_loc.shake_lx[0] == damp_loc.shake_lx[1] && damp_loc.shake_ly[0] == damp_loc.shake_ly[1] &&
            damp_loc.shake_lx[0] == x && damp_loc.shake_ly[0] == y && damp_loc.shake_lx[0] == 20 && damp_loc.shake_ly[0] == 60 &&
            damp_loc.shakesize < 3.0) damp_loc.shakesize = 0;
        damp_loc.shake_lx[1] = damp_loc.shake_lx[0];
        damp_loc.shake_ly[1] = damp_loc.shake_ly[0];
        damp_loc.shake_lx[0] = x;
        damp_loc.shake_ly[0] = y;
    }
    if (damp_loc.flashlut) {
        damp_loc.flashlut -= g_timing.ticks * 4;
        if (damp_loc.flashlut < 0) damp_loc.flashlut = 0;
    }
    if (damp_loc.hurtlut && damp_loc.anim != 1002) {
        damp_loc.hurtlut -= g_timing.ticks * 4;
        if (damp_loc.hurtlut < 0) damp_loc.hurtlut = 0;
    }
    damp_loc.gametimer++;
    timer_frame();
}

#define MAX_OBJECTS 192
#define ADVANCE_OBJECT() { \
    if (count < MAX_OBJECTS - 1) count++; \
    else if (debug_enabled) FatalError("Overflowed MaxObjects in draw_arena"); \
}

/* 00478be8 */
void muse_draw_arena(arena_struct *arena)
{
    int i, count;
    alien_data *alien;
    badguy *enemy;
    BspObject objects[MAX_OBJECTS];
    chunk *c;
    Point3D pos;
    Point3D2D projected;

    if (!(arena->tfvertbase = DRAW_GetVertexSpace(arena->nverts))) return;
    begin_scene();
    begin_batch(&main_batch);
    for (i = 0; i < arena->nverts; i++)
        project_point(VIEW.orth_mat[0], &arena->verts[i], &((Point3D2D *)arena->tfvertbase)[i]);
    materials.matdefindx = arena->matlkup;
    memset(objects, 0, sizeof(objects));
    count = 0;
    if (damp_loc.muse_action == 71 || damp_loc.muse_action == 81) {
        objects[count].id = NULL;
        objects[count].bbox = damp_loc.bbox;
        objects[count].flags = 1;
        objects[count].func = draw_damp;
        project_point(VIEW.orth_mat[0], &damp_loc.pos, &damp_loc.tloc);
        damp_loc.cursor_x = damp_loc.tloc.sx;
        damp_loc.cursor_y = damp_loc.tloc.sy;
        objects[count].avgz = damp_loc.tloc.z;
        pos = damp_loc.pos;
        count++;
        pos.z += 1;
        project_point(VIEW.orth_mat[0], &pos, &projected);
        damp_loc.sprite_scale = projected.sy - damp_loc.cursor_y;
    }
    for (alien = arena->alive_alien; alien; alien = alien->next) {
        if (!(*(AlienKind *)&alien->type).alive) continue;
        if (damp_loc.muse_action >= 61) {
            if (alien->flags & CINEMATIC_ITEM_MASK) continue;
        } else {
            if (!(strmatch("XM5_FLAP", alien->model->ename) || strmatch("XBN", alien->model->ename) ||
                  strmatch("SW_SBONE", alien->model->ename) || strmatch("SW_SEAL", alien->model->ename))) continue;
        }
        if (alien->flags & 16) {
            setup_alien_draw(alien);
            continue;
        }
        enemy = alien->model;
        objects[count].id = alien;
        objects[count].func = draw_alien;
        if ((*(AlienKind *)&alien->type).atype == 0xffff) {
            objects[count].flags = 1;
            objects[count].func = draw_blit_alien;
        }
        if (!setup_alien_draw(alien)) continue;
        objects[count].bbox = (*(AlienContact *)alien->collision).bbox;
        objects[count].partflags = 0;
        if (GAME_STATE.bsp_split_aliens && !(alien->flags & 0x8000))
            /* The part mask uses the PC's arithmetic right shift of signed minus one. */
            objects[count].partflags = ~(*(unsigned long *)(alien->lines + 8)) & (-1 >> (32 - enemy->numobjs));
        if (enemy == enemies) {
            objects[count].partflags = 0;
            objects[count].flags = 1;
        }
        if (alien == damp_loc.controlalien && (damp_loc.draw_flags & 0x20000))
            objects[count].flags |= 8;
        objects[count].avgz = ((*(ScreenBounds *)alien->bounds).minz + (*(ScreenBounds *)alien->bounds).maxz) * 0.5f;
        /* When only some parts support the player, draw them separately. */
        if (alien == damp_loc.alienplat) {
            if ((objects[count].partflags & damp_loc.platform_mask) && !(objects[count].flags & 8)) {
                if ((objects[count].partflags & damp_loc.platform_mask) != objects[count].partflags &&
                    count < MAX_OBJECTS - 2) {
                    objects[count+1] = objects[count];
                    objects[count+1].partflags &= damp_loc.platform_mask;
                    objects[count+1].flags |= 8;
                    objects[count].partflags &= ~damp_loc.platform_mask;
                    count++;
                } else objects[count].flags |= 8;
            } else objects[count].flags |= 8;
        }
        if (count < MAX_OBJECTS - 1) count++;
        else if (GAME_STATE.debug_enabled) FatalError("Overflowed MaxObjects in draw_arena");
    }
    for (c = arena->chunk.next; c != (chunk *)&arena->chunk; c = c->next) {
        objects[count].id = c;
        objects[count].func = c->drawme;
        if (c->drawme != CHUNK_DrawDebris) objects[count].flags = 1;
        objects[count].bbox.min.x = c->mat[3] + c->bbox.min.x;
        objects[count].bbox.min.y = c->mat[7] + c->bbox.min.y;
        objects[count].bbox.min.z = c->mat[11] + c->bbox.min.z;
        objects[count].bbox.max.x = c->mat[3] + c->bbox.max.x;
        objects[count].bbox.max.y = c->mat[7] + c->bbox.max.y;
        objects[count].bbox.max.z = c->mat[11] + c->bbox.max.z;
        objects[count].avgz = c->mat[3] * VIEW.orth_mat[2][0] + c->mat[7] * VIEW.orth_mat[2][1] +
                              c->mat[11] * VIEW.orth_mat[2][2] + VIEW.orth_mat[2][3];
        if (count < MAX_OBJECTS - 1) count++;
        else if (GAME_STATE.debug_enabled) FatalError("Overflowed MaxObjects in draw_arena");
    }
    draw_arena_current = arena;
    draw_bsp(&VIEW.vrp, arena->nodes, arena->tris, arena->tfvertbase, count, objects);
    DRAW_ReleaseVertexSpace(arena->tfvertbase, arena->nverts);
    end_batch(&main_batch);
    end_scene();
}
