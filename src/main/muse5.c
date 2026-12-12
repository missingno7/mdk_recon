/* Inferred path: main/muse5.c. */
#include "traverse.h"
#include "chunks.h"
#include "camera.h"
#include "alien_views.h"
#include "xform3d.h"
#include "drawtri.h"
#include "world.h"
#include "materials.h"
#include "3d_snd2.h"
#include "menu.h"
#include <stdlib.h>
#include <math.h>
#include <string.h>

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

extern int damp_firing, cutscene, damp_anim, damp_animlast, damp_animframe;
extern int scope_view, sniper_mode, damp_snipergo, camera_noroll, drawscreen;
extern int white_flash, red_flash, last_white_flash, last_red_flash;
extern float damp_vpn, camera_shake;
extern int faded;
extern void sniper_forceout(void), damp_chaingunsound(int), airstrike_anim(int);
extern void start_finish(int);
extern float dist2d(Point3D *, Point3D *);
extern void tcmd_alien(alien_data *), tpath_alien(alien_data *), toper_alien(alien_data *);
extern void tgrav_alien(alien_data *), tinertia_alien(alien_data *), animate_alien(alien_data *);
extern void MDK_UpdateGameTimer(void);
extern void CHUNK_ProcessChunkList(arena_struct *), FAN_HandleFans(arena_struct *);
extern void save_stereo_camera(void), restore_stereo_camera(void), set_eye(int), sky_draw(int, int *), draw_hud(void);
extern int stereo, double_buffered, damp_gametimer;
extern int sky_viewport[];
extern byte palette_changed;
#include "palette.h"
extern void shake_screen(int, int, int, int);
extern int damp_shake_lx[2], damp_shake_ly[2];
extern float damp_sshakex, damp_sshakey;

int camera_state, camera_smooth;

extern Point3D2D *DRAW_GetVertexSpace(int);
extern void DRAW_FreeVertexSpace(void *, int);
extern void draw_damp(BspObject *), draw_alien(BspObject *), draw_sprite(BspObject *);
extern void CHUNK_DrawDebris(BspObject *);
extern void draw_bsp(Point3D *, struct BspNode *, Triangle *, void *, int, BspObject *);
extern void FatalError(const char *);
extern float viewMatrix[12];
extern arena_struct *drawArena;
extern badguy enemies[];
extern alien_data *platform_object, *damp_controlalien;
extern int damp_platobj, damp_controlalienflags;
extern BoundBox player_bounds;
extern Point3D2D projected_damp;
extern int damp_ix, damp_iy, damp_height, split_parts;
void muse_draw_arena(arena_struct *);

float cutscene_camera, last_zang, last_camdist;
Point3D last_pos;
#define last_vpn cutscene_camera

void cinematic_init(void)
{
    sniper_forceout();
    if (damp_firing) {
        damp_firing = 0;
        damp_chaingunsound(0);
    }
}

/* UNRESOLVED: relocation sites differ */
void muse5_plane(alien_data *alien)
{
    airstrike_anim(1);
    if (faded) {
        strike_fade_in(8, menu_palette);
        faded = 0;
    }
    damp_loc.pos = MOTION(alien).pos;
    damp_vpn = MOTION(alien).vpn;
    MOTION(alien).pos.y += 4;
    damp_animlast = 100;
    damp_anim = 100;
    camera_alien = alien;
    cutscene = 71;
    last_camdist = 10;
    last_pos = damp_loc.pos;
    last_pos.x -= 10;
    last_pos.z += 8;
    last_vpn = 90 - damp_vpn;
    last_zang = 0;
    damp_animframe = 0;
}

/* UNRESOLVED: unplaced camera data or constant pool */
void muse5_bones_free(void)
{
    alien_data *alien;
    for (alien = damp_arena->alive_alien; alien; alien = alien->next)
        if (ALIEN_KIND(alien).alive && strmatch("XBN", alien->model->ename))
            break;
    if (alien) {
        cinematic_init();
        camera_alien = alien;
        cutscene = 52;
        camera_state = 0;
    }
}

void muse5_bones_free_end(void)
{
    cutscene = 0;
}

