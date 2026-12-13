/* Inferred path main/strikean.c from the TU map. No retail source path in this range. */
#include "motion.h"
#include "player.h"
#include "menu.h"
#include "materials.h"
#include "3d_snd2.h"
#include <string.h>

#include "camera.h"
#include "drawtri.h"
#include "xform3d.h"
#include "mdkstate.h"

extern int faded, pause_enabled, setup_enabled, pause_button, pause_key, debug_key1;
extern int restore_frames;
extern void *plane_anim, *saved_screen;
extern int sky_viewport[];
void strike_fade_out(int, byte *);
void strike_fade_in(int, byte *);
void SOUND_PauseAllButMusic(void);
int find_named_enemy(char *name);
alien_data *gen_alien(arena_struct *, float, float, float, int, int, byte *, int);
void *anim_find_localban(char *name);
void resume_pause(void);
void draw_pause(void);
void setup_stub(void);
void animate_alien(alien_data *);
void left_eye(void);
void right_eye(void);
void set_eye(int);
void sky_draw(int, int *);
int setup_alien_draw(alien_data *alien);
void destroy_alien_quiet(alien_data *alien);
void copy_saved_frame(void *);
void normalize_vector(Point3D *);
void airstrike_camera(Point3D *, Point3D *);

#pragma pack(1)
typedef struct { char *name; } PlanePart;
#pragma pack()
PlanePart plane_parts[] = {
    {"AWING"}, {"CANOPY"}, {"LEVER"}, {"LEVER01"},
    {"LEVER02"}, {"LEVER03"}, {"OBJECT"}, {NULL}
};

/* UNRESOLVED: extent 1156 != 1152 */
void airstrike_anim(int opt)
{
    Camera saved;
    alien_data *plane;
    int en, i, eye, frames = 0;
    Point3D lookpos, campos;
    matdef **old_textures;
    PlanePart *part;

    if (!faded) {
        strike_fade_out(8,menu_palette);
        faded = 1;
    }
    clearVideo();
    SOUND_PauseAllButMusic();
    xform_set_scr(0);
    saved = camera;

    if (opt == 1) en = find_named_enemy("X_STRIKD");
    else en = find_named_enemy("X_STRIKB");
    if (en <= 0) return;
    plane = gen_alien(damp_arena,5000,5000,10000,1,en,NULL,0);
    if (!plane) return;
    if (player.air_strike && opt != 1) {
        HIDE_FLAGS(plane) = ~0UL;
        for (i = 0; i < plane->model->numobjs; i++) {
            for (part = plane_parts; part->name; part++) {
                if (!_stricmp(part->name, plane->model->objlist[i].oname)) {
                    HIDE_FLAGS(plane) &= ~(1 << i);
                    break;
                }
            }
        }
    }

    if (opt == 1) plane->anim = anim_find_localban("X_STRIKD");
    else plane->anim = plane_anim;
    TRANSFORM(plane).iframeno = -1;
    TRANSFORM(plane).frameno = -1;
    ANIM_PAUSE(plane) = -1;
    TRANSFORM(plane).framespd = 30;
    while (plane->anim && ANIM_PAUSE(plane) != -256) {
        pumpEvents();
        mouse_key_read();
        blink_counter += g_timing.g_frame_ticks;
        frame_count++;
        if (game_paused) {
            if (pause_enabled && (pause_button || (pause_key | escape_key)) && menu_mode != 6) {
                escape_key = 0;
                game_paused = 0;
                resume_pause();
            }
        } else if (pause_enabled && (pause_button || pause_key) && menu_mode != 6) {
            game_paused = 1;
        }
        if (escape_key) break;
        if (game_state && pause_enabled && setup_enabled && debug_key1) setup_stub();
        if (game_paused) {
            draw_pause();
            continue;
        }
        if (++frames == 2) {
            strike_fade_in(8,menu_palette);
            faded = 0;
        }
        MOTION(plane).vpn += g_timing.g_frame_dt*45.0;
        animate_alien(plane);
        transformPoint(TRANSFORM(plane).rmat,&plane->model->refs[0],&lookpos);
        transformPoint(TRANSFORM(plane).rmat,&plane->model->refs[1],&campos);
        airstrike_camera(&campos,&lookpos);
        VIEW.vpn_ang = MOTION(plane).vpn;
        VIEW.vpn_final_sin_zang = sind(sind(MOTION(plane).vpn*1.75)*5.0);
        for (eye = 0; eye < 2; eye++) {
            if (stereo) {
                if (eye == 0) {
                    left_eye();
                    set_eye(-1);
                } else {
                    right_eye();
                    set_eye(1);
                }
            } else if (eye == 1) break;
            sky_draw(0,sky_viewport);
            begin_scene();
            begin_batch(&main_batch);
            setup_alien_draw(plane);
            old_textures = materials.active_textures;
            materials.active_textures = plane->model->matlkup;
            DRAW_objects(plane->model->objlist,plane->model->numobjs,
                             TRANSFORM(plane).tform,HIDE_FLAGS(plane));
            materials.active_textures = old_textures;
            end_batch(&main_batch);
            end_scene();
        }
        end_frame();
        timer_frame();
    }
    destroy_alien_quiet(plane);
    camera = saved;
    xform_set_scr(1);
    if (!opt) {
        write_palette(0,256,menu_palette);
        copy_saved_frame(saved_screen);
        restore_frames = 2;
    }
    SOUND_Resume();
}

