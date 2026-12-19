#include "glass.h"
byte *command_table;
#include "traverse.h"
byte *g_sky_pixels;
struct AlienAnim *thumperAnim;
#include "menu.h"
struct AlienAnim *healthRun;
#include "video.h"
#include "level.h"
struct AlienAnim *wmibAnim, *strikeAnim, *healthIdle, *nukeAnim, *holoAnim;
#include "mdkmem.h"
#include "xform3d.h"
#include <math.h>
byte *hole_bitmap;
struct AlienAnim *holodamp_inflate_anim;
/* DISTANCE, DISTANCESQ and DISTANCE2 in the Mac symbols. */
#include "palette.h"
float DISTANCE(Point3D *a, Point3D *b)
{
    float delta = a->x - b->x;
    float sum = delta * delta;
    delta = a->y - b->y;
    sum += delta * delta;
    delta = a->z - b->z;
    sum += delta * delta;
    sum = sqrt(sum);
    return sum;
}

float DISTANCESQ(Point3D *a, Point3D *b)
{
    float delta = a->x - b->x;
    float sum = delta * delta;
    delta = a->y - b->y;
    sum += delta * delta;
    delta = a->z - b->z;
    return sum + delta * delta;
}

float DISTANCE2(Point3D *a, Point3D *b)
{
    float delta = a->x - b->x;
    float sum = delta * delta;
    delta = a->y - b->y;
    sum += delta * delta;
    sum = sqrt(sum);
    return sum;
}
int hole_pixels;
#include "3d_snd2.h"
#include "chunks.h"
#include "world.h"
arena_struct *arena_list;
byte *scope_main_bitmap, *map_palette, *level_dti;
int cmi_bytes;
int hole_width, hole_height;
byte *scope_overlay;
#include "mdkstate.h"
#include <stddef.h>
#include <stdio.h>
#include <string.h>

typedef char ArenaSizeCheck[(sizeof(void *) != 4 || (sizeof(arena_struct) == 0x466)) ? 1 : -1];
typedef char ArenaBoundsCheck[(sizeof(void *) != 4 || (offsetof(arena_struct, bbox) == 0x446)) ? 1 : -1];
typedef char ArenaCenterCheck[(sizeof(void *) != 4 || (offsetof(arena_struct, control.pos) == 0x128)) ? 1 : -1];

#include "win_api.h"

/* The PS1 traversal globals retain the same timer, view and loading groups.
 * The six profiling slots share tempdraw until TIMER_GetTimer installs them. */
int detail_toggle = 1, camera_arena = 0;
float climb = 0, fall_pitch = 0;
arena_struct *draw_arena_current = NULL;
static unsigned tempdraw = 0;
unsigned *draw_time = &tempdraw, *clip_time = &tempdraw, *bg_time = &tempdraw;
unsigned *copy_time = &tempdraw, *sync_time = &tempdraw, *alien_time = &tempdraw;
int eventState = 0;
Point3D eventPosition = { 0, 0, 50 };
POINT sky_viewport = { 600, 360 }, scope_size = { 384, 280 }, scope_origin = { 108, 80 };
int option_a = 0, view_reset = 0;
#include "animation.h"
Animation *scope_target_anim = NULL, *bomb_target = NULL;
int song_bytes_left = 0, material_bytes_left = 0;

#include "fields.h"

extern int level_order[];

int num_arenas;
Animation *bullet_camera_anim;
extern alien_data *alternate_target;

#include "tr_sounds.h"
TraverseSounds traverse_sounds;
GlassColours glass_rgba_or_stream_alpha;

void SOUND_SetVolume(s3d *snd, int vol);
int sound_load_ovmore(void);
void sound_load_ovarena(char *first, char *second);
int sound_load_getleft(void);
void cmdtab_get_arena_info(char *name, char *background, char *song);
void CHUNK_ReleaseChunk(chunk *me);
void suspend_alien(alien_data *a);
void arena_aliens(arena_struct *arena);
static void activate_arena(arena_struct *arena);
void continue_material_load(void);
void continue_corr_load(void);
void profile_display(int, int, int);

extern badguy enemies[80];
#include "camera.h"
#include "motion.h"

Point3D camera_radius = { .1f, .1f, .1f };
arena_struct *check_connect(arena_struct *, Point3D *, Point3D *);
void camera_check_walls(Point3D *pos, Point3D *vpn);
void BirdsEyeView(void);

#define DOT(a,b) ((a).x*(b).x + (a).y*(b).y + (a).z*(b).z)
#define CROSS(r,a,b) do { \
    (r).x = (a).y*(b).z - (a).z*(b).y; \
    (r).y = (a).z*(b).x - (a).x*(b).z; \
    (r).z = (a).x*(b).y - (a).y*(b).x; \
} while (0)
#define ORTH_ROW(i,v) do { \
    VIEW.orth_mat[i][0] = camera.scale[i] * (v).x; \
    VIEW.orth_mat[i][1] = camera.scale[i] * (v).y; \
    VIEW.orth_mat[i][2] = camera.scale[i] * (v).z; \
    VIEW.norm_mat[i][3] = -DOT(v,VIEW.vrp); \
    VIEW.orth_mat[i][3] = camera.scale[i] * VIEW.norm_mat[i][3]; \
} while (0)
#define NORMAL_ROW(i,v,k) do { \
    VIEW.norm_mat[i][0] = (v).x * (k); \
    VIEW.norm_mat[i][1] = (v).y * (k); \
    VIEW.norm_mat[i][2] = (v).z * (k); \
    VIEW.norm_mat[i][3] *= (k); \
} while (0)
/* Locals and their order: PS1 TRAVERSE.CPP:297, the Mac frame and the Aug-1996 demo (research/f1_cam). */
void calc_camera(void)
{
    float costa, sinta, cosra, sinra, cosza, sinza, zdiff, zang, hgt, sinla, cosla, lookval;
    Point3D u, v, n;

    if (!damp_loc.sniper && eventState) {
        BirdsEyeView();
        damp_loc.lastloc = damp_loc.pos;
        return;
    }
    if (!damp_loc.sniper) {
        if (VIEW.vpn_zang != damp_loc.arena->normalzang && !VIEW.vpn_zang_changed)
            VIEW.vpn_zang = damp_loc.arena->normalzang * 0.15 + VIEW.vpn_zang * 0.85;
        else VIEW.vpn_zang_changed = 0;
    } else VIEW.vpn_zang_changed = 0; /* Pitch and climb smoothing step once per frame. */
    zdiff = damp_loc.pos.z - damp_loc.lastloc.z;
    damp_loc.lastloc = damp_loc.pos;
    if (zdiff > 0.5) zdiff = 0.5;
    if (zdiff < -0.5) zdiff = -0.5;
    climb = climb * 0.97 + zdiff * 0.03;
    if (climb < 0 && zdiff >= 0) {
        climb += g_timing.dt_ticks * 0.02;
        if (climb > zdiff) climb = zdiff;
    } else if (climb > 0 && zdiff <= 0) {
        climb -= g_timing.dt_ticks * 0.02;
        if (climb < zdiff) climb = zdiff;
    }

    lookval = damp_loc.lookud;
    if (lookval && VIEW.vpn_zang != damp_loc.arena->normalzang) {
        if (lookval + VIEW.vpn_zang > 90.0f - damp_loc.arena->normalzang)
            lookval = 90.0f - damp_loc.arena->normalzang - VIEW.vpn_zang;
        else if (lookval + VIEW.vpn_zang < -60.0f - damp_loc.arena->normalzang)
            lookval = -60.0f - damp_loc.arena->normalzang - VIEW.vpn_zang;
    }
    VIEW.vpn_ang = 90.0f - damp_loc.vpn;
    sincosd(VIEW.vpn_ang, &sinta, &costa);
    zang = VIEW.vpn_zang + lookval - climb * 40.0;
    if (damp_loc.falling) {
        fall_pitch = damp_loc.falling * (2.0 / 3.0);
        if (fall_pitch > 40.0f) fall_pitch = 40.0f;
    } else {
        if (fall_pitch > 0.0) fall_pitch -= g_timing.g_frame_dt * 40.0;
        if (fall_pitch < 0.0) fall_pitch = 0;
    }
    zang += fall_pitch;
    sincosd(zang, &sinza, &cosza);
    VIEW.vpn_final_zang = zang;  VIEW.vpn_final_sin_zang = sinza;  VIEW.vpn_final_cos_zang = cosza;
    VIEW.vpn.x = -sinta * cosza;  VIEW.vpn.y = -costa * cosza;  VIEW.vpn.z = sinza;
    if (zang > 0) {
        float d2;
        sincosd(zang, &sinla, &cosla);
        hgt = damp_loc.pivot_height - VIEW.zoff;
        d2 = (1.0f - cosla) * 5.0f;
        VIEW.vrp.x = damp_loc.pos.x - sinta * damp_loc.pivot_distance * cosla + d2 * sinta;
        VIEW.vrp.y = damp_loc.pos.y - costa * damp_loc.pivot_distance * cosla + d2 * costa;
        VIEW.vrp.z = damp_loc.pos.z + hgt + damp_loc.pivot_distance * sinla;
    } else {
        float d2, cd;
        sincosd(zang, &sinla, &cosla);
        hgt = damp_loc.pivot_height - VIEW.zoff;
        d2 = 0;
        if (zang < -20) cd = (zang + 100.0f) * damp_loc.pivot_distance * (1.0f / 80.0f);
        else cd = damp_loc.pivot_distance;
        VIEW.vrp.x = damp_loc.pos.x - sinta * cd * cosla + d2 * sinta;
        VIEW.vrp.y = damp_loc.pos.y - costa * cd * cosla + d2 * costa;
        VIEW.vrp.z = damp_loc.pos.z + hgt + cd * sinla;
    }
    if (damp_loc.shakesize) {
        VIEW.vrp.x += damp_loc.sshakex * 0.2;
        VIEW.vrp.y += damp_loc.sshakey * 0.2;
    }
    sincosd(VIEW.vup_ang + VIEW.vup_off, &sinra, &cosra);
    VIEW.vup.x = costa * sinra + sinta * cosra * sinza;
    VIEW.vup.y = -sinta * sinra + costa * cosra * sinza;
    VIEW.vup.z = cosra * cosza;
    if (GAME_STATE.scope_view) {
        camera.scale[0] = 1.0 / (VIEW.width * 0.5f);
        camera.scale[1] = 1.0 / (VIEW.width * 280.0f * (1.0f / 384.0f) * 0.5);
    } else {
        camera.scale[0] = 1.0 / (VIEW.width * 0.5f);
        camera.scale[1] = 1.0 / (VIEW.width * 360.0f * (1.0f / 600.0f) * 0.5);
    }
    camera.scale[2] = -1;
    n = VIEW.vpn;
    CROSS(u, VIEW.vup, VIEW.vpn);
    CROSS(v, n, u);
    v.x = -v.x;  v.y = -v.y;  v.z = -v.z;
    if (detail_toggle && !damp_loc.lookud) camera_check_walls(&VIEW.vrp, &n);
    VIEW.orth_mat[0][0] = u.x * camera.scale[0];  VIEW.orth_mat[0][1] = u.y * camera.scale[0];  VIEW.orth_mat[0][2] = u.z * camera.scale[0];
    VIEW.orth_mat[0][3] = -DOT(u, VIEW.vrp) * camera.scale[0];
    VIEW.orth_mat[1][0] = v.x * camera.scale[1];  VIEW.orth_mat[1][1] = v.y * camera.scale[1];  VIEW.orth_mat[1][2] = v.z * camera.scale[1];
    VIEW.orth_mat[1][3] = -DOT(v, VIEW.vrp) * camera.scale[1];
    VIEW.orth_mat[2][0] = n.x * camera.scale[2];  VIEW.orth_mat[2][1] = n.y * camera.scale[2];  VIEW.orth_mat[2][2] = n.z * camera.scale[2];
    VIEW.orth_mat[2][3] = -DOT(n, VIEW.vrp) * camera.scale[2];
    {
        float umag, vmag, nmag; /* Basis rows are scaled by their lengths. */
        umag = sqrt(DOT(u, u));  vmag = sqrt(DOT(v, v));  nmag = sqrt(DOT(n, n));
        VIEW.norm_mat[0][0]= u.x * umag;  VIEW.norm_mat[0][1]= u.y * umag;  VIEW.norm_mat[0][2]= u.z * umag;
        VIEW.norm_mat[0][3] = -DOT(u, VIEW.vrp) * umag;
        VIEW.norm_mat[1][0]= v.x * vmag;  VIEW.norm_mat[1][1]= v.y * vmag;  VIEW.norm_mat[1][2]= v.z * vmag;
        VIEW.norm_mat[1][3] = -DOT(v, VIEW.vrp) * vmag;
        VIEW.norm_mat[2][0]= n.x * nmag;  VIEW.norm_mat[2][1]= n.y * nmag;  VIEW.norm_mat[2][2]= n.z * nmag;
        VIEW.norm_mat[2][3] = -DOT(n, VIEW.vrp) * nmag;
    } /* Scope view starts one pixel above and left of the projection origin. */
    if (damp_loc.sniper && damp_loc.snipergo) {
        VIEW.defwidth = 1.0f;  VIEW.size[0] = 384;  VIEW.size[1] = 280;
        VIEW.topleft[0] = 107;  VIEW.topleft[1] = 79;  VIEW.centre[0] = 299;  VIEW.centre[1] = 219;
    } else {
        VIEW.defwidth = 2.4f;  VIEW.size[0] = 600;  VIEW.size[1] = 360;
        VIEW.topleft[0] = VIEW.topleft[1] = 0;  VIEW.centre[0] = 300;  VIEW.centre[1] = 180;
    }
    {
        Point3D startpos;
        arena_struct *cama;
        camera_arena = 0;
        startpos.x = damp_loc.pos.x;  startpos.y = damp_loc.pos.y;  startpos.z = damp_loc.pos.z + 3.0;
        cama = check_connect(damp_loc.arena, &startpos, &VIEW.vrp);
        if (cama && cama == damp_loc.arenashow) camera_arena = 1;
    }
}

#include "inasm.h"
Plane3D *cyl_bsp_col_plane(void);
Triangle *cyl_bsp_coll(Point3D *, Point3D *, Point3D *, Point3D *, int, BspNode *,
                       Triangle *, Point3D *, float, Plane3D **, void (*)(Plane3D *, Triangle *, Point3D *, int));
BspNode *intersect_bsp(Point3D *inp1, Point3D *inp2, BspNode *in_nodelist, Triangle *in_itrilist, Point3D *in_ivertlist, Point3D *outhitpt);
int hit_vec_bbox_bbox_ugly(Point3D *, Point3D *, BoundBox *, Point3D *);
int hit_vec_bbox_2_noz(Point3D *, Point3D *, BoundBox *, Point3D *, void *);
Triangle *push_damp(float, float, float, float, Point3D *, Plane3D **);

#define WALL_TEST(a) cyl_bsp_coll(&eye, pos, &camera_radius, &hit, 0, (a)->nodes, \
                                   (a)->tris, (a)->verts, 0, NULL, NULL)
