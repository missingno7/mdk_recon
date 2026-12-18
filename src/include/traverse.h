#ifndef MDK_TRAVERSE_H
#define MDK_TRAVERSE_H

#include "geometry.h"
#include "projected.h"

typedef struct chunk chunk;
#pragma pack(1)
typedef struct alien_data alien_data;
typedef struct arena_struct arena_struct;
typedef struct Fan Fan;

struct AlienAnim {
    float speed;
    int npieces, nframes;
    unsigned long offpieces[1];
};
struct hotspot_struct {
    int type;
    union { int id, info; };
    union { int param, info2; };
    union { BoundBox area; struct { Point3D pos; union { Point3D max; float params[3]; }; }; };
};

struct PathKey {
    int time;
    Point3D pos, incoming, outgoing;
};
struct PathData { int nkeys; struct PathKey keys[1]; };

/* Packed PC actor with overlays for save records, animation and script state. */
struct alien_data {
    alien_data *next;
    union { int type; struct { unsigned short atype; byte alive, target_kind; }; };
    int hitpts;
    badguy *model;
    union {
        byte motion[0x50];
        struct {
            Point3D pos, origin, vel;
            float speed, maxspeed, accel, decel, ainertia, ginertia;
            float vpn, last_vpn, tilt, scale, flooroff;
        };
    };
    arena_struct *arena;
    union {
        byte bounds[24];
        struct {
            int minsx, minsy, maxsx, maxsy;
            float minz, maxz;
        };
    };
    union {
        float tform[12];
        struct {
            int saveId;
            byte transform[0xac - 0x80];
            float rmat[12];
            float frameno, framespd;
            short iframeno, pathpause;
            float pathspd;
        };
    };
    struct PathData *path;
    union {
        byte pathState[24];
        struct {
            float pathidx;
            Point3D pathoff;
            float pathangle, pathleftoff;
        };
    };
    byte *cmdptr, *ordercmdptr, *death_command;
    struct AlienAnim *anim;
    union {
        byte commandState[32];
        struct {
            short animpause;
            byte rank, report_rank;
            union { short timeout, stream_frame; };
            byte action, cmdopt;
            Point3D homein, homein2;
        };
    };
    alien_data *commander;
    float vpnz;
    char *soundno;
    union { int soundFrame; struct { short soundfr, id; }; };
    unsigned flags, status;
    char *hitsound, *diesound;
    struct s3d *ambient;
    char *ambname;
    chunk *wounds[8];
    union {
        byte collision[0xb0];
        struct {
            Point3D lastpos, moved;
            BoundBox bbox;
            Point3D refs[8];
            byte contact[12];
            signed char lost_part, hitType, hitPart;
            byte hitFlags;
            int hitCount;
            float hitAngle, hitPitch;
            float pausetime;
        };
    };
    byte *pauseloc;
    byte vars[0x24c - 0x234];
    void *gosubsr[4], *gosubsl[4];
    byte timers[10], gluePart, glueRef;
    alien_data *gluealien;
    union {
        byte limits[52];
        struct {
            BoundBox limitbox;
            Point3D push;
            byte movement[2];
            unsigned short max_hp;
            byte moreLimits[12];
        };
    };
    void *standface, *standplane;
    alien_data *buddy;
    arena_struct *newarena;
    union {
        byte lines[0x42];
        struct {
            float touchscale, hitrange;
            unsigned long objhideflags;
            byte lineState[4];
            byte linecolour, lineflags;
            Point3D line[2][2];
        };
    };
    union {
        struct { void *context, *script, *command; int param; alien_data *target;
                 void *commands[4]; byte extra[8]; };
        struct { byte reserved[12]; short part_hp[8], part_max[8]; };
        struct { byte reserved[20]; float width, reserved_scale, height; char name[12]; } blit;
        struct { float threshold, slow, middle, fast; } pathSpeed;
        struct { float speed, length, accel, targetYaw; } pendulum;
        struct {
            arena_struct *otherArena;
            struct AlienAnim *open, *close;
            float radius;
            byte flags, visibility;
            short delay;
            char *opened, *opening, *closed, *closing;
            unsigned long hideClosed, hideOpen;
        } door;
        struct {
            int stage, tooth;
            unsigned kind;
            int ticks;
            alien_data *chute;
        } pickup;
        struct { Point3D *target; float delay; } cow;
        int wobbleRising;
        float rotation[9];
    };
};

struct Fan {
    Fan *next;
    arena_struct *arena;
    void *script;
    byte state[60];
};

struct arena_struct {
    char name[10], dummy[2];
    int nverts, ntris, nnodes, nmats;
    char *matnames;
    matdef **matlkup;
    Point3D *verts;
    Triangle *tris;
    struct BspNode *nodes;
    byte *pvs;
    void *tfvertbase;
    int nhot;
    struct hotspot_struct *hotlist;
    byte *palette;
    int flags;
    float vars[4];
    int varflags;
    struct { chunk *next, *prev; arena_struct *arena; } chunk;
    alien_data *alive_alien;
    byte bspcolflg[16], bspvisflg[16];
    int bspviscmd[16], bspvisdamage[16];
    int bspvisoff1, bspvisoff2, bspvisoff3;
    alien_data control;
    union { Point3D bounds[2]; BoundBox bbox; };
    Fan *fans;
    float normalzang;
};