/* UNRESOLVED: unplaced camera data or constant pool */
void muse5_gunta_die(void)
{
    alien_data *alien;
    float sinta, costa;
    for (alien = damp_arena->alive_alien; alien; alien = alien->next)
        if (ALIEN_KIND(alien).alive && strmatch("XGUNTAM", alien->model->ename))
            break;
    if (alien) {
        cinematic_init();
        camera_alien = alien;
        cutscene = 61;
        camera_state = 11;
        last_camdist = 45;
        sincos_deg(MOTION(camera_alien).vpn, &sinta, &costa);
        last_pos.x = MOTION(camera_alien).pos.x + costa * last_camdist;
        last_pos.y = MOTION(camera_alien).pos.y + sinta * last_camdist;
        last_pos.z = MOTION(camera_alien).pos.z + 3;
        last_vpn = 90 - MOTION(camera_alien).vpn + 180;
        last_zang = -20;
    }
}

/* UNRESOLVED: unplaced camera data or constant pool */
void dant10_dant_die(void)
{
    cinematic_init();
    cutscene = 93;
    camera_state = 12;
    last_pos.x = 1158;
    last_pos.y = 5006;
    last_pos.z = 315;
}

/* UNRESOLVED: unplaced camera data or constant pool */
void gunt10_gunta_leave(void)
{
    cinematic_init();
    cutscene = 91;
    camera_state = 12;
    last_pos.x = -121;
    last_pos.y = 3347;
    last_pos.z = -350;
}

void muse5_do_flic(void)
{
    cutscene = 81;
    start_finish(1);
}