#define BSP_HIT(a,p,q,h) intersect_bsp(p,q,(a)->nodes,(a)->tris,(a)->verts,h)
#define MOVE_CAMERA(dx,dy) do { \
    eye = damp_loc.pos; \
    push_damp(dx, dy, 0, 0.75f, NULL, NULL); \
    pos->x += damp_loc.pos.x - eye.x; \
    pos->y += damp_loc.pos.y - eye.y; \
    pos->z += damp_loc.pos.z - eye.z; \
} while (0)
void camera_check_walls(Point3D *pos, Point3D *vpn)
{ /* The wall check uses the position only. The caller still passes the view direction. */
    Plane3D *plane;
    Object *obj;
    int i;
    float nx;
    alien_data *alien;
    Point3D hit, eye;
    float dy;
    Point3D clipped;
    float dx, x, ny, d;
    Point3D top, bottom;
    float side, y;

    eye = damp_loc.pos;
    eye.z += 5.5;
    if (WALL_TEST(damp_loc.arena) ||
        (damp_loc.arenashow && !damp_loc.mat_loading && WALL_TEST(damp_loc.arenashow))) {
        d = DISTANCE2(&hit, pos);
        plane = cyl_bsp_col_plane();
        nx = plane->A;
        ny = plane->B;
        eye = damp_loc.pos;
        eye.z += 5.5;
        inasm_MAT_planedist(&eye, plane, &side);
        if (side < 0) {
            nx = -nx;
            ny = -ny;
        }
        dx = d * nx;
        dy = d * ny;
        if (damp_loc.standface) {
            Point3D *start = &damp_loc.pos;

            top.x = start->x + dx;
            top.y = start->y + dy;
            top.z = start->z + 4.0f;
            bottom.x = top.x;
            bottom.y = top.y;
            bottom.z = start->z - 4.0f;
            if (!BSP_HIT(damp_loc.arena, &top, &bottom, &eye)) {
                x = dx;
                y = dy;
                /* Try one side of the wall, then the other. */
                dx = dx + d * 0.5 * ny;
                dy = dy - d * 0.5 * nx;
                top.x = bottom.x = damp_loc.pos.x + dx;
                top.y = bottom.y = damp_loc.pos.y + dy;
                if (!BSP_HIT(damp_loc.arena, &top, &bottom, &eye)) {
                    dx = x - d * 0.5 * ny;
                    dy = y + d * 0.5 * nx;
                    top.x = bottom.x = damp_loc.pos.x + dx;
                    top.y = bottom.y = damp_loc.pos.y + dy;
                    if (!BSP_HIT(damp_loc.arena, &top, &bottom, &eye))
                        return;
                }
            }
        }
        MOVE_CAMERA(dx, dy);
    }
    if (damp_loc.enemies) {
        eye = damp_loc.pos;
        eye.z += 5.5;
        clipped = VIEW.vrp;
        for (alien = damp_loc.arena->alive_alien; alien; alien = alien->next) {
            if (!alien->alive)
                continue;
            if (alien->hitpts && !(alien->flags & 0x810) &&
                (alien->flags & CAMERA_BLOCKER) &&
                hit_vec_bbox_bbox_ugly(&eye, &clipped, &alien->bbox, &camera_radius)) {
                obj = alien->model->objlist;
                for (i = 0; i < alien->model->numobjs; ++i, ++obj)
                    if (hit_vec_bbox_2_noz(&eye, &clipped, &obj->tf_bbox, &hit, NULL) == 1)
                        clipped = hit;
            }
        }
        MOVE_CAMERA(clipped.x - pos->x, clipped.y - pos->y);
    }
}
void BirdsEyeView(void)
{
    float c, ny, nx, height, s;
    float halfWidth = VIEW.width * 0.5f;
    if (FIELD(scope_view)) {
        camera.scale[0] = 1.0 / halfWidth;
        height = VIEW.width * 280.0f * (1.0f / 384.0f);
        camera.scale[1] = 1.0 / (height * 0.5);
    } else {
        camera.scale[0] = 1.0 / halfWidth;
        height = VIEW.width * 360.0f * (1.0f / 600.0f);
        camera.scale[1] = 1.0 / (height * 0.5);
    }
    camera.scale[2] = 1;
    sincosd(damp_loc.vpn, &s, &c);
    VIEW.orth_mat[0][0] = camera.scale[0] * s;
    VIEW.orth_mat[0][1] = camera.scale[0] * -c;
    VIEW.orth_mat[0][2] = 0;
    nx = -(damp_loc.pos.x*s - damp_loc.pos.y*c);
    VIEW.orth_mat[0][3] = camera.scale[0] * nx;
    VIEW.orth_mat[1][0] = camera.scale[1] * -c;
    VIEW.orth_mat[1][1] = camera.scale[1] * -s;
    VIEW.orth_mat[1][2] = 0;
    ny = -(-damp_loc.pos.y*s - damp_loc.pos.x*c);
    VIEW.orth_mat[1][3] = camera.scale[1] * ny;
    VIEW.orth_mat[2][0] = 0;
    VIEW.orth_mat[2][1] = 0;
    VIEW.orth_mat[2][2] = camera.scale[2] * -1.0;
    height = damp_loc.pos.z + eventPosition.z;
    VIEW.orth_mat[2][3] = camera.scale[2] * height;
    VIEW.norm_mat[0][0] = s;
    VIEW.norm_mat[0][1] = -c;
    VIEW.norm_mat[0][2] = 0;
    VIEW.norm_mat[0][3] = nx;
    VIEW.norm_mat[1][0] = -c;
    VIEW.norm_mat[1][1] = -s;
    VIEW.norm_mat[1][2] = 0;
    VIEW.norm_mat[1][3] = ny;
    VIEW.norm_mat[2][0] = 0; VIEW.norm_mat[2][1] = 0; /* Overhead reverses the listener's vertical basis. */
    VIEW.norm_mat[2][2] = -1;
    VIEW.norm_mat[2][3] = height;
    VIEW.vrp.x = damp_loc.pos.x; VIEW.vrp.y = damp_loc.pos.y;
    VIEW.vrp.z = height;
}

#include "mdkio.h"

#include "bsp_object.h"
#include "state.h"
/* The PC symbol is the first material pointer slot. Native code uses the whole record. */
#ifdef MDK_NATIVE
#include "materials.h"
#define ACTIVE_TEXTURES materials.matdefindx
#else
extern matdef **materials;
#define ACTIVE_TEXTURES materials
#endif



extern Bullet bullets[3];
extern struct Batch main_batch;

Point3D2D *DRAW_GetVertexSpace(int count);
void DRAW_ReleaseVertexSpace(void *, int);
void begin_batch(struct Batch *);
void end_batch(struct Batch *);
void draw_damp(BspObject *);
void draw_alien(BspObject *);
void draw_blit_alien(BspObject *);
void DRAW_bsp_line(BspObject *);
void draw_bullet(BspObject *);
void CHUNK_DrawDebris(BspObject *);
void setup_bullet_draw(Bullet *);
int setup_alien_draw(alien_data *alien);
void draw_bsp(Point3D *, BspNode *, Triangle *, void *, int, BspObject *);
void DrawAxisBox(Point3D *a, Point3D *b);
void FAN_Show(arena_struct *arena);
#define MAX_OBJECTS DRAW_OBJECT_CAPACITY


void draw_arena(arena_struct *arena)
{
    alien_data *alien;
    BspObject list[MAX_OBJECTS];
    badguy *model;
    chunk *c;
    int shot, i, vertex;
    Point3D hi, lo;
    Point3D2D start, end;
    int j, n;

    if (!(arena->tfvertbase = DRAW_GetVertexSpace(arena->nverts))) return;
    begin_batch(&main_batch);
    for (vertex = 0; vertex < arena->nverts; vertex++)
        project_point(VIEW.orth_mat[0], &arena->verts[vertex],
                      &((Point3D2D *)arena->tfvertbase)[vertex]);
    ACTIVE_TEXTURES = arena->matlkup;
    memset(list, 0, sizeof(list));
    n = 0;
    if (arena == damp_loc.arena && (!damp_loc.sniper || !damp_loc.snipergo) &&
        (!damp_loc.controlalien || !(damp_loc.draw_flags & 0x20))) {
        Point3D2D raised;
        Point3D p;

        list[n].owner.ptr = NULL;
        list[n].bbox = damp_loc.bbox;
        if (damp_loc.chuting) list[n].bbox.max.z += 8.0f;
        list[n].flags = 1;
        list[n].func = draw_damp;
        project_point(VIEW.orth_mat[0], &damp_loc.pos, &damp_loc.tloc);
        if (!damp_loc.flight) {
            damp_loc.cursor_x = damp_loc.tloc.sx;
            damp_loc.cursor_y = damp_loc.tloc.sy;
        }
        list[n++].avgz = damp_loc.tloc.z;
        p = damp_loc.pos;
        p.z += 1;
        project_point(VIEW.orth_mat[0], &p, &raised);
        damp_loc.sprite_scale = raised.sy - damp_loc.cursor_y;
    }
    if (damp_loc.enemies) {
        for (alien = arena->alive_alien; alien; alien = alien->next) {
            if (!alien->alive) continue;
            if (alien->flags & 0x10) {
                setup_alien_draw(alien);
                continue;
            }
            model = alien->model;
            list[n].owner.ptr = alien;
            list[n].func = draw_alien;
            list[n].flags = 0;
            if (alien->atype == 0xffff) {
                list[n].flags = 1;
                list[n].func = draw_blit_alien;
            }
            if (setup_alien_draw(alien)) {
                list[n].bbox = alien->bbox;
                list[n].partflags = 0; /* The mask below relies on arithmetic right shift of -1. */
                if (GAME_STATE.bsp_split_aliens && !(alien->flags & 0x8000))
                    list[n].partflags = ~HIDE_FLAGS(alien) & (-1 >> (32 - model->numobjs));
                if (model == enemies) {
                    list[n].partflags = 0;
                    list[n].flags = 1;
                }
                if (alien == damp_loc.controlalien && (damp_loc.draw_flags & 0x20000))
                    list[n].flags |= 8;
                list[n].avgz = (alien->minz + alien->maxz) * 0.5f;
                if (alien == damp_loc.alienplat) {
                    if ((list[n].partflags & damp_loc.platform_mask) && !(list[n].flags & 8)) {
                        if ((list[n].partflags & damp_loc.platform_mask) != list[n].partflags && n < DRAW_OBJECT_CAPACITY - 2) {
                            list[n+1] = list[n];
                            list[n+1].partflags &= damp_loc.platform_mask;
                            list[n+1].flags |= 8;
                            list[n].partflags &= ~damp_loc.platform_mask;
                            n++;
                        } else {
                            list[n].flags |= 8;
                        }
                    } else {
                        list[n].flags |= 8;
                    }
                }
                if (n < DRAW_OBJECT_CAPACITY - 1) n++;
                else if (GAME_STATE.debug_enabled) FatalError("Overflowed MaxObjects in draw_arena");
            }
            if (alien->lineflags) {
                if (alien->lineflags != 255) {
                    for (j = 0; j < 2; j++) {
                        if (alien->lineflags & (1 << j)) {
                            project_point(VIEW.orth_mat[0], &alien->line[j][0], &start);
                            project_point(VIEW.orth_mat[0], &alien->line[j][1], &end);
                            if (!(end.clipflags & start.clipflags)) {
                                list[n].bbox.min = alien->line[j][0];
                                list[n].bbox.max = alien->line[j][1];
                                list[n].bbox.max.z = list[n].bbox.min.z + 5.0f;
                                list[n].avgz = alien->line[j][1].z;
                                list[n].flags = 3;
                                list[n].partflags = 0;
                                list[n].owner.id = alien->linecolour;
                                list[n].func = DRAW_bsp_line;
                                if (n < DRAW_OBJECT_CAPACITY - 1) n++;
                                else if (GAME_STATE.debug_enabled) FatalError("Overflowed MaxObjects in draw_arena");
                            }
                        }
                    }
                } else {
                    for (j = 0; j < 4; j++) {
                        if (!alien->line[j/2][j%2].x && !alien->line[j/2][j%2].y && !alien->line[j/2][j%2].z)
                            continue;
                        project_point(VIEW.orth_mat[0], &alien->refs[j+1], &start);
                        project_point(VIEW.orth_mat[0], &alien->line[j/2][j%2], &end);
                        if (!(end.clipflags & start.clipflags)) {
                            list[n].bbox.min = alien->refs[j+1];
                            list[n].bbox.max = alien->line[j/2][j%2];
                            list[n].avgz = alien->line[j/2][j%2].z;
                            list[n].flags = 3;
                            list[n].partflags = 0;
                            list[n].owner.id = alien->linecolour;
                            list[n].func = DRAW_bsp_line;
                            if (n < DRAW_OBJECT_CAPACITY - 1) n++;
                            else if (GAME_STATE.debug_enabled) FatalError("Overflowed MaxObjects in draw_arena");
                        }
                    }
                }
            }
        }
        for (shot = 0; shot < 3; shot++) {
            if (bullets[shot].active == 1 && bullets[shot].arena == arena) {
                list[n].owner.id = shot;
                list[n].func = draw_bullet;
                setup_bullet_draw(&bullets[shot]);
                list[n].bbox = bullets[shot].bbox;
                list[n].avgz = (bullets[shot].minz + bullets[shot].maxz) * 0.5f;
                if (n < DRAW_OBJECT_CAPACITY - 1) n++;
                else if (GAME_STATE.debug_enabled) FatalError("Overflowed MaxObjects in draw_arena");
            }
        }
    }
    for (c = arena->chunk.next; c != (chunk *)&arena->chunk; c = c->next) {
        list[n].owner.ptr = c;
        list[n].func = c->drawme;
        if (c->drawme != CHUNK_DrawDebris) list[n].flags = 1;
        list[n].bbox.min.x = c->mat[3] + c->bbox.min.x;
        list[n].bbox.min.y = c->mat[7] + c->bbox.min.y;
        list[n].bbox.min.z = c->mat[11] + c->bbox.min.z;
        list[n].bbox.max.x = c->mat[3] + c->bbox.max.x;
        list[n].bbox.max.y = c->mat[7] + c->bbox.max.y;
        list[n].bbox.max.z = c->mat[11] + c->bbox.max.z;
        list[n].avgz = c->mat[3]*VIEW.orth_mat[2][0] + c->mat[7]*VIEW.orth_mat[2][1] +
                    c->mat[11]*VIEW.orth_mat[2][2] + VIEW.orth_mat[2][3];
        if (n < DRAW_OBJECT_CAPACITY - 1) n++;
        else if (GAME_STATE.debug_enabled) FatalError("Overflowed MaxObjects in draw_arena");
    }
    draw_arena_current = arena;
    draw_bsp(&VIEW.vrp, arena->nodes, arena->tris, arena->tfvertbase, n, list);
    DRAW_ReleaseVertexSpace(arena->tfvertbase, arena->nverts);
    if (option_a) {
        struct hotspot_struct *hot;

        hot = arena->hotlist;
        for (i = arena->nhot; i > 0; i--, hot++) {
            if (hot->type == 5 || hot->type == 8) {
                lo.x = hot->area.min.x - 0.5;
                lo.y = hot->area.min.y - 0.5;
                lo.z = hot->area.min.z;
                hi.x = hot->area.min.x + 0.5;
                hi.y = hot->area.min.y + 0.5;
                hi.z = hot->area.min.z + 1.0;
                DrawAxisBox(&lo, &hi);
            } else if (hot->type == 6 || hot->type == 1 || hot->type == 3) {
                lo.x = hot->area.min.x; lo.y = hot->area.min.y; lo.z = hot->area.min.z;
                hi.x = hot->area.max.x; hi.y = hot->area.max.y; hi.z = hot->area.max.z;
                DrawAxisBox(&lo, &hi);
            }
        }
        FAN_Show(arena);
    }
    end_batch(&main_batch);
}