typedef struct bullet_data {
    union { int state, active; };
    float vpn, vpnz, tilt;
    int timer, timer2;
    arena_struct *arena;
    union { badguy *enemy; void *transient; };
    Point3D pos;
    int minsx, minsy, maxsx, maxsy;
    float minz, maxz;
    float tform[12], rmat[12];
    BoundBox bbox;
    float camdist;
    Point3D campos;
    float camwidth;
    int type;
    union { void (*moveme)(struct bullet_data *); unsigned kind; };
    union { alien_data *lockalien, *owner; };
    union { Object *lockpart, *part; };
    union { int lockindex, partIndex; };
    union { byte extra[24]; struct { float speed, angvel[2], zspeed; int frame, bflags; }; };
} Bullet;

/* The player. One object of 724 bytes in the original: the save game copies it whole. The fields that the PS1 symbols
 * list as separate damp_ variables keep those names here. The byte ranges are views that some files still use. */
typedef struct {
    Point3D pos;
    union {                                                         /* 00c */
        byte motion[0x4c - 12];
        struct { Point3D lastloc; Point3D2D tloc; float vpn; BoundBox bounds; };
    };
    arena_struct *player_arena;
    union {                                                         /* 050 */
        byte cursor[20];
        struct {
            int cursor_x, cursor_y;
            union { int collis; byte collis_flags; };
            float plat_z, foot_offset;
        };
    };
    alien_data *attachment;
    union {                                                         /* 068 */
        byte view[0xa8 - 0x68];
        struct {
            int contact_mask, enemies, enable_motion, enable_control, firing;
            float zvel;
            int hang, jumping; /* +0x84 is DampAir.chute in tr_damp. */
            float falling;
            int unknown_8c[3], newturnhyst, unknown_9c, sniper_mode, snipergo;
        };
    };
    arena_struct *arenashow;
    union {                                                         /* 0ac */
        byte camera[0xdc - 0xac];
        struct {
            int arenashowon, anim, animlast, animframe;
            float run_frame;
            int animpri, animdir, fwdbck, locked_object;
            Point3D lock_offset;
        };
    };
    alien_data *focus;
    union {                                                         /* 0e0 */
        byte movement[0x114 - 0xe0];
        struct {
            float lock_scale;
            int gametimer;
            float shake;
            int shake_lx[2], shake_ly[2];
            float sshakex, sshakey;
            int idle, tracking, view_active, target_ticks;
        };
    };
    struct ssam *song_a, *song_b;
    int song_volume;
    struct ssam *previous_song_a, *previous_song_b;
    int previous_song_volume, alarm_ticks, exit_alarm_ticks;
    arena_struct *g_current_arena;
    int active, sturbo, mat_loading, corr_loading;
    union {                                                         /* 148 */
        byte angles[0x164 - 0x148];
        struct { int bullet_view; float forward, side, turn, zoom_speed, pitch, hurtmeter; };
    };
    arena_struct *oldarena, *oldarenashow;
    int song_loading;
    arena_struct *song_overlay;
    union {                                                         /* 174 */
        byte state[0x1c4 - 0x174];
        struct {
            char music[12], ambient[12];
            float vars[4];
            unsigned long varflags;
            int level_ending, flight, white_flash, last_white_flash, red_flash, last_red_flash;
            float pivot_distance, pivot_height;
            int sprite_scale;
        };
    };
    alien_data *platform_object;
    union {                                                         /* 1c8 */
        byte palettes[12];
        struct { unsigned platform_mask; int ledge_state, palette_count; };
    };
    struct ssam *overlay_sounds[16];
    union {                                                         /* 214 */
        byte collision[0x250 - 0x214];
        struct {
            float immunity;
            int airstrike;
            Point3D strike_target;
            int sliding, wind_zone;
            float slide_velocity[2], slide_limit;
            Point3D slide_normal;
            float push_x, push_y;
        };
    };
    void *on_floor, *standplane;
    int activepowerup, teeth_in_flight;
    alien_data *decoy, *interesting_bomb;
    int count;
    alien_data *touched_objects, *mount;
    union {                                                         /* 274 */
        byte inventory[0x2ac - 0x274];
        struct {
            int draw_flags, fadedout, fire_ticks, on_target_ticks, rounds_fired, hits, headshots;
            int enemies_created, enemies_killed;
            float scope_scale_x, scope_scale_y;
            int cutscene, bombs;
            float bomb_delay;
        };
    };
    badguy *debris;
    int used_codes;
    float health_bar_seconds;
    alien_data *health_bar_object;
    int delay;
    arena_struct *teleport;
    Point3D teleport_pos;
    float teleport_angle;
} Damp;
#pragma pack()

#endif
