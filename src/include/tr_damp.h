#ifndef MDK_TR_DAMP_H
#define MDK_TR_DAMP_H

#include "3d_snd2.h"
#include "gf_text.h"
#include "motion.h"
#include "player.h"
#include "world.h"
#include "pickup.h"
#include "camera.h"

#pragma pack(1)
typedef struct {
    int frames;
    int offset[1];              /* One relative offset for each frame. */
} Animation;
#include "bsp_object.h"
#pragma pack()

extern int scope_view;
#include "tr_sounds.h"
extern int no_die;
extern int next_damp_anim, next_damp_animpri;
extern int super_chain_ticks;


extern byte *anim_bang, *anim_bflip, *anim_chute, *anim_chutec, *anim_crashl;
extern byte *anim_fall, *anim_floatc, *anim_hang, *anim_idle, *anim_jump;
extern byte *anim_land, *anim_lookd, *anim_looku, *anim_muzzf, *anim_rjmp;
extern byte *anim_run, *anim_runfir, *anim_shot, *anim_side, *anim_spwep;
extern byte *anim_still, *anim_takeof, *anim_trn45;
extern byte *anim_bslide, *anim_fslide, *anim_slide, *anim_slip, *anim_surf, *anim_surfj;
extern Animation *bomb_target, *scope_target_anim;

void gfx_fadeins(int, byte *);
void SOUND_SetSphereSpace(void);
void BSP_RegisterHit(arena_struct *, Triangle *, int, int, int, Point3D *,
                     Point3D *, Point3D *);
void binfile_get_abb(char *, byte **);
void sound_get_binfile_abb(char *, byte **);
void destroy_alien1(alien_data *alien);
void draw_anim(int, int, char *);
void damp_chaingunsound(int playing);



extern int stereo_pass, eventState, inventory_timer;
extern int muzzle_x, muzzle_y, muzzle_frame, traversal_timer;  /* traversal_timer: which pair of footstep sounds is next, not a time */
extern byte *player_sprite, *muzzle_sprite;
extern float sprite_depth;
extern float climb_height[], climb_offset[], jump_speeds[], jump_speeds_2[];

extern ssam *step_left1, *step_right1, *step_left2, *step_right2;

void draw_damp_anim(int, int, byte *, byte *, int, int);
void DrawAxisBox(Point3D *a, Point3D *b);
void SOUND_SetConicSpace(void);
void activate_pickup(void);
int detecttriggerframe(int, int, int, int);
byte *anim_step_dir(Animation *, int, int *);
byte *damp_run_anim_frame(Animation *, int, int *);
void pushdampcallback(Plane3D *plane, Triangle *tri, Point3D *hit, int flags);

#define TICKS g_timing.g_frame_ticks
#define DT g_timing.g_frame_dt_ticks
#define SECONDS g_timing.g_frame_dt
#define ANIM(x) ((Animation *)anim_##x)
#define COUNT(x) (ANIM(x)->frames)
#define FRAME(x, i) (anim_##x + ANIM(x)->offset[i])
#define NEW_ANIM (DAMP_ANIM.last != DAMP_CAMERA.anim)
#define RESET_FRAME() (previous = DAMP_ANIM.frame = 0)
#define MUZZLE(x, y) do { \
    if (DAMP_AIR.firing && (DAMP_SIGHT.phase & 1)) { \
        muzzle_frame = (muzzle_frame + rndint(3) + 1) & 3; \
        muzzle_sprite = FRAME(muzzf, muzzle_frame); \
        muzzle_x = rndint(5) + (x); \
        muzzle_y = rndint(5) + (y); \
    } \
} while (0)

extern Point3D air_radius, ground_radius;
extern BoundBox player_bounds;
extern int collide_aliens;
typedef void (*HitCallback)(Plane3D *, Triangle *, Point3D *, int);
Triangle *cyl_bsp_coll(Point3D *, Point3D *, Point3D *, Point3D *, int, BspNode *,
                 Triangle *, Point3D *, float, Plane3D **, HitCallback);