/* Music ramps advance by frame counts. */
void run_timers(void)
{
    s3d *voice;

    if ((damp_loc.song_a || damp_loc.song_b) && damp_loc.song_volume != 32767) {
        damp_loc.song_volume += 128;
        if (damp_loc.song_volume > 32767)
            damp_loc.song_volume = 32767;
        voice = SOUND_GetPlay(damp_loc.song_a);
        if (voice)
            SOUND_SetVolume(voice, damp_loc.song_volume);
        voice = SOUND_GetPlay(damp_loc.song_b);
        if (voice)
            SOUND_SetVolume(voice, damp_loc.song_volume);
    }

    if (damp_loc.previous_song_a || damp_loc.previous_song_b) {
        damp_loc.previous_song_volume -= 256;
        if (damp_loc.previous_song_volume < 0) {
            if (damp_loc.previous_song_a)
                SOUND_StopOne(damp_loc.previous_song_a);
            if (damp_loc.previous_song_b)
                SOUND_StopOne(damp_loc.previous_song_b);
            damp_loc.previous_song_a = NULL;
            damp_loc.previous_song_b = NULL;
        } else {
            voice = SOUND_GetPlay(damp_loc.previous_song_a);
            if (voice)
                SOUND_SetVolume(voice, damp_loc.previous_song_volume);
            voice = SOUND_GetPlay(damp_loc.previous_song_b);
            if (voice)
                SOUND_SetVolume(voice, damp_loc.previous_song_volume);
        }
    }

    if (damp_loc.alerting > 0)
        damp_loc.alerting -= g_timing.ticks;
    if (damp_loc.exit_alarm_ticks > 0)
        damp_loc.exit_alarm_ticks -= g_timing.ticks;
}
/* The two arena tracks share a fade state, so a change can fade out one while bringing in the other. */
void play_arena_song(arena_struct *arena)
{
    ssam *track_b, *track_a;
    int current_volume = damp_loc.song_volume, old_volume = damp_loc.previous_song_volume;

    if (arena == damp_loc.song_overlay) {
        if (damp_loc.song_loading)
            return;
        if (damp_loc.music[0])
            traverse_sounds.overlay_song_a = SOUND_Lookup(damp_loc.music);
        if (damp_loc.ambient[0])
            traverse_sounds.overlay_song_b = SOUND_Lookup(damp_loc.ambient);
        track_a = traverse_sounds.overlay_song_a;
        track_b = traverse_sounds.overlay_song_b;
    } else {
        track_a = traverse_sounds.default_song_a;
        track_b = traverse_sounds.default_song_b;
    }

    if (track_b == damp_loc.song_a) goto song_b_test;
    if (track_b == damp_loc.previous_song_a) {
        damp_loc.previous_song_a = damp_loc.song_a;
        damp_loc.previous_song_volume = current_volume;
        damp_loc.song_a = track_b;
        damp_loc.song_volume = old_volume;
    } else {
        if (damp_loc.previous_song_a)
            SOUND_StopOne(damp_loc.previous_song_a);
        damp_loc.previous_song_volume = current_volume;
        damp_loc.previous_song_a = damp_loc.song_a;
        damp_loc.song_a = track_b;
        damp_loc.song_volume = 0;
        if (track_b)
            SOUND_SpotEffectOne(track_b, 0);
    }
song_b_test:
    if (track_a == damp_loc.song_b) return;
    if (track_a == damp_loc.previous_song_b) {
        damp_loc.previous_song_b = damp_loc.song_b;
        damp_loc.previous_song_volume = current_volume;
        damp_loc.song_b = track_a;
        damp_loc.song_volume = old_volume;
    } else {
        if (damp_loc.previous_song_b)
            SOUND_StopOne(damp_loc.previous_song_b);
        damp_loc.previous_song_volume = current_volume;
        damp_loc.previous_song_b = damp_loc.song_b;
        damp_loc.song_b = track_a;
        damp_loc.song_volume = 0;
        if (track_a)
            SOUND_SpotEffectOne(track_a, 0);
    }
}

void force_song_load(arena_struct *arena)
{
    cmdtab_get_arena_info(arena->name, damp_loc.music, damp_loc.ambient);
    if (!damp_loc.music[0] && !damp_loc.ambient[0]) {
        arena->flags &= ~2;
        return;
    }
    if (traverse_sounds.overlay_song_a) {
        SOUND_StopOne(traverse_sounds.overlay_song_a);
        SOUND_UnLoad(traverse_sounds.overlay_song_a);
        if (traverse_sounds.overlay_song_a == damp_loc.song_b)
            damp_loc.song_b = NULL;
        traverse_sounds.overlay_song_a = NULL;
    }
    if (traverse_sounds.overlay_song_b) {
        SOUND_StopOne(traverse_sounds.overlay_song_b);
        SOUND_UnLoad(traverse_sounds.overlay_song_b);
        if (traverse_sounds.overlay_song_b == damp_loc.song_a)
            damp_loc.song_a = NULL;
        traverse_sounds.overlay_song_b = NULL;
    }
    sound_load_ovarena(damp_loc.music, damp_loc.ambient);
    damp_loc.song_overlay = arena;
    damp_loc.song_loading = 1;
    song_bytes_left = sound_load_getleft();
}

void continue_song_load(void)
{
    arena_struct *arena;

    if (damp_loc.song_loading) {
        damp_loc.song_loading = sound_load_ovmore();
        if (!damp_loc.song_loading) {
            arena = damp_loc.song_overlay;
            if (arena == damp_loc.arena)
                play_arena_song(arena);
        }
    }
}

void calc_arena_bbox(arena_struct *arena)
{
    Point3D *vert = arena->verts;
    BoundBox *box;

    if (!vert)
        return;

    box = &arena->bbox;
    if (box->min.x == box->max.x) {
        int i;

        box->min.x = box->min.y = box->min.z = 999999.0f;
        box->max.x = box->max.y = box->max.z = -999999.0f;
        for (i = 0; i < arena->nverts; i++, vert++) {
            if (vert->x < box->min.x) box->min.x = vert->x;
            if (vert->y < box->min.y) box->min.y = vert->y;
            if (vert->z < box->min.z) box->min.z = vert->z;
            if (vert->x > box->max.x) box->max.x = vert->x;
            if (vert->y > box->max.y) box->max.y = vert->y;
            if (vert->z > box->max.z) box->max.z = vert->z;
        }
        arena->control.pos.x = (box->min.x + box->max.x) * 0.5;
        arena->control.pos.y = (box->min.y + box->max.y) * 0.5;
        arena->control.pos.z = (box->min.z + box->max.z) * 0.5;
    }
}



extern byte *light_luts;
extern byte palette_rgb[];

typedef struct ColourTree ColourTree;
extern ColourTree bones_palette_tree;
void COL_GenerateTransparencyLUT(ColourTree *, byte *, int, byte *);
void COL_GeneratePaletteTree(ColourTree *, byte *);
void CreateBonesEffectLuts(void);
void set_palette_range(int, int, byte *);
void fix_mat_lookup(int count, char *names, matdef ***result);
/* finished_material_load is finished_material_load in the Mac symbols. */
/* force_material_load is force_material_load in the Mac symbols. */
void change_alien_arena(alien_data *alien);
void corridor_overlay_free(arena_struct *arena);
void corridor_overlay_load(arena_struct *arena);


extern badguy enemies[80];

void resume_alien(alien_data *a);
void bsp_reset_visibility(arena_struct *arena, int allorupdate);
void free_omats(void);
void sound_unload_set(int count, ssam **samples);
void load_overlay(char *name);
int overlay_load_getleft(void);
int mto_load_arena_chunk(void);
byte *mto_arena_buffer(void);
void arena_register_textures(byte *);


#pragma pack(1)
typedef struct {
    int sound_offset, palette_offset, world_offset, reserved;
    byte textures[1];
} OverlayDirectory;

typedef struct {
    char name[12];
    unsigned short flags, volume;
    int offset, size;
} SoundEntry;

typedef struct {
    int directory_count[2], sample_count;
    byte entries[1];
} OverlaySounds;
#pragma pack()

void sound_load_set(int, byte *, SoundEntry *, ssam **);
void finished_material_load(void)
{
    arena_struct *arena = damp_loc.current_arena;
    OverlayDirectory *overlay;
    alien_data *alien;
    int offset;
    byte *world;

    if (!arena)
        return;

    if (!arena->verts) {
        overlay = (OverlayDirectory *)mto_arena_buffer();
        offset = overlay->palette_offset;
        arena->palette = (byte *)overlay + offset;
        offset = overlay->world_offset;
        world = (byte *)overlay + offset;
        arena_parse_world(world,
                          &arena->nnodes, &arena->ntris, &arena->nverts,
                          &arena->nmats, &arena->matnames, &arena->nodes,
                          &arena->tris, &arena->verts, &arena->pvs);
        bsp_reset_visibility(arena, 1);
        calc_arena_bbox(arena);
    }

    if (damp_loc.arena)
        fix_mat_lookup(damp_loc.arena->nmats, damp_loc.arena->matnames, &damp_loc.arena->matlkup);
    if (damp_loc.arenashow)
        fix_mat_lookup(damp_loc.arenashow->nmats, damp_loc.arenashow->matnames, &damp_loc.arenashow->matlkup);

    if (arena->palette) {
        memcpy(menu_palette + 64 * 3, arena->palette, 3 * damp_loc.palette_count);
        set_palette_range(64, damp_loc.palette_count, arena->palette);
        COL_GeneratePaletteTree(&bones_palette_tree, palette_rgb);
        COL_GenerateTransparencyLUT(&bones_palette_tree, glass_rgba_or_stream_alpha.glass[0], glass_rgba_or_stream_alpha.glass[0][3], light_luts);
        COL_GenerateTransparencyLUT(&bones_palette_tree, glass_rgba_or_stream_alpha.glass[1], glass_rgba_or_stream_alpha.glass[1][3], light_luts + 0x100);
        COL_GenerateTransparencyLUT(&bones_palette_tree, glass_rgba_or_stream_alpha.glass[2], glass_rgba_or_stream_alpha.glass[2][3], light_luts + 0x200);
        COL_GenerateTransparencyLUT(&bones_palette_tree, glass_rgba_or_stream_alpha.glass[3], glass_rgba_or_stream_alpha.glass[3][3], light_luts + 0x300);
        if (damp_loc.sniper && damp_loc.snipergo > 1)
            CreateBonesEffectLuts();
    }

    for (alien = damp_loc.arena->alive_alien; alien; alien = alien->next)
        if (alien->alive)
            resume_alien(alien);

    if (damp_loc.arenashow)
        for (alien = damp_loc.arenashow->alive_alien; alien; alien = alien->next)
            if (alien->alive)
                resume_alien(alien);
}

void force_material_load(void)
{
    arena_struct *arena;
    int i;
    badguy *enemy, *end;

    if (damp_loc.arena && damp_loc.arena != damp_loc.current_arena && (damp_loc.arena->flags & 1))
        arena = damp_loc.arena;
    else if (damp_loc.arenashow && damp_loc.arenashow != damp_loc.current_arena && (damp_loc.arenashow->flags & 1))
        arena = damp_loc.arenashow;
    else {
        finished_material_load();
        return;
    }

    free_omats();
    for (i = 0; i < 16; i++)
        if (damp_loc.ovsounds[i])
            SOUND_StopOne(damp_loc.ovsounds[i]);
    sound_unload_set(16, damp_loc.ovsounds);
    memset(damp_loc.ovsounds, 0, sizeof(damp_loc.ovsounds));

    if (damp_loc.current_arena && arena != damp_loc.current_arena) {
#ifdef MDK_NATIVE /* Free expanded BSP records before reusing the overlay. */
        mem_free(damp_loc.current_arena->nodes, SOURCE, __LINE__);
        damp_loc.current_arena->nodes = NULL;
#endif
        damp_loc.current_arena->verts = NULL;
        damp_loc.current_arena->palette = NULL;
    }

    enemy = enemies;
    end = enemy + 80;
    do {
        if (enemy->overlaid && enemy->objlist) {
/* Original line gap retained for the allocator diagnostic. */



































































































































































































































































































































































































































            mem_free(enemy->objlist, SOURCE, __LINE__);
            enemy->objlist = NULL;
        }
    } while (++enemy != end);

    load_overlay(arena->name);
    material_bytes_left = overlay_load_getleft();
    damp_loc.mat_loading = 1;
    damp_loc.current_arena = arena;
    continue_material_load();
}

void continue_material_load(void)
{
    byte palette[256 * 3];
    OverlayDirectory *overlay;
    OverlaySounds *sounds;
    SoundEntry *entries;
    int first, second, count;

    if (!FIELD(damp_mat_loading))
        return;
    FIELD(damp_mat_loading) = mto_load_arena_chunk();
    if (FIELD(damp_mat_loading))
        return;

    overlay = (OverlayDirectory *)mto_arena_buffer();
    FIELD(g_current_arena)->palette = (byte *)overlay + overlay->palette_offset;
    memcpy(palette, menu_palette, sizeof(palette));
    memcpy(palette + 64 * 3, FIELD(g_current_arena)->palette, 3 * FIELD(g_arena_palette_count));
    set_palette(palette, 3);
    arena_register_textures(overlay->textures);

    if (FIELD(damp_arena))
        fix_mat_lookup(FIELD(damp_arena)->nmats, FIELD(damp_arena)->matnames, &FIELD(damp_arena)->matlkup);
    if (FIELD(damp_arenashow))
        fix_mat_lookup(FIELD(damp_arenashow)->nmats, FIELD(damp_arenashow)->matnames, &FIELD(damp_arenashow)->matlkup);

    overlay = (OverlayDirectory *)mto_arena_buffer();
    sounds = (OverlaySounds *)((byte *)overlay + (overlay->sound_offset + 4));
    first = sounds->directory_count[0];
    second = sounds->directory_count[1];
    count = sounds->sample_count;
    if (count > 16) { /* An oversized sample table prevents corridor startup. */
        debug_error("Too many overlay sounds");
    } else {
        entries = (SoundEntry *)(sounds->entries + 12 * (first + second));
        sound_load_set(count, (byte *)sounds, entries, damp_loc.ovsounds);
        FIELD(corridor_loading) = 1;
    }
}

void continue_skicorr_load(void)
{
    arena_struct *arena;
    int i;
    int zone_digit = (unsigned char)damp_loc.current_arena->name[5];

    if (zone_digit == '3') {
        if (damp_loc.pos.y > 4000)
            zone_digit = '3';
        else zone_digit = '1';
    } else if (zone_digit == '4') {
        if (damp_loc.pos.y > 7664)
            zone_digit = '4';
        else zone_digit = '3';
    } else if (zone_digit == '8' && damp_loc.pos.y <= 18100) {
        zone_digit = '7';
    }

    for (i = 0, arena = arena_list; i < num_arenas; i++, arena++) {
        if (arena->flags & 1) continue;
        else if (arena->verts && (unsigned char)arena->name[6] != zone_digit) {
            if (arena == damp_loc.arenashow)
                damp_loc.arenashow = NULL;
            corridor_overlay_free(arena);
            return;
        }
    }

    for (i = 0, arena = arena_list; i < num_arenas; i++, arena++) {
        if (arena->flags & 1) continue;
        else if (!arena->verts && (unsigned char)arena->name[6] == zone_digit) {
            corridor_overlay_load(arena);
            return;
        }
    }
    finished_material_load();
    damp_loc.corr_loading = 0;
}

void continue_corr_load(void)
{
    arena_struct *arena;
    struct hotspot_struct *hot;
    int i, j;
    
    if (!damp_loc.corr_loading) return;
    if (!damp_loc.current_arena) return;

    for (i = 0, arena = arena_list; i < num_arenas; i++, arena++) {
        if (arena->flags & 1) continue;
        if (arena->verts) {
            hot = damp_loc.current_arena->hotlist;
            for (j = 0; j < damp_loc.current_arena->nhot; j++, hot++)
                if (hot->type == 6 && i == hot->id)
                    break;
            if (j >= damp_loc.current_arena->nhot || i != hot->id) {
                corridor_overlay_free(arena);
                return;
            }
        }
    }

    if (strmatch(damp_loc.current_arena->name, "MEAT_3") ||
        strmatch(damp_loc.current_arena->name, "MEAT_4") ||
        strmatch(damp_loc.current_arena->name, "MEAT_8")) {
        continue_skicorr_load();
        return;
    }

    for (i = 0, arena = arena_list; i < num_arenas; i++, arena++) {
        if (arena->flags & 1) continue;
        if (!arena->verts) {
            hot = damp_loc.current_arena->hotlist;
            for (j = 0; j < damp_loc.current_arena->nhot; j++, hot++)
                if (hot->type == 6 && i == hot->id)
                    break;
            if (j < damp_loc.current_arena->nhot && i == hot->id) {
                corridor_overlay_load(arena);
                return;
            }
        }
    }
    finished_material_load();
    damp_loc.corr_loading = 0;
}

arena_struct *get_arena(char *name)
{
    int i;

    for (i = 0; i < num_arenas; i++)
        if (strmatch(name, arena_list[i].name))
            return &arena_list[i];
    return NULL;
}