#define CROSS(out,a,b) \
    (out).x = (a).y*(b).z - (a).z*(b).y; \
    (out).y = (a).z*(b).x - (a).x*(b).z; \
    (out).z = (a).x*(b).y - (a).y*(b).x

#define VIEW_ROW(i,v) \
    VIEW.norm_mat[i][0] = (v).x; \
    VIEW.norm_mat[i][1] = (v).y; \
    VIEW.norm_mat[i][2] = (v).z; \
    VIEW.norm_mat[i][3] = -((v).x*campos->x + (v).y*campos->y + (v).z*campos->z)

#define SCALE_ROW(i,v) \
    VIEW.orth_mat[i][0] = camera.scale[i]*(v).x; \
    VIEW.orth_mat[i][1] = camera.scale[i]*(v).y; \
    VIEW.orth_mat[i][2] = camera.scale[i]*(v).z; \
    VIEW.orth_mat[i][3] = VIEW.norm_mat[i][3]*camera.scale[i]

/* UNRESOLVED: extent 653 != 710 */
void airstrike_camera(Point3D *campos, Point3D *lookpos)
{
    Point3D basis[3];
    enum { RIGHT, UP, FORWARD };
    VIEW.defwidth = 1.2;
    VIEW.width = 0.35265395f;
    VIEW.size[0] = 600;
    VIEW.size[1] = 360;
    VIEW.centre[0] = 300;
    VIEW.centre[1] = 180;
    VIEW.topleft[1] = VIEW.topleft[0] = 0;
    basis[FORWARD].x = lookpos->x - campos->x;
    basis[FORWARD].y = lookpos->y - campos->y;
    basis[FORWARD].z = lookpos->z - campos->z;
    basis[UP].x = basis[UP].y = 0;
    basis[UP].z = -1;
    normalize_vector(&basis[FORWARD]);
    CROSS(basis[RIGHT],basis[UP],basis[FORWARD]);
    normalize_vector(&basis[RIGHT]);
    CROSS(basis[UP],basis[FORWARD],basis[RIGHT]);
    camera.scale[0] = 1.0/(VIEW.width * 0.5f);
    camera.scale[1] = 1.0/(VIEW.width * 360.0f * (1.0f/600.0f) * 0.5);
    camera.scale[2] = 1;
    VIEW.vrp = *campos;
    VIEW_ROW(0,basis[RIGHT]);
    VIEW_ROW(1,basis[UP]);
    VIEW_ROW(2,basis[FORWARD]);
    SCALE_ROW(0,basis[RIGHT]);
    SCALE_ROW(1,basis[UP]);
    VIEW.orth_mat[2][0] = basis[FORWARD].x;
    VIEW.orth_mat[2][1] = basis[FORWARD].y;
    VIEW.orth_mat[2][2] = basis[FORWARD].z;
    VIEW.orth_mat[2][3] = VIEW.norm_mat[2][3];
}