int hit_bbox_bbox(BoundBox *a, BoundBox *b);
int hit_vec_bbox_2_noz(Point3D *p1, Point3D *p2, BoundBox *box, Point3D *inter, Point3D *slide);
#define BSP_DATA(ar) (ar)->nodes, (ar)->tris, (ar)->verts
#define ALIEN_BOX(a) (&CONTACT(a).bbox)
#define DISABLED_PARTS(a) (*(unsigned *)((a)->extra))

#include "mdkstate.h"
#include "mdkfile.h"
#include "control_data.h"
#include <string.h>

extern int roll_set, illegal_demo, view_reset;
extern Point3D eventPosition;
extern byte save_preview[];

#define STOP_MOTION() (DAMP_AXES.forward = DAMP_AXES.side = DAMP_AXES.turn = DAMP_AXES.zoom_speed = 0)
#define CONTROL_DROID 0x10000
#define CONTROL_BOARD 0x20000
#define CONTROL_BOMBER 0x40000
#define CONTROLLED 0x02000000

void input_read_axes(void);
void damp_debug_keys(void);
void DAMP_SniperControls(void);
void DAMP_SniperPickupControls(void);
void DAMP_PickupControls(void);
void DAMP_ControlAlertDroid(void);
void DAMP_ControlSnowBoard(void);
void DAMP_ControlBomber(void);
void DAMP_StandardControls(void);
void DAMP_HandleSliding(void);
void DAMP_HandleJumping(Point3D *delta);
void DAMP_HandleLooking(void);
void DAMP_LoseInertia(float *velocity, float friction);
void ENDLEV_HandleDamp(void);
void DAMP_HandlePickups(void);
void FAN_CheckConveyors(arena_struct *arena, Point3D *pos, Point3D *vel, Triangle *standface);
int intersect_bsp(Point3D *inp1, Point3D *inp2, BspNode *in_nodelist, Triangle *in_itrilist, Point3D *in_ivertlist, Point3D *outhitpt);
void captureThumbnail(byte *);
void SAVE_RecordGame(char *, byte *, int);
void gfx_fadeout(int steps);
void SAVE_StopDemoPlayback(void);
void clear_key_bits(void);

#include "control.h"

extern float clip_timer;
extern char diagnostic_buffer[];
void DAMP_ApplyGravity(void);
void DAMP_HandleSniperLockManual(void);
void DAMP_AddToInertia(float *velocity, float acceleration, float limit);
void DAMP_AddToInertiaFD(float *velocity, float step, float limit);
void DAMP_LoseInertia2(float *velocity, float friction, float fast_friction, float threshold);
void strike_fade_out(int, byte *);
int FAN_FaceIsConveyor(arena_struct *arena, Triangle *f);
void create_bullet(void);
float DISTANCE(Point3D *a, Point3D *b);
#define SLOW_DRAG (4.0/45)
#define FAST_DRAG (2.0*SLOW_DRAG)
#define SCOPE_FACTOR 0.41666666666666663  /* reciprocal of the 2.4 default VIEW.width */

extern int keys[], view_codes, detail_codes, cheat_mode, allow_flight;
extern int sky_mode, forcepcorrect, debug_display;
void MemBlockStats(void);

void activate_wmib(void);

#include "alien_views.h"
#include "tr_actor.h"
#include <math.h>

extern ssam *slide_sample, *brake_sample;
extern float slide_slope_x, slide_slope_y, slide_heading;
void DAMP_CheckHang(void);
s3d *SOUND_SpotEffectOneFreq(ssam *samp, int restart, int freq);
#define SLIDE_SPEED() sqrt(DAMP_SLIDE.vx * DAMP_SLIDE.vx + DAMP_SLIDE.vy * DAMP_SLIDE.vy)

BspNode *intersect_floor_bsp(Point3D *inp1, Point3D *inp2, BspNode *in_nodelist, Triangle *in_itrilist, Point3D *in_ivertlist, Point3D *outhitpt);
float line_intersect(Point3D *a, Point3D *b, Point3D *c, Point3D *d);

extern ssam *wind_sample;
extern alien_data *platform_contact;
extern int contact_index;
int FAN_Check(arena_struct *arena, Point3D *pos, Point3D *vel, int checktype);
void hurt_damp2(int, Point3D *);