void deactivate_arena(arena_struct *arena)
{
    alien_data *alien, *next;

    if (arena) {
        while (arena->chunk.next != (chunk *)&arena->chunk)
            CHUNK_ReleaseChunk(arena->chunk.next);
        for (alien = arena->alive_alien; alien; alien = next) {
            next = alien->next;
            if (alien->alive)
                suspend_alien(alien);
        }
    }
}
/* 00419d00 */
static void activate_arena(arena_struct *arena)
{
    int i;
    struct hotspot_struct *hot;
    arena_struct *neighbor;
    alien_data *alien;

    if (!arena)
        return;

    if (FIELD(damp_arena) == damp_loc.current_arena &&
        (strmatch(damp_loc.current_arena->name, "MEAT_3") ||
         strmatch(damp_loc.current_arena->name, "MEAT_4") ||
         strmatch(damp_loc.current_arena->name, "MEAT_8")))
        damp_loc.corr_loading = 1;

    if (arena->flags & 1)
        force_material_load();
    else
        finished_material_load();

    if (damp_loc.song_overlay != arena && (arena->flags & 2))
        force_song_load(arena);
    if (!arena->matlkup)
        fix_mat_lookup(arena->nmats, arena->matnames, &arena->matlkup);
    if (arena == FIELD(damp_arena))
        play_arena_song(arena);

    if (arena->palette) {
        memcpy(menu_palette + 64 * 3, arena->palette, damp_loc.palette_count * 3);
        set_palette_range(64, damp_loc.palette_count, arena->palette);
        COL_GeneratePaletteTree(&bones_palette_tree, palette_rgb);
        COL_GenerateTransparencyLUT(&bones_palette_tree, glass_rgba_or_stream_alpha.glass[0], glass_rgba_or_stream_alpha.glass[0][3], light_luts);
        COL_GenerateTransparencyLUT(&bones_palette_tree, glass_rgba_or_stream_alpha.glass[1], glass_rgba_or_stream_alpha.glass[1][3], light_luts + 0x100);
        COL_GenerateTransparencyLUT(&bones_palette_tree, glass_rgba_or_stream_alpha.glass[2], glass_rgba_or_stream_alpha.glass[2][3], light_luts + 0x200);
        COL_GenerateTransparencyLUT(&bones_palette_tree, glass_rgba_or_stream_alpha.glass[3], glass_rgba_or_stream_alpha.glass[3][3], light_luts + 0x300);
        if (damp_loc.sniper && damp_loc.snipergo > 1)
            CreateBonesEffectLuts();
    }

    for (i = 0; i < arena->nhot; i++) {
        hot = &arena->hotlist[i];
        if (hot->type == 6) {
            neighbor = &arena_list[hot->id];
            if (neighbor != FIELD(damp_arena) && (neighbor != damp_loc.arenashow || !damp_loc.arenashowon)) {
                for (alien = neighbor->alive_alien; alien; alien = alien->next) {
                    if (alien->alive && (alien->flags & TRANSFER_ON_ACTIVATION) &&
                        (alien->arena == arena || alien->context == arena)) {
                        alien->newarena = arena;
                        change_alien_arena(alien);
                    }
                }
            }
        }
    }
}

void clear_arenashow(void)
{
    if (damp_loc.mat_loading && damp_loc.current_arena == damp_loc.arenashow)
        damp_loc.current_arena = NULL;
    damp_loc.arenashow = NULL;
    damp_loc.arenashowon = 0;
}

void force_load_arena(arena_struct *arena)
{
    arena_struct *previous, *shown;

    if (!arena || arena == damp_loc.current_arena)
        return;

    previous = damp_loc.arena;
    shown = damp_loc.arenashow;
    if (previous != arena && shown != arena) {
        if (!previous)
            damp_loc.arena = arena;
        else
            damp_loc.arenashow = arena;
    }
    if (damp_loc.arena == damp_loc.current_arena &&
        (strmatch(damp_loc.current_arena->name, "MEAT_3") ||
         strmatch(damp_loc.current_arena->name, "MEAT_4") ||
         strmatch(damp_loc.current_arena->name, "MEAT_8")))
        damp_loc.corr_loading = 1;

    if (arena->flags & 1)
        force_material_load();
    else
        finished_material_load();
    if (arena != damp_loc.song_overlay && (arena->flags & 2))
        force_song_load(arena);
    if (!arena->matlkup)
        fix_mat_lookup(arena->nmats, arena->matnames, &arena->matlkup);

    while (damp_loc.mat_loading)
        continue_material_load();
    while (damp_loc.corr_loading)
        continue_corr_load();
    while (damp_loc.song_loading)
        continue_song_load();

    damp_loc.arena = previous;
    damp_loc.arenashow = shown;
}

void wait_for_load(void)
{
    while (damp_loc.mat_loading)
        continue_material_load();
    while (damp_loc.corr_loading)
        continue_corr_load();
    while (damp_loc.song_loading)
        continue_song_load();
}

void show_arena(arena_struct *arena)
{
    if (!arena) {
        clear_arenashow();
        return;
    }

    if (arena == damp_loc.arena) {
        activate_arena(arena);
    } else if (arena != damp_loc.arenashow) {
        damp_loc.arenashow = arena;
        activate_arena(arena);
    }

    while (damp_loc.mat_loading)
        continue_material_load();
    while (damp_loc.corr_loading)
        continue_corr_load();
    while (damp_loc.song_loading)
        continue_song_load();

    damp_loc.arenashowon = 1;
    if (!(arena->flags & 4)) {
        arena_aliens(arena);
        arena->flags |= 4;
    }
}

void show_arenaname(char *name)
{
    char message[100];
    arena_struct *arena;
    int i;

    if (strmatch(name, "NONE")) {
        show_arena(NULL);
        return;
    }
    for (i = 0; i < num_arenas; i++) {
        arena = &arena_list[i];
        if (strmatch(name, arena->name))
            break;
    }
    if (i == num_arenas) {
        sprintf(message, "BSPShow %s not found", name);
        debug_error(message);
    } else {
        show_arena(arena);
    }
}

arena_struct *find_arenaname(char *name)
{
    char message[100];
    arena_struct *arena;
    int i;

    if (!strmatch(name, "NONE")) {
        for (i = 0; i < num_arenas; i++) {
            arena = &arena_list[i];
            if (strmatch(name, arena->name))
                break;
        }
        if (i == num_arenas) {
            sprintf(message, "arena %s not found", name);
            debug_error(message);
        } else {
            return arena;
        }
    }
    return NULL;
}

void load_arenaname(char *name)
{
    arena_struct *arena = find_arenaname(name);

    if (arena && arena != damp_loc.arenashow) {
        damp_loc.arenashow = arena;
        activate_arena(arena);
        damp_loc.arenashowon = 0;
    }
}





void DAMP_LosePickup(int no);
void damp_chaingunsound(int playing);
int partmatch(char *, char *, int);
float atand2pos(float y, float x);
void destroy_alien(alien_data *alien, Point3D *pos, float yaw);
void stats_registeralienkill(alien_data *me);
void create_ricochet(arena_struct *arena, Point3D *pos, char *name, int count, int kind);
Triangle *intersect_bsp_gettri(void);
int BSP_RegisterHit(arena_struct *arena, Triangle *tri, int damage, int hitkind, int hittype, Point3D *hitpos, Point3D *pos, Point3D *lastpos);
float tfire_score(BoundBox *box, Point3D *centre, float best, Point3D *hit, Point3D *origin, float *angle);
static void tfire_gun(void)
{
    alien_data *alien, *next, *target = NULL;
    Point3D best, centre, hit;
    float c, value, best_angle, angle, s, score = -1;
    int part, damage, kind, i, j, super;
    Point3D origin, end;
    arena_struct *arena;
    if (!FIELD(damp_firing) || (FIELD(damp_controlalien) && !(FIELD(draw_flags) & 2))) return;
    origin = damp_loc.pos;
    origin.z += 5.0f;
    if (FIELD(super_chain_ticks) > 0) {
        super = 1;
        FIELD(super_chain_ticks) -= g_timing.ticks;
        if (FIELD(super_chain_ticks) <= 0) {
            for (i = 0; i < player.npickups; ++i)
                if (player.pickups[i].type == 6) {
                    DAMP_LosePickup(i);
                    break;
                }
            FIELD(super_chain_ticks) = 0;
            damp_chaingunsound(1);
        }
        damage = g_timing.ticks * 6;
    } else {
        super = 0;
        damage = g_timing.ticks;
    }
    kind = super ? -2 : -1;
    FIELD(fire_ticks) += damage;
    for (i = 0; i < 2; ++i) {
        if (i == 0) alien = FIELD(damp_arena)->alive_alien;
        else if (FIELD(damp_arenashowon) && FIELD(damp_arenashow)) alien = FIELD(damp_arenashow)->alive_alien;
        else alien = NULL;
        for (; alien; alien = next) {
            next = alien->next;
            if (alien == FIELD(damp_controlalien)) continue;
            if (!alien->alive || !alien->hitpts ||
                (alien->flags & 0x10) || (alien->flags & 0x20)) continue;
            if (alien->flags & 0x2000) {
                for (j = 0; j < alien->model->numobjs; ++j) {
                    if (HIDE_FLAGS(alien) & (1 << j)) continue;
                    if (!partmatch(alien->model->objlist[j].oname, alien->context, alien->idindex)) continue;
                    centre.x = (alien->model->objlist[j].tf_bbox.min.x + alien->model->objlist[j].tf_bbox.max.x) * 0.5;
                    centre.y = (alien->model->objlist[j].tf_bbox.min.y + alien->model->objlist[j].tf_bbox.max.y) * 0.5;
                    centre.z = (alien->model->objlist[j].tf_bbox.min.z + alien->model->objlist[j].tf_bbox.max.z) * 0.5;
                    value = tfire_score(&alien->model->objlist[j].tf_bbox, &centre, score, &hit, &origin, &angle);
                    if (value >= 0.0) {
                        score = value;
                        best_angle = angle;
                        target = alien;
                        best = centre;
                        part = j;
                    }
                }
                if (target != alien) {
                    centre.x = (alien->bbox.min.x + alien->bbox.max.x) * 0.5;
                    centre.y = (alien->bbox.min.y + alien->bbox.max.y) * 0.5;
                    centre.z = (alien->bbox.min.z + alien->bbox.max.z) * 0.5;
                    value = tfire_score(&alien->bbox, &centre, score, &hit, &origin, &angle);
                    if (value >= 0.0) {
                        score = value;
                        target = alien;
                        best = centre;
                        part = -1;
                        best_angle = angle;
                    }
                }
            } else {
                centre.x = (alien->bbox.min.x + alien->bbox.max.x) * 0.5;
                centre.y = (alien->bbox.min.y + alien->bbox.max.y) * 0.5;
                centre.z = (alien->bbox.min.z + alien->bbox.max.z) * 0.5;
                value = tfire_score(&alien->bbox, &centre, score, &hit, &origin, &angle);
                if (value >= 0.0) {
                    score = value;
                    best_angle = angle;
                    target = alien;
                    best = centre;
                    part = -1;
                }
            }
        }
    }
    if (target) {
        alien = target;
        angle = best_angle;
        j = alien->hitFlags;
        alien->hitPart = -1;
        if (part != -1) {
            alien->part_hp[part] -= damage;
            j = 0;
            if (alien->part_hp[part] <= 0) {
                alien->part_hp[part] = 0;
                alien->hitType = 0; alien->hitCount = 0;
                alien->lost_part = alien->hitPart = part + 1;
                alien->hitAngle = angle; alien->hitPitch = 0;
            }
            if (alien->part_max[part] <= 900) {
                FIELD(health_bar_object) = &alien->arena->control;
                FIELD(health_bar_seconds) = 1;
                FIELD(health_bar_object)->alive = 1;
                FIELD(health_bar_object)->hitpts = alien->part_hp[part];
                FIELD(health_bar_object)->max_hp = alien->part_max[part];
            }
        }
        FIELD(on_target_ticks) += g_timing.ticks;
        if (alien->hitpts < INDESTRUCTIBLE_HP) alien->hitpts -= damage;
        if (alien->hitPart == -1) {
            alien->hitType = kind;
            alien->hitAngle = angle; alien->hitPitch = 0;
        }
        if (alien->hitpts <= 0) {
            stats_registeralienkill(alien);
            if (super) {
                sincosd(alien->hitAngle, &s, &c);
                ((AlienMotion *)alien->motion)->vel.x += c * 20.0f;
                ((AlienMotion *)alien->motion)->vel.y += s * 20.0f;
            }
            destroy_alien(alien, &best, (double)(angle + 180.0f));
        } else {
            sincosd(angle, &s, &c);
            if (part == -1) {
                c *= (float)((alien->bbox.max.x - alien->bbox.min.x) * 0.5);
                s *= (alien->bbox.max.y - alien->bbox.min.y) * 0.5;
                if (alien->max_hp <= 900) {
                    FIELD(health_bar_object) = alien;
                    FIELD(health_bar_seconds) = 1;
                }
            } else {
                c *= (float)((alien->model->objlist[part].tf_bbox.max.x - alien->model->objlist[part].tf_bbox.min.x) * 0.5);
                s *= (float)((alien->model->objlist[part].tf_bbox.max.y - alien->model->objlist[part].tf_bbox.min.y) * 0.5);
            }
            best.x -= c; best.y -= s;
            create_ricochet(alien->arena, &best, alien->hitsound, 1, j);
        }
        return;
    }
    sincosd(FIELD(damp_vpn), &s, &c);
    end.x = damp_loc.pos.x + c * 150.0f;
    end.y = damp_loc.pos.y + s * 150.0f;
    end.z = origin.z;
    arena = FIELD(damp_arena);
    if (arena && intersect_bsp(&origin, &end, arena->nodes, arena->tris, arena->verts, &hit)) {
        hit.x -= c; hit.y -= s;
        {
            Triangle *tri = intersect_bsp_gettri();
            if (BSP_RegisterHit(arena, tri, damage, 2, kind, &origin, &end, &hit) & 1)
                create_ricochet(arena, &hit, NULL, 1, 2);
            else
                create_ricochet(arena, &hit, NULL, 1, 1);
        }
        return;
    }
    arena = FIELD(damp_arenashow);
    if (!arena || FIELD(damp_mat_loading) || !intersect_bsp(&origin, &end, arena->nodes, arena->tris, arena->verts, &hit)) return;
    hit.x -= c; hit.y -= s;
    {
        Triangle *tri = intersect_bsp_gettri();
        if (BSP_RegisterHit(arena, tri, damage, 2, kind, &origin, &end, &hit) & 1)
            create_ricochet(arena, &hit, NULL, 1, 2);
        else
            create_ricochet(arena, &hit, NULL, 1, 1);
    }
}

float tfire_score(BoundBox *box, Point3D *centre, float best, Point3D *hit,
                  Point3D *origin, float *angle)
{
    arena_struct *arena;
    float target_size, distance, dy, dx, dz, delta, score, limit;
    target_size = DISTANCE(&box->min, &box->max);
    if (target_size < 10.0f) target_size = 10.0f;
    distance = DISTANCE(origin, centre);
    if (distance > target_size + 140.0f) return -1;
    dx = centre->x - origin->x;
    dy = centre->y - origin->y;
    *angle = atand2pos(dy, dx);
    delta = *angle - damp_loc.vpn;
    while (delta < 0) delta += 360.0f;
    while (delta >= 360.0f) delta -= 360.0f;
    limit = (target_size - 2.0f) * 90.0f / (target_size - 2.0f + distance);
    if (delta > limit && delta < 360.0f - limit) return -1;
    dz = centre->z - damp_loc.pos.z;
    score = dx*dx + dy*dy + dz*4.0f*dz;
    if (score > best && best >= 0.0) return -1;
    arena = damp_loc.arena;
    if (BSP_HIT(arena, origin, centre, hit)) return -1;
    arena = damp_loc.arenashow;
    if (arena && !damp_loc.mat_loading && BSP_HIT(arena, origin, centre, hit))
        return -1;
    return score;
}









void present_indexed_frame(byte *);
void draw_anim(int, int, byte *);
void draw_scan(const byte *);
void LevelFree(void *, char *, unsigned short);
void sound_unload_set(int count, ssam **samples);
void sound_free_overlay(void);
void reset_level_sounds(void);
void sound_free_base1(void);
void options_init_fx(void);
void Draw3DLine(float ax, float ay, float az, float bx, float by, float bz);
void draw_line_3d(Point3D2D *a, Point3D2D *b, int color);
void BonesEffectAddPoint(int, int, int, short **);



void sound_load_base1_level(char *name);
void sound_load_base2_levelx(char *name, char *base);
void sound_load_ovinit(char *name, char *alias);