/* UNRESOLVED: unplaced camera data or constant pool */
void muse5_command(alien_data *alien, int command)
{
    if (command == 51) muse5_plane(alien);
    else if (command == 52) muse5_bones_free();
    else if (command == 53) cutscene = 0;
    else if (command == 54) return;
    else if (command == 55) camera_state = 2;
    else if (command == 61) muse5_gunta_die();
    else if (command == 81) {
        cutscene = 81;
        start_finish(1);
    } else if (command == 91) {
        camera_alien = alien;
        gunt10_gunta_leave();
    } else if (command == 93) {
        camera_alien = alien;
        dant10_dant_die();
    } else if (command == 92) cutscene = 0;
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

/* UNRESOLVED: unplaced camera data or constant pool */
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
        newvpn = 90 - atan2_deg(ydiff, xdiff);
        zdiff = MOTION(camera_alien).pos.z + 3 - pos.z;
        xydiff = dist2d(&pos, &MOTION(camera_alien).pos);
        newzang = -atan2_deg(zdiff, xydiff);
        if (newzang < -180) newzang += 360;
        newcamdist = xydiff;
        if (xydiff >= 12) camera_state = 1;
        camera_smooth = 1800;
    } else if (camera_state < 11) {
        int distance = camera_state == 1 ? 12 : 25;
        newcamdist = 0.9 * last_camdist + 0.1 * distance;
        sincos_deg(MOTION(camera_alien).vpn + 150, &sinta, &costa);
        pos.x = MOTION(camera_alien).pos.x + costa * newcamdist;
        pos.y = MOTION(camera_alien).pos.y + sinta * newcamdist;
        if (camera_state == 2) {
            pos.z = last_pos.z + g_timing.g_frame_dt_ticks;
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
            xydiff = dist2d(&pos, target);
        }
        newzang = -atan2_deg(zdiff, xydiff);
        if (newzang < -180) newzang += 360;
        newvpn = 90 - MOTION(camera_alien).vpn + 30;
        if (camera_smooth > 0) {
            newzang = last_zang * 0.8 + newzang * 0.2;
            newvpn = last_vpn * 0.8 + newvpn * 0.2;
            camera_smooth -= g_timing.g_frame_ticks;
        } else {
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
        newvpn = 90 - atan2_deg(ydiff, xdiff);
        zdiff = MOTION(camera_alien).pos.z + 3 - pos.z;
        xydiff = dist2d(&pos, &MOTION(camera_alien).pos);
        newzang = -atan2_deg(zdiff, xydiff);
        if (newzang < -180) newzang += 360;
        newcamdist = xydiff;
        camera_smooth = 1800;
    }
    last_camdist = newcamdist;
    last_zang = newzang;
    last_vpn = newvpn;
    VIEW.vpn_ang = newvpn;
    sincos_deg(newvpn, &sinta, &costa);
    sincos_deg(last_zang, &sinza, &cosza);
    VIEW.vpn.x = -sinta * cosza;
    VIEW.vpn.y = -costa * cosza;
    VIEW.vpn.z = sinza;
    VIEW.vrp = pos;
    if (cutscene != 93) last_pos = pos;
    VIEW.vup.x = sinta * sinza;
    VIEW.vup.y = costa * sinza;
    VIEW.vup.z = cosza;

    if (scope_view) {
        camera.scale[0] = 1.0 / (zoom * 0.5f);
        camera.scale[1] = 1.0 / (zoom * 280 * (1.0f / 384) * 0.5);
    } else {
        camera.scale[0] = 1.0 / (zoom * 0.5f);
        camera.scale[1] = 1.0 / (zoom * 360 * (1.0f / 600) * 0.5);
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
#define HIDDEN_FLAGS 0x201000

/* UNRESOLVED: unplaced camera data or constant pool */
void muse_action(void)
{
    alien_data *alien, *next;
    int i, x, y;

    MDK_UpdateGameTimer();
    if (cutscene == 81) return;
    if (cutscene >= 61) {
        for (alien = damp_arena->alive_alien; alien; alien = next) {
            next = alien->next;
            if (!ALIEN_KIND(alien).alive) continue;
            if (cutscene != 91 && (alien->flags & HIDDEN_FLAGS)) continue;
            muse_move_alien(alien);
        }
    } else {
        for (alien = damp_arena->alive_alien; alien; alien = next) {
            next = alien->next;
            if (ALIEN_KIND(alien).alive && (NAMED("XM5_FLAP") || NAMED("XBN") ||
                NAMED("BOLT") || NAMED("BIGBOLT") || NAMED("SW_SBONE") || NAMED("SW_SEAL")))
                muse_move_alien(alien);
        }
    }

    muse_calc_camera();
    camera_noroll = VIEW.vup_ang + VIEW.vup_off == 0;
    set_projection(0);
    CHUNK_ProcessChunkList(damp_arena);
    FAN_HandleFans(damp_arena);
    for (i = 0; i < 2; i++) {
        if (stereo) {
            if (i == 0) {
                save_stereo_camera();
                set_eye(-1);
            } else {
                restore_stereo_camera();
                set_eye(1);
            }
        } else if (i == 1) break;
        if (drawscreen) sky_draw(0, sky_viewport);
        muse_draw_arena(damp_arena);
        draw_hud();
    }

    SOUND_Process(VIEW.norm_mat[0]);
    /* Compute the offset before the palette update, then sample shake again. */
    if (camera_shake != 0.0) {
        if (camera_shake > 1.0) {
            x = 20 + (rand() - 16384) * camera_shake * 0.0001f;
            y = 60 + (rand() - 16384) * camera_shake * 0.0001f;
            if (x < 1) x = 1;
            else if (x > 39) x = 39;
            if (y < 1) y = 1;
            else if (y > 119) y = 119;
        } else {
            x = 20;
            y = 60;
        }
    }
    if (drawscreen) {
        if (white_flash != last_white_flash || red_flash != last_red_flash) {
            set_palette_effect(white_flash, red_flash);
            last_white_flash = white_flash;
            last_red_flash = red_flash;
        } else palette_changed = 0;
        flush_palette();
    }
    if (camera_shake == 0.0) end_frame();
    else {
        if (sniper_mode && damp_snipergo) {
            damp_sshakex = x - 20;
            damp_sshakey = y - 60;
            end_frame();
        } else if (double_buffered) {
            shake_screen(x, y, damp_shake_lx[1], damp_shake_ly[1]);
        } else {
            shake_screen(x, y, damp_shake_lx[0], damp_shake_ly[0]);
        }
        camera_shake -= g_timing.g_frame_dt_ticks * 0.25;
        if (camera_shake < 0.25) camera_shake = 0.25;
        if (damp_shake_lx[0] == damp_shake_lx[1] && damp_shake_ly[0] == damp_shake_ly[1] &&
            damp_shake_lx[0] == x && damp_shake_ly[0] == y && damp_shake_lx[0] == 20 && damp_shake_ly[0] == 60 &&
            camera_shake < 3.0) camera_shake = 0;
        damp_shake_lx[1] = damp_shake_lx[0];
        damp_shake_ly[1] = damp_shake_ly[0];
        damp_shake_lx[0] = x;
        damp_shake_ly[0] = y;
    }
    if (white_flash) {
        white_flash -= g_timing.g_frame_ticks * 4;
        if (white_flash < 0) white_flash = 0;
    }
    if (red_flash && damp_anim != 1002) {
        red_flash -= g_timing.g_frame_ticks * 4;
        if (red_flash < 0) red_flash = 0;
    }
    damp_gametimer++;
    timer_frame();
}

#define MAX_OBJECTS 192
#define ADVANCE_OBJECT() { \
    if (count < MAX_OBJECTS - 1) count++; \
    else if (debug_enabled) FatalError("Overflowed MaxObjects in draw_arena"); \
}

/* UNRESOLVED: extent 1398 != 1396 */
void muse_draw_arena(arena_struct *arena)
{
    int i, count;
    alien_data *alien;
    badguy *enemy;
    chunk *c;
    BspObject objects[MAX_OBJECTS];
    Point3D pos;
    Point3D2D projected;

    arena->tfvertbase = DRAW_GetVertexSpace(arena->nverts);
    if (!arena->tfvertbase) return;
    begin_scene();
    begin_batch(&test_batch);
    for (i = 0; i < arena->nverts; i++)
        project_point(viewMatrix, &arena->verts[i], &((Point3D2D *)arena->tfvertbase)[i]);
    materials.active_textures = arena->matlkup;
    memset(objects, 0, sizeof(objects));
    count = 0;
    if (cutscene == 71 || cutscene == 81) {
        objects[count].id = NULL;
        objects[count].bbox = player_bounds;
        objects[count].flags = 1;
        objects[count].func = draw_damp;
        project_point(viewMatrix, &damp_loc.pos, &projected_damp);
        damp_ix = projected_damp.sx;
        damp_iy = projected_damp.sy;
        objects[count].avgz = projected_damp.z;
        pos = damp_loc.pos;
        pos.z += 1;
        project_point(viewMatrix, &pos, &projected);
        damp_height = projected.sy - damp_iy;
        count++;
    }
    for (alien = arena->alive_alien; alien; alien = alien->next) {
        if (!ALIEN_KIND(alien).alive) continue;
        if (cutscene >= 61) {
            if (alien->flags & HIDDEN_FLAGS) continue;
        } else {
            if (!(NAMED("XM5_FLAP") || NAMED("XBN") ||
                  NAMED("SW_SBONE") || NAMED("SW_SEAL"))) continue;
        }
        if (alien->flags & 16) {
            setup_alien_draw(alien);
            continue;
        }
        enemy = alien->model;
        objects[count].id = alien;
        objects[count].func = draw_alien;
        if (ALIEN_KIND(alien).atype == 0xffff) {
            objects[count].flags = 1;
            objects[count].func = draw_sprite;
        }
        if (!setup_alien_draw(alien)) continue;
        objects[count].bbox = CONTACT(alien).bbox;
        objects[count].partflags = 0;
        if (split_parts && !(alien->flags & 0x8000))
            /* The PC code uses an arithmetic right shift. */
            objects[count].partflags = ~HIDE_FLAGS(alien) & (-1 >> (32 - enemy->numobjs));
        if (enemy == enemies) {
            objects[count].partflags = 0;
            objects[count].flags = 1;
        }
        if (alien == damp_controlalien && (damp_controlalienflags & 0x20000))
            objects[count].flags |= 8;
        objects[count].avgz = (SCREEN_BOUNDS(alien).minz + SCREEN_BOUNDS(alien).maxz) * 0.5f;
        /* When only some parts support the player, draw them separately. */
        if (alien == platform_object) {
            if ((objects[count].partflags & damp_platobj) && !(objects[count].flags & 8) &&
                (objects[count].partflags & damp_platobj) != objects[count].partflags &&
                count < MAX_OBJECTS - 2) {
                objects[count+1] = objects[count];
                objects[count+1].partflags &= damp_platobj;
                objects[count+1].flags |= 8;
                objects[count].partflags &= ~damp_platobj;
                count++;
            } else objects[count].flags |= 8;
        }
        ADVANCE_OBJECT();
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
        objects[count].avgz = c->mat[3] * viewMatrix[8] + c->mat[7] * viewMatrix[9] +
                              c->mat[11] * viewMatrix[10] + viewMatrix[11];
        ADVANCE_OBJECT();
    }
    drawArena = arena;
    draw_bsp(&VIEW.vrp, arena->nodes, arena->tris, arena->tfvertbase, count, objects);
    DRAW_FreeVertexSpace(arena->tfvertbase, arena->nverts);
    end_batch(&test_batch);
    end_scene();
}