float TurnToAngle(float goal, float vpn, float speed);
void SOUND_SetVolume(s3d *snd, int vol);

#include "xform3d.h"
#pragma pack(1)

typedef struct {
    float pathidx;
    Point3D pathoff;
    float pathangle, pathleftoff;
} PathState;
#pragma pack()
#define PATH_STATE(a) (*(PathState *)(a)->pathState)
#define PATH_PAUSE(a) (*(short *)((a)->transform + 102))
#define BOARD_STEER PATH_STATE(damp_loc.mount).pathangle
#define BOARD_GROUND 0x8000
#define BOARD_MIN (35.0 / 30)
#define BOARD_MAX (80.0 / 30)
#define BOARD_TURN (40.0 / 30)
#define DIST2_XY(pt) (((pt).x - damp_loc.pos.x) * ((pt).x - damp_loc.pos.x) + \
                      ((pt).y - damp_loc.pos.y) * ((pt).y - damp_loc.pos.y))
extern int board_airtime;
void tpath_get_point(PathData *path, float time, Point3D *out);
int SOUND_IsPlayingOne(ssam *samp);

extern char *bomb_sound_name;
int BULLET_TraceTarget(Point3D *, Point3D *, float, Point3D *, alien_data **,
                       BspNode **, int, int, int);
alien_data *gen_alien(arena_struct *, float, float, float, int, int, byte *, int);
s3d *SOUND_Start3DDup(s3d **ownersptr, ssam *samp, int flags, Point3D *pos, Point3D *ownerpos, float *ownermat, int volume, float pitch, float distfade);

/* PC-only subviews into the opaque ranges of Damp in traverse.h.
 * The field names describe uses in this TU. All offsets are relative to damp_loc. */
#pragma pack(1)
typedef struct { int x, y, flags; float platform_z, foot_offset; } DampScreen;
typedef struct {
    int contact, enemies, gravity, collision, firing;
    float zvel;
    int hang, chute;
    float falling;
    int jumping, hold, landing, turn_lock, jump_lock;
} DampAir;
typedef struct {
    int arenaShowOn, anim, last, frame;
    float run_frame;
    int priority, direction, forward, locked;
} DampAnim;
typedef struct {
    float lock_scale;
    int phase;
    float shake;
    byte state[24];
    int idle, tracking, active, ready;
    byte scope[24];
    int alarm;
} DampSight;
typedef struct { float speed, forward, side, turn, zoom_speed, pitch, hurt; } DampAxes;
typedef struct {
    int flight, white, channel, red;
    float fade, return_height, pivot_height;
    int sprite_scale;
} DampFlash;
typedef struct { int index, ledge; } DampPlatform;
typedef struct {
    float immunity;
    byte state[16];
    int active, wind;
    float vx, vy, limit;
    Point3D normal;
    float push_x, push_y;
} DampSlide;
typedef struct { int flags, fadedout; byte stats[40]; int bombs; float bomb_delay; } DampControl;
#pragma pack()
#define DAMP_SCREEN (*(DampScreen *)damp_loc.cursor)           /* 050 */
#define DAMP_AIR (*(DampAir *)damp_loc.view)                  /* 068 */
#define DAMP_ANIM (*(DampAnim *)damp_loc.camera)              /* 0ac */
#define DAMP_SIGHT (*(DampSight *)damp_loc.movement)          /* 0e0 */
#define DAMP_AXES (*(DampAxes *)damp_loc.angles)              /* 148 */
#define DAMP_FLASH (*(DampFlash *)(damp_loc.state + 48))      /* 1a4 */
#define DAMP_PLATFORM (*(DampPlatform *)damp_loc.palettes)     /* 1c8 */
#define DAMP_SLIDE (*(DampSlide *)damp_loc.collision)          /* 214 */
#define FLOOR_FACE (*(Triangle **)&damp_loc.on_floor)          /* 250 */
#define STAND_PLANE (*(Plane3D **)&damp_loc.standplane)        /* 254 */
#define BOARD_HEADING (*(float *)&damp_loc.count)              /* 268 */
#define CONTROL_STATE (*(DampControl *)damp_loc.inventory)    /* 274 */

#endif