void trav_init_sounds(void)
{
    char path[256], a[12], b[12];
    int level = level_order[FIELD(level_index)];

    memset(&traverse_sounds, 0, sizeof(traverse_sounds));
    sprintf(path, "%s\\TRAVERSE.sni", FIELD(travname));
    sound_load_base1_level(path);
    sprintf(path, "%s\\LEVEL%d\\LEVEL%ds.sni", FIELD(travname), level, level);
    sound_load_base2_levelx(path, "tlevel.sni");
    sprintf(path, "%s\\LEVEL%d\\LEVEL%do.sni", FIELD(travname), level, level);
    sound_load_ovinit(path, "tlevel.sno");
    traverse_sounds.sniper_shot_sample = SOUND_Lookup("SNIPERSHOT");
    traverse_sounds.scope_in = SOUND_Lookup("SNIPERON");
    traverse_sounds.scope_out = SOUND_Lookup("SNIPEROFF");
    traverse_sounds.breath_sample = SOUND_Lookup("BREATH");
    traverse_sounds.chaingun_sample = SOUND_Lookup("MULTIFIRE");
    traverse_sounds.super_chaingun_sample = SOUND_Lookup("GATTFIRE");
    traverse_sounds.rico1_sample = SOUND_Lookup("RICO1");
    traverse_sounds.rico2_sample = SOUND_Lookup("RICO2");
    traverse_sounds.rico3_sample = SOUND_Lookup("RICO3");
    traverse_sounds.alarm_sample = SOUND_Lookup("ALERT");
    traverse_sounds.alien_die_sample = SOUND_Lookup("ALDIE");
    traverse_sounds.chute_start = SOUND_Lookup("CHUTEOUT");
    traverse_sounds.chute_stop = SOUND_Lookup("CHUTEIN");
    traverse_sounds.chute_loop = SOUND_Lookup("CHUTEON");
    traverse_sounds.land_sound = SOUND_Lookup("LAND");
    traverse_sounds.footstep1 = SOUND_Lookup("FOOT1");
    traverse_sounds.footstep2 = SOUND_Lookup("FOOT2");
    traverse_sounds.footstep3 = SOUND_Lookup("FOOT3");
    traverse_sounds.footstep4 = SOUND_Lookup("FOOT4");
    traverse_sounds.explosion_sound = SOUND_Lookup("EXPLODE");
    traverse_sounds.grunt_fire_sample = SOUND_Lookup("GRUNTFIRE");
    traverse_sounds.health_sound = SOUND_Lookup("APPLE");
    traverse_sounds.cow_sound = SOUND_Lookup("COW");
    traverse_sounds.droid_sound = SOUND_Lookup("DUMMY");
    traverse_sounds.reload_sample = SOUND_Lookup("SNIPRELD");
    traverse_sounds.runner_sample = SOUND_Lookup("RUNNER");
    traverse_sounds.fan_sample = SOUND_Lookup("FAN");
    traverse_sounds.twister_sound = SOUND_Lookup("TORNADO");
    traverse_sounds.airstrike_error_sound = SOUND_Lookup("RASPBER");
    traverse_sounds.zoom_begin_sample = SOUND_Lookup("ZOOMBEG");
    traverse_sounds.sniper_lock_sample = SOUND_Lookup("ZOOM");
    traverse_sounds.wmib_sound = SOUND_Lookup("WMIB");
    traverse_sounds.bone_sound = SOUND_Lookup("BONES");
    traverse_sounds.pickup_sound = SOUND_Lookup("COLLECT");
    cmdtab_get_arena_info("C", a, b);
    if (*a) traverse_sounds.default_song_a = SOUND_Lookup(a);
    if (*b) traverse_sounds.default_song_b = SOUND_Lookup(b);
}





void traversal_setdefaults(void)
{
    FIELD(scope_view) = 0;
    FIELD(drawscreen) = 1;
    GAME_STATE.tri_is_floor = 0;
    FIELD(camera_noroll) = 1;
    memset(&camera, 0, sizeof(camera));
    VIEW.width = 2.4f;
    VIEW.vpn_zang = 4;
    VIEW.zoff = 0;
    memset(&damp_loc, 0, sizeof(damp_loc));
    damp_loc.enemies = 1;
    damp_loc.gravity = 1;
    damp_loc.enable_control = 1;
    damp_loc.bullet_hyst = 999;
    damp_loc.active = -101;
    damp_loc.pivot_distance = 8;
    damp_loc.pivot_height = 4.5f;
    damp_loc.shake_lx[0] = damp_loc.shake_lx[1] = 20;
    damp_loc.shake_ly[0] = damp_loc.shake_ly[1] = 60;
    damp_loc.shakesize = 0;
    damp_loc.cheats_used = 0;
    player.load_time = 0;
    player.nbullets_loaded = 3;
    player.bullets_loaded = player.bullets_selected = 0;
}


#include "loading.h"
#include "mdkfile.h"
#include "archive.h"
#include "keys.h"
#include <stdlib.h>


extern int g_sky_top_color, g_sky_bottom_color, g_sky_height, g_sky_wrap_width;
extern int g_sky_horizon_row, g_sky_offset, sky_texture_offset;
extern int secondary_top, secondary_bottom, sky_texture_shifted;
extern alien_data aliens[400], *free_alien;
extern Fan fans[32], *free_fan;





extern char *thudnames[21];
void load_mats_levelx_mem(char *, char *, Allocate);
void load_overlay_init(char *name, char *alias);
void read_bin_file_levelx_mem_size(const char *, const char *, byte **, Allocate, int *);
void CHUNK_Init(void);
byte *cmdtab_get_obtab(void);
void setup_all_ob(byte *, byte *, int, badguy *);
byte *cmdtab_get_arena_control(char *name);
static void fix_connect(void);
void binfile_get_file(char *, byte **);
void binfile_get_abb(char *, byte **);
void HUD_ReadBitmaps(char **);
void read_damp_anims(void);
void read_pickup_anims(void);






#define DTI_SECTION(i) (level_dti + ((int *)level_dti)[i])
#define EXTEND_COLOUR(v) do { (v) |= (v) << 8; (v) |= (v) << 16; } while (0)
/* Reads the DTI sections through one cursor; workptr, an and hn are the PS1 locals' names. */
static void traversal_load(void)
{
    char path[256];
    int red, green, blue;
    Point3D *payload;
    byte *workptr;
    int hn;
    byte *record;
    arena_struct *arena;
    int i, j, k;
    int step, total;
    int an, level, arenaIndex;
    char name[32];
    byte palette[768];

    switch (FIELD(skill)) {
    case 0: FIELD(town_ticks) = FIELD(town_duration) = FIELD(last_time_left) = 81000; break;
    case 1: FIELD(town_ticks) = FIELD(town_duration) = FIELD(last_time_left) = 54000; break;
    case 2: FIELD(town_ticks) = FIELD(town_duration) = FIELD(last_time_left) = 36000; break;
    }
    level = level_order[FIELD(level_index)];
    loading.active = 1;
    loading.text = "LOAD_MSG";
    sprintf(path, "MISC\\LOAD_%d.LBB", level);
    read_bin_lbm_cd(path, &loading.pict_width, &loading.pict_height, &loading.pict, palette);
    setPalette(palette);
    step = 0;
    total = 13;
    loading_update_one(step, total);
    sprintf(path, "%s\\LEVEL%d\\LEVEL%dS.MTI", FIELD(travname), level, level);
    load_mats_levelx_mem(path, "TLEVEL.MTI", (Allocate)memblock_level);
    loading_update_one(++step, total);
    sprintf(path, "%s\\TRAVSPRT.BNI", FIELD(travname));
    binfile_init_level(path);
    loading_update_one(++step, total);
    sprintf(path, "%s\\LEVEL%d\\LEVEL%d.CMI", FIELD(travname), level, level);
    read_bin_file_levelx_mem_size(path, "TLEVEL.CMI", &command_table, (Allocate)memblock_level, &cmi_bytes);
    loading_update_one(++step, total);
    trav_init_sounds();
    loading_update_one(++step, total);
    sprintf(path, "%s\\LEVEL%d\\LEVEL%d.DTI", FIELD(travname), level, level);
    read_bin_file_levelx_mem(path, "TLEVEL.DTI", &level_dti, (Allocate)memblock_level);
    loading_update_one(++step, total);
    sprintf(path, "%s\\LEVEL%d\\LEVEL%dO.MTO", FIELD(travname), level, level);
    load_overlay_init(path, "TLEVEL.mto");
    loading_update_one(++step, total);

    workptr = DTI_SECTION(7);
    damp_loc.palette_count = *(int *)workptr;
    map_palette = workptr + 4;
    map_palette[0] = map_palette[1] = map_palette[2] = 0;

    workptr = DTI_SECTION(4);
    an = *(int *)workptr; workptr += 4;
    damp_loc.pos.x = *(float *)workptr; workptr += 4;
    damp_loc.pos.y = *(float *)workptr; workptr += 4;
    damp_loc.pos.z = *(float *)workptr; workptr += 4;
    FIELD(damp_vpn) = *(float *)workptr; workptr += 4;
    g_sky_top_color = *(int *)workptr; workptr += 4;
    g_sky_bottom_color = *(int *)workptr; workptr += 4;
    g_sky_horizon_row = *(int *)workptr; workptr += 4;
    g_sky_offset = *(int *)workptr; workptr += 4;
    g_sky_wrap_width = *(int *)workptr; workptr += 4;
    g_sky_height = *(int *)workptr; workptr += 4;
    secondary_top = *(int *)workptr; workptr += 4;
    secondary_bottom = *(int *)workptr; workptr += 4;
    sky_texture_offset = (g_sky_wrap_width + 4) * g_sky_height;
    EXTEND_COLOUR(g_sky_top_color);
    EXTEND_COLOUR(g_sky_bottom_color);
    if (secondary_top > 0) {
        sky_texture_shifted = 1;
        EXTEND_COLOUR(secondary_top);
        EXTEND_COLOUR(secondary_bottom);
    } else sky_texture_shifted = 0;

    /* The DTI supplies RGBA as four integers. The lookup table takes BGRA bytes. */
    for (i = 0; i < 4; ++i) {
        red = *(int *)workptr; workptr += 4;
        green = *(int *)workptr; workptr += 4;
        blue = *(int *)workptr; workptr += 4;
        k = *(int *)workptr; workptr += 4;
        glass_rgba_or_stream_alpha.glass[i][0] = blue;
        glass_rgba_or_stream_alpha.glass[i][3] = k;
        glass_rgba_or_stream_alpha.glass[i][1] = green;
        glass_rgba_or_stream_alpha.glass[i][2] = red;
    }
    damp_loc.lastloc = damp_loc.pos;

    record = DTI_SECTION(6);
    num_arenas = *(int *)record;
    record += 4;
    arena_list = memblock_level(num_arenas * sizeof(arena_struct));
    memset(arena_list, 0, num_arenas * sizeof(arena_struct));
    FIELD(damp_arena) = &arena_list[an];
    CHUNK_Init();
    loading_update_one(++step, total);
    for (arenaIndex = 0; arenaIndex < num_arenas; ++arenaIndex) {
        arena = &arena_list[arenaIndex];
        arena->chunk.next = arena->chunk.prev = (chunk *)&arena->chunk;
        arena->chunk.arena = arena;
        memcpy(arena->name, record, 8);
        record += 8;
        arena->tfvertbase = NULL;
        arena->palette = NULL;
        workptr = level_dti + *(int *)record;
        record += 4;
        arena->nhot = *(int *)workptr;
        arena->hotlist = (struct hotspot_struct *)(workptr + 4);
        arena->normalzang = *(float *)record;
        record += 4;
        if (arena->name[0] != 'c' && arena->name[0] != 'C') arena->flags |= ARENA_OVERLAY | ARENA_MUSIC;
    }
    loading_update_one(++step, total);

    memset(enemies, 0, sizeof(enemies));
    memset(aliens, 0, sizeof(aliens));
    for (j = 0; j < LAST_ALIEN_SLOT; ++j)
        aliens[j].next = &aliens[j + 1];
    free_alien = aliens;
    memset(bullets, 0, sizeof(bullets));
    memset(fans, 0, sizeof(fans));
    for (j = 0; j < 31; ++j)
        fans[j].next = &fans[j + 1];
    free_fan = fans;

    setup_all_ob(command_table, cmdtab_get_obtab(), 80, enemies);
    for (i = 0; i < 80; ++i) {
        sprintf(name, "%sD", enemies[i].ename);
        for (j = 0; j < 80; ++j)
            if (strmatch(name, enemies[j].ename)) break;
        if (j != 80) enemies[i].debris = &enemies[j];
    }

    for (an = 0; an < num_arenas; ++an) {
        arena = &arena_list[an];
        for (hn = 0; hn < arena->nhot; ++hn) {
            struct hotspot_struct *hot = &arena->hotlist[hn];
            /* Generators and pickups store the model name in the max point. */
            payload = &hot->max;
            if (hot->type == 2) {
                char *namptr = (char *)payload;
                for (k = 0; k < 80; ++k)
                    if (strmatch(namptr, enemies[k].ename)) break;
                if (k == 80) {
                    char msg[80];
                    sprintf(msg, "HotGen %s not found", namptr);
                    debug_error(msg);
                } else hot->id |= k << 16;
            } else if (hot->type == 4) {
                for (k = 0; k < 80; ++k)
                    if (strmatch((char *)payload, enemies[k].ename)) break;
                if (k == 80) {
                    char msg[80];
                    sprintf(msg, "HotPick %s not found", (char *)payload);
                    debug_error(msg);
                } else hot->id = k;
            }
        }
    }

    for (an = 0; an < num_arenas; ++an) {
        arena = &arena_list[an];
        arena->control.model = enemies;
        arena->control.arena = arena;
        arena->control.cmdptr = cmdtab_get_arena_control(arena->name);
    }

    fix_connect();
    loading_update_one(++step, total);
    {
        byte *sky = DTI_SECTION(8);
        g_sky_pixels = sky;
    }
    loading_update_one(++step, total);

    binfile_get_raw("SNIPERS1", &scope_main_bitmap);
    binfile_get_file("SNIPERS2", &scope_overlay);
    binfile_get_abb("SNIPERGA", (byte **)&bullet_camera_anim);
    HUD_ReadBitmaps(thudnames);
    loading_update_one(++step, total);
    read_damp_anims();
    read_pickup_anims();
    loading_update_one(++step, total);

    binfile_get_abb("BOMBTARG", (byte **)&bomb_target);
    binfile_get_abb("CROSS", (byte **)&scope_target_anim);
    binfile_get_raw("H150_I", (byte **)&healthIdle);
    binfile_get_raw("H150_R", (byte **)&healthRun);
    binfile_get_raw("SW_THUMP", (byte **)&thumperAnim);
    binfile_get_raw("SW_DUM_M", (byte **)&holoAnim);
    binfile_get_raw("SW_DUM_I", (byte **)&holodamp_inflate_anim);
    binfile_get_raw("SW_INTER", (byte **)&wmibAnim);
    binfile_get_raw("SW_NUKE", (byte **)&nukeAnim);
    binfile_get_raw("X_STRIKB", (byte **)&strikeAnim);

    if (FIELD(effects_detail))
        binfile_get_bmsz("BHOLE", &hole_width, &hole_height, &hole_pixels, &hole_bitmap);
    else binfile_get_bmsz("BHOLE2", &hole_width, &hole_height, &hole_pixels, &hole_bitmap);
    loading_update_one(++step, total);
    loading.active = 0;

















































































































































































































































































































































    mem_free(loading.pict, SOURCE, __LINE__);
}

extern int traversal_timer;
#include "control_data.h"
#include "mouse.h"
void setup_material_textures(int);
void FlushMessageQueue(void);
void STREAMER_InitStreamers(void);
void texture_start_level(void);
void load_overlay_alloc(void);
void zap_framerate(Timing *);
void gfx_fadeout(int steps);
void trav_damp_collide(void);
void wait_for_key_release(void);
void explosion_textures_init(void);
void sky_setup(void);
void backdrop_setup(void);
void CHUNK_InitBlits(void);
void init_sprite_texture(void);

void traversal_init(int flags)
{
    setup_material_textures(0);
    eventState = 0;
    FIELD(game_state) = 3;
    FlushMessageQueue();
    memblock_reset_level();
    alternate_target = 0;
    srand(12345);
    traversal_timer = 0;
    climb = 0;
    fall_pitch = 0;
    light_luts = memblock_level(2048);
    STREAMER_InitStreamers();
    traversal_setdefaults();
    traversal_load();
    texture_start_level();
    load_overlay_alloc();
    FIELD(sky_mode) = 0;
    FIELD(drawscreen) = 1;
    zap_framerate(&g_timing);
    if (flags & 1) gfx_fadeout(32);
    clearVideo();
    memcpy(menu_palette + 64 * 3, map_palette + 192, 576);
    resetPalette(); /* The third glass table takes its weight from green instead of alpha. */
    COL_GeneratePaletteTree(&bones_palette_tree, palette_rgb);
    COL_GenerateTransparencyLUT(&bones_palette_tree, glass_rgba_or_stream_alpha.glass[0], glass_rgba_or_stream_alpha.glass[0][3], light_luts + 0);
    COL_GenerateTransparencyLUT(&bones_palette_tree, glass_rgba_or_stream_alpha.glass[1], glass_rgba_or_stream_alpha.glass[1][3], light_luts + 256);
    COL_GenerateTransparencyLUT(&bones_palette_tree, glass_rgba_or_stream_alpha.glass[2], glass_rgba_or_stream_alpha.glass[2][1], light_luts + 512);
    COL_GenerateTransparencyLUT(&bones_palette_tree, glass_rgba_or_stream_alpha.glass[3], glass_rgba_or_stream_alpha.glass[3][3], light_luts + 768);
    if (!(flags & 2)) {
        show_arena(damp_loc.arena);
        if (damp_loc.arenashow) activate_arena(damp_loc.arenashow);
        damp_loc.lastloc = damp_loc.pos;
        trav_damp_collide();
    }
    wait_for_key_release();
    memset(&keyinput, 0, sizeof(keyinput));
    FIELD(input_active) = 0;
    memset(&mouse, 0, sizeof(mouse));
    memset(&keys, 0, sizeof(keys));
    zap_framerate(&g_timing);
    set_palette(palette_rgb, 4);
    setup_material_textures(3);
    explosion_textures_init();
    sky_setup();
    backdrop_setup();
    CHUNK_InitBlits();
    init_sprite_texture();
}

void traversal_resume(void)
{
    if (damp_loc.sniper && damp_loc.snipergo) {
        write_palette(0, 256, menu_palette);
        present_indexed_frame(scope_main_bitmap);
        SOUND_SpotEffectOne(traverse_sounds.breath_sample, 0);
    }
}

void destroy_alien_quiet(alien_data *alien);

void force_teleport(arena_struct *arena, float x, float y, float z, float vpn)
{
    int i, j, corridor;
    arena_struct *a, *corridor_arena;
    struct hotspot_struct *hot;

    if (damp_loc.controlalien) destroy_alien_quiet(damp_loc.controlalien);
    damp_loc.pos.x = x;
    damp_loc.pos.y = y;
    damp_loc.pos.z = z;
    damp_loc.vpn = vpn;
    damp_loc.lastloc = damp_loc.pos;
    FIELD(sky_mode) = 0;
    FIELD(damp_arena) = arena;
    corridor = !(arena->flags & 1);
    if (corridor && !arena->verts) {
        for (i = num_arenas - 1; i >= 0; --i) {
            a = &arena_list[i];
            if (!(a->flags & 1)) continue;
            else {
                for (j = 0, hot = a->hotlist; j < a->nhot; ++j, ++hot) {
                    if (hot->type != 6) continue;
                    if (&arena_list[hot->id] == arena) break;
                }
                if (j < a->nhot) break;
            }
        }
        if (i >= 0) {
            FIELD(damp_arenashow) = a;
            damp_loc.arenashowon = 0;
            activate_arena(a);
            for (i = 0, corridor_arena = arena_list; i < num_arenas; ++i, ++corridor_arena) {
                if (corridor_arena->flags & 1) continue;
                if (!corridor_arena->verts) continue;
                hot = damp_loc.current_arena->hotlist;
                for (j = 0; j < damp_loc.current_arena->nhot; ++j, ++hot)
                    if (hot->type == 6 && i == hot->id) break;
                if (j < damp_loc.current_arena->nhot && i == hot->id) continue;
                corridor_overlay_free(corridor_arena);
            }
        }
        corridor_overlay_load(arena);
    }
    if (!corridor) {
        clear_arenashow();
        clearVideo();
        show_arena(FIELD(damp_arena));
    }
    while (FIELD(damp_mat_loading)) continue_material_load();
    while (damp_loc.corr_loading) continue_corr_load();
    while (damp_loc.song_loading) continue_song_load();
    if (corridor) {
        clearVideo();
        show_arena(FIELD(damp_arena));
    }
    trav_damp_collide();
}
/* These tests track crossings in the horizontal plane. */
#define CROSSES(a,b,k) (((a) < (k)) ^ ((b) < (k)))
#define SPANS(a,b,lo,hi,op) (((a) >= (lo) && (a) op (hi)) || \
                             CROSSES(a,b,lo) || CROSSES(a,b,hi))
#define HOT_XY(h) (((damp_loc.pos.x >= (h)->area.min.x && damp_loc.pos.x <= (h)->area.max.x) || \
                   CROSSES(damp_loc.lastloc.x,damp_loc.pos.x,(h)->area.min.x) || \
                   CROSSES(damp_loc.lastloc.x,damp_loc.pos.x,(h)->area.max.x)) && \
                   SPANS(damp_loc.pos.y,damp_loc.lastloc.y,(h)->area.min.y,(h)->area.max.y,<=))

void check_hot(void)
{
    int count = damp_loc.arena->nhot;
    struct hotspot_struct *hot = damp_loc.arena->hotlist;
    arena_struct *next;
    for (; count > 0; --count, ++hot) {
        if (hot->type == 1) {
            if (HOT_XY(hot)) {
                if (hot->id == -1) clear_arenashow();
                else show_arena(&arena_list[hot->id]);
            }
        } else if (hot->type == 3) {
            if (HOT_XY(hot)) {
                if (hot->id == -1) clear_arenashow();
                else {
                    next = &arena_list[hot->id];
                    if (next != damp_loc.arenashow) {
                        damp_loc.arenashow = next;
                        activate_arena(damp_loc.arenashow);
                        damp_loc.arenashowon = 0;
                    }
                }
            }
        }
    }
}
static void fix_connect(void)
{
    int i, j, k, l, found;
    arena_struct *a, *b;
    struct hotspot_struct *h, *other;
    for (i = 0; i < num_arenas; ++i) {
        a = &arena_list[i];
        for (j = 0; j < a->nhot; ++j) {
            h = &a->hotlist[j];
            if (h->type != HOT_CONNECT || h->id < CONNECT_ID_BASE) continue;
            found = 0;
            for (k = 0; k < num_arenas; ++k) {
                if (i == k) continue;
                b = &arena_list[k];
                for (l = 0; l < b->nhot; ++l) {
                    other = &b->hotlist[l];
                    if (other->type != 6 || other->id < CONNECT_ID_BASE || h->id != other->id) continue;
                    if (h->area.min.x != other->area.min.x || h->area.min.y != other->area.min.y ||
                        h->area.min.z != other->area.min.z || h->area.max.x != other->area.max.x ||
                        h->area.max.y != other->area.max.y || h->area.max.z != other->area.max.z) {
                        char msg[100];
                        sprintf(msg, "Mismatched connect coords %s,%s : connect_%d", a->name, b->name, h->id-CONNECT_ID_BASE);
                        debug_error(msg);
                        h->type = other->type = 0; /* Disable both spots and leave found clear. */
                        break;
                    }
                    if ((h->param == 0 && other->param != 1) ||
                        (h->param == 1 && other->param != 0) ||
                        (h->param == 2 && other->param != 3) ||
                        (h->param == 3 && other->param != 2) ||
                        (h->param == 6 && other->param != 7) ||
                        (h->param == 7 && other->param != 6) ||
                        (h->param == 4 && other->param != 5) ||
                        (h->param == 5 && other->param != 4)) {
                        char msg[100];
                        sprintf(msg, "Mismatched connect type %s,%s : connect_%d", a->name, b->name, h->id-CONNECT_ID_BASE);
                        debug_error(msg);
                        if (h->param == 0) other->param = 1;
                        if (h->param == 1) other->param = 0;
                        if (h->param == 2) other->param = 3;
                        if (h->param == 3) other->param = 2;
                        if (h->param == 6) other->param = 7;
                        if (h->param == 7) other->param = 6;
                        if (h->param == 4) other->param = 5;
                        if (h->param == 5) other->param = 4;
                    }
                    h->id = k;
                    other->id = i;
                    found = 1;
                    break;
                }
                if (found) break;
            }
            if (!found) {
                char msg[100];
                sprintf(msg, "Unmatched connect %s : connect_%d", a->name, h->id-1000);
                debug_error(msg);
                h->type = 0;
            }
        }
    }
}

#define THROUGH_X SPANS(end->x,start->x,hot->area.min.x,hot->area.max.x,<=)
#define THROUGH_Y SPANS(end->y,start->y,hot->area.min.y,hot->area.max.y,<=)
#define THROUGH_Z SPANS(end->z,start->z,hot->area.min.z-5,hot->area.max.z,<=)

/* check_connect (Mac, PS1 TRAVERSE.CPP:3886). Locals and their order are those of the PS1 symbols; the loop and the
   `if (...) continue;` statements are those of the Aug-1996 demo and of the PS1 line table. */
arena_struct *check_connect(arena_struct *arena, Point3D *start, Point3D *end)
{
    struct hotspot_struct *hot;
    int nhot;
    float nz;

    for (nhot = arena->nhot, hot = arena->hotlist; nhot > 0; nhot--, hot++) {
        if (hot->type != HOT_CONNECT) continue;
        if (hot->param == 0) {
            if (!THROUGH_Z || !THROUGH_Y) continue;
            if (end->x < hot->area.min.x && start->x >= hot->area.min.x) return &arena_list[hot->id];
        } else if (hot->param == 1) {
            if (!THROUGH_Z || !THROUGH_Y) continue;
            if (end->x > hot->area.min.x && start->x <= hot->area.min.x) return &arena_list[hot->id];
        } else if (hot->param == 2) {
            if (!THROUGH_Z || !THROUGH_X) continue;
            if (end->y < hot->area.min.y && start->y >= hot->area.min.y) return &arena_list[hot->id];
        } else if (hot->param == 3) {
            if (!THROUGH_Z || !THROUGH_X) continue;
            if (end->y > hot->area.min.y && start->y <= hot->area.min.y) return &arena_list[hot->id];
        } else if (hot->param == 6) {
            if (!THROUGH_X || !THROUGH_Y) continue;
            if (end->z < hot->area.min.z-0.5 && start->z >= hot->area.min.z-0.5) return &arena_list[hot->id];
        } else if (hot->param == 7) {
            if (!THROUGH_X || !THROUGH_Y) continue;
            if (end->z > hot->area.min.z-0.5 && start->z <= hot->area.min.z-0.5) return &arena_list[hot->id];
        } else if (hot->param == 5) {
            if (!THROUGH_Z || !THROUGH_X || !THROUGH_Y) continue;
            nz = (end->x-hot->area.min.x)*(hot->area.max.y-hot->area.min.y) - (end->y-hot->area.min.y)*(hot->area.max.x-hot->area.min.x);
            if (nz > 0) return &arena_list[hot->id];
        } else {
            if (!THROUGH_Z || !THROUGH_X || !THROUGH_Y) continue;
            nz = (end->x-hot->area.min.x)*(hot->area.max.y-hot->area.min.y) - (end->y-hot->area.min.y)*(hot->area.max.x-hot->area.min.x);
            if (nz < 0) return &arena_list[hot->id];
        }
    }
    return NULL;
}
void sniper_forceout(void);
void find_hit(Point3D *p1, Point3D *p2, alien_data *alien, int *aobjindx, int *atriindx);

void trav_damp_collide(void)
{
    Point3D bottom, top;
    int mask = 0, part, face;
    alien_data *alien, *platform;
    top = damp_loc.pos;
    damp_loc.collis.flag_bits &= ~2;
    bottom = top;
    top.z += 3.0;
    bottom.z -= 3.0;
    damp_loc.collis.alplat = NULL;
    if (damp_loc.alienplat && !(damp_loc.alienplat->flags & PLATFORM_LOCK) && damp_loc.platlocked) {
        sniper_forceout();
        damp_loc.platlocked = 0;
    }
    if (damp_loc.alienplat && damp_loc.platlocked) {
        damp_loc.collis.alplat = damp_loc.alienplat;
        damp_loc.collis.alplatheight = damp_loc.alienplat->pos.z + damp_loc.collis.platlockheight;
        damp_loc.collis.flag_bits |= 2;
        damp_loc.collis.alplatobj = damp_loc.platform_mask;
        return;
    }
    platform = NULL;
    for (alien = damp_loc.arena->alive_alien; alien; alien = alien->next) {
        if (!alien->alive) continue;
        if (alien->hitpts && !(alien->flags & 0x10) && (alien->flags & 0x100)) {
            find_hit(&top, &bottom, alien, &part, &face);
            if (part >= 0) {
                mask = 1 << part; /* The signed part-bit expression can reach bit 31 under the PC compiler. */
                platform = alien;
            }
        }
    }
    if (platform) {
        damp_loc.collis.alplat = platform;
        damp_loc.collis.flag_bits |= 2;
        damp_loc.collis.alplatheight = bottom.z;
        damp_loc.collis.platlockheight = bottom.z - platform->pos.z;
        damp_loc.collis.alplatobj = mask;
    } else {
        damp_loc.alienplat = NULL;
        if (damp_loc.platlocked) {
            sniper_forceout();
            damp_loc.platlocked = 0;
        }
    }
}


void draw_target(void)
{
    draw_anim(299, 219, (byte *)scope_target_anim + scope_target_anim->offset[0]);
    if (damp_loc.bullet_hyst < 999) /* The scope target hysteresis advances during the draw pass. */
        damp_loc.bullet_hyst++;
}

/* Canonical hold 0041d4a8. No recorded caller. */
byte *current_scope_bitmap(void)
{
    if (FIELD(game_state) == 3 && damp_loc.snipergo && FIELD(scope_view)) return scope_main_bitmap;
    return NULL;
}

extern int damp_sliding;
extern int code_pending, cheat_mask;

extern char diagnostic_buffer[], bsp_message[];




extern unsigned flash_colour;
void muse_action(void);
void MDK_UpdateGameTimer(void);
void fade_in(int, byte *);
void snapshot_scope(byte *);
void tmove_damp(void);
void tmove_aliens(arena_struct *arena);
void clear_dead_aliens(arena_struct *arena);
void tcmd_alien(alien_data *alien);
unsigned timer_now(void);
void ENDLEV_Run(void);
void ENDLEV_Init(Point3D *cpos);
void CHUNK_ProcessChunkList(arena_struct *arena);
void FAN_HandleFans(arena_struct *arena);
void set_stereo_distance(int);
void draw_view(int, arena_struct *, arena_struct *);
void draw_visible_arenas(arena_struct *, arena_struct *);
void draw_status(void);
void draw_sniper_overlay(void);
void draw_sniper_bullets(void);
void HandleAirstrikeTargetGFX(void);
void timer_display(int);
unsigned *TIMER_GetTimer(char *name);
void gf_text(int clr, int x, int y, char *text);
void palette_flash(int,int);
void draw_disabled_box(byte *luts, int x, int y, int width, int height);
void present_overlay(void);

void check_passwords(void);
void traversal_action(void)
{
    arena_struct *front, *other;
    char text[80];
    int total, left, width, x;
    arena_struct *back;
    int y;
    if (damp_loc.muse_action) {
        muse_action();
        return;
    }
    MDK_UpdateGameTimer();
    run_timers();
    if (damp_loc.sniper && damp_loc.snipergo == 2) {
        strike_fade_in(8, menu_palette);
        damp_loc.fadedout = 0;
        damp_loc.snipergo = 3;
    }
    if (damp_loc.sniper && damp_loc.snipergo == 1) {
        write_palette(0, 256, menu_palette);
        present_indexed_frame(scope_main_bitmap);
        FIELD(scope_view) = 1;
        VIEW.vpn_zang = 0; damp_loc.lookud = 0;
        damp_loc.lock_offset.x = 0; damp_loc.lock_offset.y = 0; damp_loc.lock_offset.z = 0;
        SOUND_SpotEffectOne(traverse_sounds.breath_sample, 0);
        damp_loc.snipergo = 2;
        CreateBonesEffectLuts();
        damp_loc.scope_scale_x = damp_loc.scope_scale_y = 1;
    }
    if (damp_loc.mat_loading) continue_material_load();
    else if (FIELD(corridor_loading)) continue_corr_load();
    else if (damp_loc.song_loading) continue_song_load();
    tmove_damp();
    if (FIELD(game_state) != 3) return;
    damp_loc.bbox.min.x = damp_loc.pos.x - 1.25; damp_loc.bbox.min.y = damp_loc.pos.y - 1.25;
    damp_loc.bbox.min.z = damp_loc.pos.z;
    {
        float right = damp_loc.pos.x + 1.25;
        damp_loc.bbox.max.x = right;
    }
    damp_loc.bbox.max.y = damp_loc.pos.y + 1.25;
    damp_loc.bbox.max.z = damp_loc.pos.z + 4.25;
    tfire_gun();
    *alien_time = timer_now();
    if (damp_loc.enemies) {
        FIELD(teethInFlight) = 0; damp_loc.activepowerup = 0;
        tmove_aliens(damp_loc.arena); /* A transferred actor can advance in both arena updates. */
        clear_dead_aliens(damp_loc.arena);
        if (damp_loc.arenashowon && damp_loc.arenashow) tmove_aliens(damp_loc.arenashow);
        if (damp_loc.arenashowon && damp_loc.arenashow) clear_dead_aliens(damp_loc.arenashow);
    }
    if (damp_loc.arena->control.cmdptr) tcmd_alien(&damp_loc.arena->control);
    if (damp_loc.arenashowon && damp_loc.arenashow && damp_loc.arenashow->control.cmdptr)
        tcmd_alien(&damp_loc.arenashow->control);
    *alien_time = timer_now() - *alien_time;
    if (damp_loc.teleport.newarena && damp_loc.teleport.newarena != END_LEVEL_REQUEST) {
        force_teleport(damp_loc.teleport.newarena, damp_loc.teleport.x, damp_loc.teleport.y, damp_loc.teleport.z, FIELD(teleport_angle));
        damp_loc.teleport.newarena = NULL;
    }
    other = check_connect(damp_loc.arena, &damp_loc.lastloc, &damp_loc.pos);
    if (other) {
        if (damp_loc.sliding > 0) damp_loc.sliding = -15;
        damp_loc.arenashow = damp_loc.arena; damp_loc.arenashowon = 1;
        damp_loc.arena = other;
        show_arena(other);
    }
    check_hot();
    calc_camera();
    FIELD(camera_noroll) = VIEW.vup_ang + VIEW.vup_off == 0.0;
    xform_set_scr(FIELD(scope_view) ? 1 : 0);
    if (damp_loc.mat_loading) {
        arena_struct *current = damp_loc.arena;
        front = current;
        back = NULL;
    } else if (camera_arena) {
        back = damp_loc.arena; front = damp_loc.arenashow;
    } else {
        front = damp_loc.arena;
        back = damp_loc.arenashow;
    }
    damp_loc.enemylock = 0;
    *clip_time = timer_now();
    if (damp_loc.level_ending) ENDLEV_Run();
    if (back) {
        CHUNK_ProcessChunkList(back);
        FAN_HandleFans(back);
    }
    CHUNK_ProcessChunkList(front);
    FAN_HandleFans(front);
    if (FIELD(health_bar_seconds) > 0) {
        FIELD(health_bar_seconds) -= g_timing.g_frame_dt;
        if (damp_loc.sniper || !damp_loc.alienhealth || !damp_loc.alienhealth->alive ||
            damp_loc.alienhealth->max_hp <= 0 || damp_loc.alienhealth->max_hp > 900 ||
            damp_loc.alienhealth->hitpts <= 0) FIELD(health_bar_seconds) = 0;
    }
    damp_loc.airstrike = 0;
    if (FIELD(stereo)) {
        set_stereo_distance(damp_loc.sniper && damp_loc.snipergo > 1);
        draw_view(-1, back, front);
        draw_view(1, back, front);
    } else draw_view(0, back, front);
    bsp_reset_visibility(damp_loc.arena, 0);
    if (damp_loc.arenashowon && damp_loc.arenashow) bsp_reset_visibility(damp_loc.arenashow, 0);
    trav_damp_collide();
    profile_display(code_pending, 4, 44);
    bg_time = TIMER_GetTimer("BG");
    clip_time = TIMER_GetTimer("CLIP");
    draw_time = TIMER_GetTimer("DRAW");
    copy_time = TIMER_GetTimer("COPY");
    sync_time = TIMER_GetTimer("SYNC");
    alien_time = TIMER_GetTimer("ALIEN");
    if (code_pending && (cheat_mask & 2)) {
        sprintf(text, "Damp: %s: %4.2f %4.2f %4.2f VPN: %4.2f VPNZ: %4.2f",
                damp_loc.arena->name, damp_loc.pos.x, damp_loc.pos.y, damp_loc.pos.z, damp_loc.vpn, VIEW.vpn_zang);
        gf_text(10, 4, 16, text);
        if (damp_loc.standface && (damp_loc.standface->extra.flags & 4))
            gf_text(1, 0, 200, "SLIPPY");
        if (damp_loc.song_loading || damp_loc.mat_loading || FIELD(corridor_loading)) {
            total = song_bytes_left + material_bytes_left;
            left = sound_load_getleft() + overlay_load_getleft();
            width = total > 0 ? (int)(580.0f - left * 380.0f / total) : 0;
            gf_fillrect(1, 200, 28, width, 40);
            gf_rect(2, 200, 28, 580, 40);
        }
    }
    if (code_pending && strlen(diagnostic_buffer) > 0) gf_text(10, 4, 320, diagnostic_buffer);
    if (code_pending && (cheat_mask & 4)) {
        sprintf(text, "Rate: %2.2f     turn %d", 30.0f / g_timing.dt_ticks, damp_loc.gametimer);
        gf_text(10, 4, 4, text);
        if (damp_loc.standface)
            sprintf(bsp_message, "last BSP ID = %d", damp_loc.standface->extra.flags >> 24);
        gf_text(1, 300, 4, bsp_message);
    } else if (!FIELD(cheat_mode) && (cheat_mask & 4)) {
        sprintf(text, "%2d", (int)(30.0f / g_timing.dt_ticks + 0.5));
        gf_text(10, 570, 4, text);
    }
    SOUND_Process(&VIEW.norm_mat[0][0]);
    *copy_time = timer_now();
    if (damp_loc.shakesize != 0.0) {
        if (damp_loc.shakesize > 1.0) {
            x = (int)((rand() - 16384) * damp_loc.shakesize * 0.0001f + 20.0f);
            y = (int)((rand() - 16384) * damp_loc.shakesize * 0.0001f + 60.0f);
            if (x < 1) x = 1; else if (x > 39) x = 39;
            if (y < 1) y = 1; else if (y > 119) y = 119;
        } else {
            x = 20; y = 60;
        }
    }
    if (FIELD(drawscreen)) {
        if (damp_loc.flashlut != FIELD(last_white_flash) || damp_loc.hurtlut != FIELD(last_red_flash)) {
            set_palette_effect(damp_loc.flashlut, damp_loc.hurtlut);
            FIELD(last_white_flash) = damp_loc.flashlut; FIELD(last_red_flash) = damp_loc.hurtlut;
        } else palette_changed = 0;
        if (demo.playing) {
            char *line1 = gf_text_find("DEM_PLY1");
            char *line2 = gf_text_find("DEM_PLY2");
            int w = gf_text_smallwidth(line1), w2 = gf_text_smallwidth(line2);
            if (w2 > w) w = w2;
            w = (int)(w * 1.1);
            draw_disabled_box(light_luts, (600 - w) / 2, 4, w, 42);
            gf_text_smallcen(0, 16, line1);
            gf_text_smallcen(0, 32, line2);
        }
        flush_palette();
    }
    if (damp_loc.shakesize == 0.0) end_frame();
    else {
        if (damp_loc.sniper && damp_loc.snipergo) {
            FIELD(damp_sshakex) = x - 20; FIELD(damp_sshakey) = y - 60;
            end_frame();
        } else if (FIELD(double_buffered)) move_video_view(x, y, damp_loc.shake_lx[1], damp_loc.shake_ly[1]);
        else move_video_view(x, y, damp_loc.shake_lx[0], damp_loc.shake_ly[0]);
        damp_loc.shakesize -= g_timing.dt_ticks * 0.25;
        if (damp_loc.shakesize < 0.25) damp_loc.shakesize = 0.25;
        if (damp_loc.shake_lx[0] == damp_loc.shake_lx[1] && damp_loc.shake_ly[0] == damp_loc.shake_ly[1] &&
            damp_loc.shake_lx[0] == x && damp_loc.shake_ly[0] == y &&
            damp_loc.shake_lx[0] == 20 && damp_loc.shake_ly[0] == 60 && damp_loc.shakesize < 3.0) damp_loc.shakesize = 0;
        damp_loc.shake_lx[1] = damp_loc.shake_lx[0];
        damp_loc.shake_ly[1] = damp_loc.shake_ly[0];
        damp_loc.shake_lx[0] = x;
        damp_loc.shake_ly[0] = y;
    }
    if (damp_loc.flashlut) {
        damp_loc.flashlut -= g_timing.ticks * 4;
        if (damp_loc.flashlut < 0) damp_loc.flashlut = 0;
    }
    if (damp_loc.hurtlut && damp_loc.anim != 1002 && damp_loc.death_timer != 1) {
        damp_loc.hurtlut -= g_timing.ticks * 4;
        if (damp_loc.hurtlut < 0) damp_loc.hurtlut = 0;
    }
    *copy_time = timer_now() - *copy_time;
    ++damp_loc.gametimer;
    *sync_time = timer_now();
    timer_frame();
    check_passwords();
    *sync_time = timer_now() - *sync_time;
    if (damp_loc.oldarena != damp_loc.arena && damp_loc.oldarena != damp_loc.arenashow) deactivate_arena(damp_loc.oldarena);
    {
        arena_struct *previous = damp_loc.oldarenashow;
        if (previous != damp_loc.arena && previous != damp_loc.arenashow) deactivate_arena(previous);
    }
    damp_loc.oldarena = damp_loc.arena; damp_loc.oldarenashow = damp_loc.arenashow;
    if (damp_loc.teleport.newarena == END_LEVEL_REQUEST) {
        damp_loc.teleport.newarena = NULL;
        damp_loc.enemies = 0; damp_loc.firing = 0;
        damp_chaingunsound(0);
        ENDLEV_Init(&damp_loc.pos);
    }
}

#include "state.h"
#include "palette_win32.h"
extern TexUV null_uv;
extern unsigned renderer_options;
extern RGBQUAD palette_effect;
void sky_draw(POINT *, const POINT *);
void begin_scene(void), end_scene(void);
void set_eye(int), draw_bullet_views(int);
void d3d_submit_triangle(int, int, Point3D2D *, Point3D2D *, Point3D2D *,
                         TexUV *, TexUV *, TexUV *, int);
void draw_pickups(void);
void set_stereo_eye(int);
void draw_view(int eye, arena_struct *back, arena_struct *front)
{
    Camera saved;
    if (eye) { memcpy(&saved, &camera, sizeof(saved)); set_eye(eye); }
    *bg_time = timer_now();
    if (GAME_STATE.drawscreen) {
        if (damp_loc.sniper && damp_loc.snipergo) sky_draw(&scope_origin, &scope_size);
        else sky_draw(NULL, &sky_viewport);
    }
    *bg_time = timer_now() - *bg_time;
    begin_scene();
    draw_visible_arenas(back, front);
    if (damp_loc.sniper && damp_loc.snipergo > 1) {
        draw_bullet_views(0);
        HandleAirstrikeTargetGFX();
    }
    if (palette_effect.rgbReserved && (renderer_options & SCREEN_FADES_OPTION)) {
        glass_rgba_or_stream_alpha.overlay_colour = palette_effect;
        if (glass_rgba_or_stream_alpha.overlay_colour.rgbReserved) {
            Point3D2D corner[4];
            corner[0].sx = corner[2].sx = 0;
            corner[1].sx = corner[3].sx = 600;
            corner[0].sy = corner[1].sy = 0;
            corner[2].sy = corner[3].sy = 360;
            corner[0].z = corner[1].z = corner[2].z = corner[3].z = 0.05f;
            begin_batch(&main_batch);
            d3d_submit_triangle(0, 0, &corner[0], &corner[1], &corner[2], &null_uv, &null_uv, &null_uv, MATERIAL_FLASH_OVERLAY);
            d3d_submit_triangle(0, 0, &corner[1], &corner[3], &corner[2], &null_uv, &null_uv, &null_uv, MATERIAL_FLASH_OVERLAY);
            end_batch(&main_batch);
        }
    }
    end_scene();
    if (eye) memcpy(&camera, &saved, sizeof(saved));
    draw_pickups();
    if (damp_loc.sniper && damp_loc.snipergo > 1) {
        draw_bullet_views(1);
        draw_sniper_overlay();
        draw_sniper_bullets();
    }
    if (GAME_STATE.stereo) set_stereo_eye(eye);
    draw_status();
}
/* The hidden-neighbor filter applies to drawing after the chunk update. */
void draw_visible_arenas(arena_struct *back, arena_struct *front)
{
    if (back && (damp_loc.arenashowon || back != damp_loc.arenashow)) draw_arena(back);
    if (damp_loc.arenashowon || front != damp_loc.arenashow) draw_arena(front);
    *clip_time = timer_now() - *clip_time - *draw_time;
}

void draw_sniper_overlay(void)
{
    if (FIELD(drawscreen)) {
        draw_target();
        draw_scan(scope_overlay);
    }
}

void DAMP_DrawBombTarget(void);
void draw_hud(void);
void HandleMessages(int draw);
#include "blit.h"










void draw_status(void)
{
    int width, limit;
    if (damp_loc.controlalien && (damp_loc.draw_flags & 0x40000)) DAMP_DrawBombTarget();
    if (FIELD(drawscreen)) {
        if (damp_loc.alienhealth_timer > 0) {
            width = (int)(damp_loc.alienhealth->hitpts * 500.0f * (1.0f / 900.0f));
            limit = (int)(damp_loc.alienhealth->max_hp * 500.0f * (1.0f / 900.0f));
            if (width < 0) width = 0;
            else if (width > 500) width = 500;
            if (limit < 0) limit = 0;
            else if (limit > 500) limit = 500;
            gf_fillrect(3, 0, 4, width, 10);
            gf_rect(4, 0, 4, limit, 10);
        }
        draw_hud();
    }
    HandleMessages(FIELD(drawscreen));
    if (!player.health && damp_loc.hurtlut > 0 && damp_loc.anim == 1002) {
        BLIT image;
        int pixels;
        binfile_get_bmsz("SKULL", &image.image_width, &image.image_height, &pixels, &image.image);
        image.x = 300;
        image.y = 180;
        image.scale_y = image.scale_x = damp_loc.hurtlut;
        image.draw = blit_skull_row;
        image.colour_map = 0;
        blit_scaled_to_frame(&image);
    }
}


void free_arena(arena_struct *arena)
{
#ifdef MDK_NATIVE  /* Release a resident arena's expanded BSP records. */
    if (arena->nodes)
        mem_free(arena->nodes, SOURCE, __LINE__);
#endif
    if (arena->matlkup) {
/* Original line gap retained for the allocator diagnostic. */







































































































































































































































































































































































































































































































































































































        LevelFree(arena->matlkup, SOURCE, __LINE__);
    }
}

void trav_finit_sounds(void)
{
    SOUND_Silence();
    sound_unload_set(16, damp_loc.ovsounds);
    SOUND_UnLoadAll();
    sound_free_overlay();
    reset_level_sounds();
    sound_free_base1();
    options_init_fx();
}

void destroy_alien_quiet(alien_data *alien);
void clear_dead_aliens(arena_struct *arena);
void free_all_debris(void);
void free_enemy(badguy *enemy);
extern badguy enemies[80];
void traverse_free_all_aliens(int clear)
{
    int i;

    for (i = 0; i < num_arenas; i++) {
        alien_data *alien, *nalien;

        for (alien = arena_list[i].alive_alien; alien; alien = nalien) {
            nalien = alien->next;
            if (alien->alive)
                destroy_alien_quiet(alien);
        }
        if (clear)
            clear_dead_aliens(&arena_list[i]);
        while (arena_list[i].chunk.next != (chunk *)&arena_list[i].chunk)
            CHUNK_ReleaseChunk(arena_list[i].chunk.next);
    }
    free_all_debris();
    for (i = 0; i < 80; ++i) {
        if (!enemies[i].ename[0]) continue;
        free_enemy(&enemies[i]);
    }
}

void free_sprite_texture(void);
void explosion_textures_finit(void);
void sky_release_texture(void);
void backdrop_release(void);
void free_pickup_anims(void);
void free_damp_anims(void);
void free_mats(void);
void mto_close(void);
void HUD_FreeBitmaps(void);
void ENDLEV_finit(void);
void CHUNK_UnInit(void);

void traversal_finit(void)
{
    int i;
    arena_struct *arena;
    free_sprite_texture();
    explosion_textures_finit();
    sky_release_texture();
    backdrop_release();
    xform_set_scr(0);
    eventState = 0;
    deactivate_arena(damp_loc.arena);
    deactivate_arena(damp_loc.arenashow);
    if (damp_loc.oldarena != damp_loc.arena && damp_loc.oldarena != damp_loc.arenashow) deactivate_arena(damp_loc.oldarena);
    if (damp_loc.oldarenashow != damp_loc.arena && damp_loc.oldarenashow != damp_loc.arenashow) deactivate_arena(damp_loc.oldarenashow);
    for (i = 0, arena = arena_list; i < num_arenas; ++i, ++arena)
        if (arena->flags & 1) continue;
        else if (arena->verts) corridor_overlay_free(arena);
    traverse_free_all_aliens(1);
    free_pickup_anims();
    free_damp_anims();
    free_omats();
    free_mats();
    mto_close();
    trav_finit_sounds();
    HUD_FreeBitmaps();
    for (i = 0; i < num_arenas; ++i) free_arena(&arena_list[i]);
    binfile_finit();
    ENDLEV_finit();
    CHUNK_UnInit();
    memblock_reset_level();
}


void DrawAxisBox(Point3D *a, Point3D *b)
{
    Draw3DLine(a->x, a->y, a->z, a->x, a->y, b->z);
    Draw3DLine(a->x, a->y, a->z, a->x, b->y, a->z);
    Draw3DLine(a->x, a->y, a->z, b->x, a->y, a->z);

    Draw3DLine(b->x, b->y, b->z, b->x, b->y, a->z);
    Draw3DLine(b->x, b->y, b->z, b->x, a->y, b->z);
    Draw3DLine(b->x, b->y, b->z, a->x, b->y, b->z);

    Draw3DLine(a->x, a->y, b->z, a->x, b->y, b->z);
    Draw3DLine(a->x, a->y, b->z, b->x, a->y, b->z);
    Draw3DLine(a->x, b->y, a->z, b->x, b->y, a->z);
    Draw3DLine(a->x, b->y, a->z, a->x, b->y, b->z);
    Draw3DLine(b->x, a->y, a->z, b->x, b->y, a->z);
    Draw3DLine(b->x, a->y, a->z, b->x, a->y, b->z);
}

void Draw3DLine(float ax, float ay, float az, float bx, float by, float bz)
{
    Point3D a, b;
    Point3D2D projected_a, projected_b;

    a.x = ax;
    a.y = ay;
    a.z = az;
    b.x = bx;
    b.y = by;
    b.z = bz;
    project_point(VIEW.orth_mat[0], &a, &projected_a);
    project_point(VIEW.orth_mat[0], &b, &projected_b);
    draw_line_3d(&projected_a, &projected_b, 1);
}

chunk *CHUNK_GetNewChunk(void *, int);
void CHUNK_Setup(chunk *, Point3D *, float, byte, signed char);
s3d *SOUND_Start3DDup(s3d **ownersptr, ssam *samp, int flags, Point3D *pos, Point3D *ownerpos, float *ownermat, int volume, float pitch, float distfade);
s3d *SOUND_Start3DOne(s3d **ownersptr, ssam *samp, int flags, Point3D *pos, Point3D *ownerpos, float *ownermat, int volume, float pitch, float distfade);

void create_ricochet(arena_struct *arena, Point3D *pos, char *name, int count, int kind)
{
    chunk *c;
    int type;
    float scale = 1;
    int colour;
    ssam *sample;
    if (kind == 0) {
        if (FIELD(effects_detail)) type = 3;
        else type = 13;
        colour = 3;
    } else if (kind == 1) {
        type = 37;
        colour = -16;
        scale = 0.5f;
    } else {
        type = 10;
        colour = 3;
    }
    if (arena->chunk.next == (chunk *)&arena->chunk || count > 1 || !(damp_loc.gametimer & 3)) {
        if (name && *name) {
            sample = SOUND_Lookup(name);
            SOUND_Start3DOne(NULL, sample, 0x10106, pos, NULL, 0, 32767, 1, 50);
        } else {
            int choice = rndint(3);
            if (choice == 0) sample = traverse_sounds.rico1_sample;
            else if (choice == 1) sample = traverse_sounds.rico2_sample;
            else sample = traverse_sounds.rico3_sample;
            SOUND_Start3DDup(NULL, sample, 0x10106, pos, NULL, 0, 32767, 1, 50);
        }
    }
    while (count--) {
        c = CHUNK_GetNewChunk(&arena->chunk, 0);
        if (!c) continue;
        CHUNK_Setup(c, pos, 0.5f, type, colour);
        c->spd[0] *= scale;
        c->spd[1] *= scale;
        c->spd[2] *= scale;
    }
}


int detecttriggerframe(int trigger, int delta, int previous, int current)
{
    if (delta > 0) {
        if (previous < current) {
            if (trigger > previous && trigger <= current)
                return 1;
            return 0;
        }
        if (previous == current)
            return 0;
        if (trigger > previous || trigger <= current)
            return 1;
        return 0;
    }

    if (previous > current) {
        if (trigger < previous && trigger >= current)
            return 1;
        return 0;
    }
    if (previous == current)
        return 0;
    if (trigger < previous || trigger >= current)
        return 1;
    return 0;
}

extern int stereo_eye;
#pragma pack(1)
typedef struct { Point3D pos, rotation; float scale; } CameraKey;
#pragma pack()
extern CameraKey camera_keys[];

void DRAW_SetSortType(int type);
int find_named_enemy(char *name);
void DRAW_objects(Object *, int, float *, int);
#define TWEEN(f) (camera_keys[key].f + (camera_keys[key+1].f-camera_keys[key].f)*fraction)
void draw_sniper_bullets(void)
{
    float ax, fraction, ay, az;
    alien_data al;
    Camera saved;
    matdef **old;
    float frame;
    double time;
    int key, i;
    float scale;
    if (!stereo_eye || !FIELD(stereo)) {
        if (player.bullets_loaded != player.bullets_selected) {
            player.load_time += g_timing.g_frame_dt * 8.0;
            if (player.load_time >= 3.0) {
                player.nbullets_loaded = 0;
                player.bullets_loaded = player.bullets_selected;
            }
        } else if (player.load_time > 0.0) {
            player.load_time = player.load_time - (g_timing.g_frame_dt * 4.0);
            if (player.load_time < 0.0) player.load_time = 0;
            if (player.nbullets_loaded != 3) {
                if (!player.bullets_selected) {
                    ++player.nbullets_loaded;
                    SOUND_SpotEffectOne(traverse_sounds.reload_sample, 1);
                } else if (player.nbullets_loaded < player.bullets[(signed char)player.bullets_selected]) {
                    ++player.nbullets_loaded;
                    SOUND_SpotEffectOne(traverse_sounds.reload_sample, 1);
                }
                if (!player.nbullets_loaded) {
                    player.bullets_selected = 0;
                    player.nbullets_loaded = 1;
                    SOUND_SpotEffectOne(traverse_sounds.reload_sample, 1);
                }
            }
        }
    }
    begin_scene();
    begin_batch(&main_batch);
    if (FIELD(drawscreen)) {
        i = -1;
        frame = player.load_time;
        DRAW_SetSortType(0);
        switch (player.bullets_loaded) {
        case 0: i = find_named_enemy("SW_SHOT"); break;
        case 1: i = find_named_enemy("SW_HOME"); break;
        case 2: i = find_named_enemy("SW_SGREN"); break;
        case 3: i = find_named_enemy("SW_HGREN"); break;
        case 4: i = find_named_enemy("SW_LGREN"); break;
        case 5: i = find_named_enemy("SW_BONES"); break;
        }
        if (i == -1) return; /* The original exit leaves the batch open. */
        memcpy(&saved, &camera, sizeof(saved));
        xform_set_scr(0);
        VIEW.width = VIEW.defwidth = 2.4f;
        VIEW.size[0] = 600;
        VIEW.size[1] = 360;
        VIEW.topleft[1] = VIEW.topleft[0] = 0;
        VIEW.centre[0] = 300;
        VIEW.centre[1] = 180;
        VIEW.orth_mat[0][0] = 2.0f / 2.4f;  VIEW.orth_mat[0][1] = 0;
        VIEW.orth_mat[0][3] = VIEW.orth_mat[0][2] = 0;
        VIEW.orth_mat[1][0] = 0;  VIEW.orth_mat[1][1] = 0;
        VIEW.orth_mat[1][2] = 2.0f / 1.44f;
        VIEW.orth_mat[1][3] = 0;
        VIEW.orth_mat[2][0] = 0;  VIEW.orth_mat[2][1] = -1.0f;
        VIEW.orth_mat[2][2] = 0;  VIEW.orth_mat[2][3] = 0;
        al.model = &enemies[i];
        old = ACTIVE_TEXTURES;
        ACTIVE_TEXTURES = al.model->matlkup;
        for (i = 0; i < player.nbullets_loaded; ++i, frame += 1.0) {
            time = frame;
            if (time != 0.0 && time < 3.0) {
                key = (int)frame;
                fraction = frame - key;
                al.pos.x = TWEEN(pos.x);
                al.pos.y = TWEEN(pos.y);
                al.pos.z = TWEEN(pos.z);
                ax = TWEEN(rotation.x);
                ay = TWEEN(rotation.y);
                az = TWEEN(rotation.z);
                scale = TWEEN(scale);
                make_xform_deg_xyzs(az, ay, ax, scale, al.pos.x, al.pos.y, al.pos.z, al.rmat);
                matmult(&VIEW.orth_mat[0][0], al.rmat, al.tform);
                DRAW_objects(al.model->objlist, al.model->numobjs, al.tform, 0);
            }
        }
        ACTIVE_TEXTURES = old;
        xform_set_scr(1);
        memcpy(&camera, &saved, sizeof(saved));
    }
    end_batch(&main_batch);
    end_scene();
}

void BonesEffectAddCircle(int colour, int radius, short **rows);

int bullet_trace_airstrike_target(Point3D *target);
void d3d_submit_line(Point3D2D *, Point3D2D *, int, int);

void HandleAirstrikeTargetGFX(void)
{
    short buffer[280][8], *rows[280], *span;
    int i, radius, ring, left, right, next, y, last, colour, length;
    Point3D2D b, a;
    if (!stereo_eye || !FIELD(stereo)) {
        if (player.bullets_loaded == 5 && (!stereo_eye || !FIELD(stereo)) && player.load_time == 0.0) {
            damp_loc.airstrike = bullet_trace_airstrike_target(&damp_loc.airstriketarget);
            if (damp_loc.airstrike) {
                damp_loc.scope_scale_x -= g_timing.g_frame_dt;
                if (damp_loc.scope_scale_x < 0.0) damp_loc.scope_scale_x = 0;
            }
        }
        if (player.bullets_loaded != 5 || !damp_loc.airstrike) {
            damp_loc.scope_scale_x += g_timing.g_frame_dt;
            if (damp_loc.scope_scale_x >= 1.0) {
                damp_loc.scope_scale_y = damp_loc.scope_scale_x = 1;
                return;
            }
        }
        if (damp_loc.scope_scale_x == 0.0 || damp_loc.scope_scale_y != 1.0) {
            damp_loc.scope_scale_y -= g_timing.g_frame_dt;
            if (damp_loc.scope_scale_y < 0.0) damp_loc.scope_scale_y = 1;
        }
    }
    memset(buffer, 0, sizeof(buffer));
    for (i = 0; i < 280; ++i) rows[i] = buffer[i];
    {
        float scale = damp_loc.scope_scale_x;
        radius = (int)(384.0f * (scale * scale));
    }
    if (damp_loc.scope_scale_y != 1.0) {
        {
            float scale = damp_loc.scope_scale_y;
            ring = (int)(392.0f * (scale * scale));
        }
        if (ring > radius) {
            BonesEffectAddCircle(-1036, ring, rows);
            {
                float scale = damp_loc.scope_scale_y;
                ring = (int)(376.0f * (scale * scale));
            }
            if (ring > radius) BonesEffectAddCircle(-1034, ring, rows);
        }
    }
    BonesEffectAddCircle(0, radius, rows);
    begin_batch(&main_batch);
    for (i = 0, y = 80; i < 280; ++y, ++i) {
        colour = -1034;
        span = buffer[i];
        a.sy = b.sy = y;
        a.z = b.z = 1;
        left = 108;
        right = 492;
        last = 192;
        do {
            next = *span++;
            length = last - next;
            if (length > 0) {
                last = next;
                a.sx = left;
                b.sx = left + length;
                d3d_submit_line(&a, &b, colour, colour);
                a.sx = right - length;
                b.sx = right;
                d3d_submit_line(&a, &b, colour, colour);
                left += length;
                right -= length;
            }
        } while (last && (colour = *span++) != 0);
    }
    end_batch(&main_batch);
}


void BonesEffectAddCircle(int colour, int radius, short **rows)
{
    int x = radius, y;
    int error = 1 - x;
    BonesEffectAddPoint(x, 0, colour, rows);
    y = 0;
    while (y < x) {
        if (error < 0) {
            y++;
            error += 2 * y + 1;
        } else {
            y++;
            x--;
            error += 2 * (y - x) + 1;
            BonesEffectAddPoint(y, x, colour, rows);
            BonesEffectAddPoint(y, -x, colour, rows);
        }
        BonesEffectAddPoint(x, y, colour, rows);
        BonesEffectAddPoint(x, -y, colour, rows);
    }
}

void BonesEffectAddPoint(int x, int y, int colour, short **rows)
{
    y += 140;
    if (y >= 0 && y < 280) {
        rows[y][0] = x;
        rows[y][1] = colour;
        rows[y] += 2;
    }
}



void CreateBonesEffectLuts(void)
{
    glass_rgba_or_stream_alpha.bones_colours[0][0] = glass_rgba_or_stream_alpha.bones_colours[0][1] =
    glass_rgba_or_stream_alpha.bones_colours[1][0] = glass_rgba_or_stream_alpha.bones_colours[1][1] =
    glass_rgba_or_stream_alpha.bones_colours[2][0] = glass_rgba_or_stream_alpha.bones_colours[2][1] =
    glass_rgba_or_stream_alpha.bones_colours[3][0] = glass_rgba_or_stream_alpha.bones_colours[3][1] = 0;
    glass_rgba_or_stream_alpha.bones_colours[0][2] = glass_rgba_or_stream_alpha.bones_colours[1][2] =
    glass_rgba_or_stream_alpha.bones_colours[2][2] = glass_rgba_or_stream_alpha.bones_colours[3][2] = 200;
    glass_rgba_or_stream_alpha.bones_colours[0][3] = 64;
    glass_rgba_or_stream_alpha.bones_colours[1][3] = 96;
    glass_rgba_or_stream_alpha.bones_colours[2][3] = 128;
    glass_rgba_or_stream_alpha.bones_colours[3][3] = 196;
    COL_GenerateTransparencyLUT(&bones_palette_tree, glass_rgba_or_stream_alpha.bones_colours[0], glass_rgba_or_stream_alpha.bones_colours[0][3], light_luts + 0x400);
    COL_GenerateTransparencyLUT(&bones_palette_tree, glass_rgba_or_stream_alpha.bones_colours[1], glass_rgba_or_stream_alpha.bones_colours[1][3], light_luts + 0x500);
    COL_GenerateTransparencyLUT(&bones_palette_tree, glass_rgba_or_stream_alpha.bones_colours[2], glass_rgba_or_stream_alpha.bones_colours[2][3], light_luts + 0x600);
    COL_GenerateTransparencyLUT(&bones_palette_tree, glass_rgba_or_stream_alpha.bones_colours[3], glass_rgba_or_stream_alpha.bones_colours[3][3], light_luts + 0x700);
}
