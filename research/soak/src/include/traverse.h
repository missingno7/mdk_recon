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

/* Traversal flags and level records. */
#define CAMERA_BLOCKER 0x1000000
#define TRANSFER_ON_ACTIVATION 0x100000
#define ARENA_OVERLAY 1
#define ARENA_MUSIC 2
#define HOT_CONNECT 6
#define CONNECT_ID_BASE 1000
#define END_LEVEL_REQUEST ((arena_struct *)-1)

/* Last slots in the level's alien and fan pools. */
#define LAST_ALIEN_SLOT 399
#define LAST_FAN_SLOT 31

/* Actor platform-lock flag and protected-health threshold. */
#define PLATFORM_LOCK 0x800000
#define INDESTRUCTIBLE_HP 65000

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
    union { byte *cmdptr; int trail_length; };
    byte *ordercmdptr, *death_command;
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
    union { alien_data *commander; int commander_id; };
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
            Point3D contact;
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
    union { alien_data *gluealien; int gluealien_id; };
    union {
        /* Script scratch overlays these limits with stuckcnt, stuckdcnt and stuckdiff from the PS1
         * actor. */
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
    union { alien_data *buddy; int buddy_id; };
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
#ifdef MDK_NATIVE
    /* Keep the trailing union and subsequent actors aligned after the 66-byte line record. */
    byte line_padding[2];
#endif
    union {
        struct { void *context;
                 union { void *script; int idindex; };
                 union { void *command; int command_value; };
                 int param;
                 union { alien_data *target; int target_flags; };
                 void *commands[4]; byte extra[8]; };
        struct { byte reserved[3 * sizeof(void *)]; short part_hp[8], part_max[8]; };
        struct { byte reserved[20]; float width, reserved_scale, height; char name[12]; } blit;
        struct { float threshold, slow, middle, fast; } pathSpeed;
        struct { float speed, length, accel, targetYaw; } pendulum;
        struct {
            arena_struct *otherArena;
            struct AlienAnim *open, *close;
            float radius;
            union { struct { byte flags, visibility; short delay; }; void *flag_slot; };
            char *opened, *opening, *closed, *closing;
            unsigned long hideClosed, hideOpen;
        } door;
        struct {
            int stage, tooth;
            unsigned kind;
            int ticks;
            union { alien_data *chute; int chute_id; };
            byte tail[24];
        } pickup;
        struct { union { Point3D *target; int target_id; }; float delay; } cow;
        int wobbleRising;
        struct { float rotation[9], rotation_radius; };
        struct { float duration, elapsed; };
    };
};

struct Fan {
    Fan *next;
    arena_struct *arena;
    void *script;
    byte state[60];
};

#ifdef MDK_NATIVE
/* The loader populates a runtime arena. Its output pointers require natural alignment. */
#pragma pack(push, 8)
#endif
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

#ifdef MDK_NATIVE
#pragma pack(pop)
#endif
typedef struct bullet_data {
    union { int state, active; };
    float vpn, vpnz, tilt;
    int timer, view_ticks;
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
    union { alien_data *lockalien, *owner; int owner_id; };
    union { Object *lockpart, *part; int has_part; };
    union { int lockindex, partIndex; void *mortar_path; };
    union { byte extra[24]; struct { float speed, angvel[2], zspeed; int frame, bflags; }; };
} Bullet;

/* The player ("Damp"). One object of 724 bytes: traverse.c clears it with one memset and the save game copies it whole.
 *
 * Names. The PS1 port has these fields as separate globals damp_loc, damp_arena, damp_vpn, ...; a member here has
 * that name without the prefix wherever the variable at this place is identified (research/final1/damp/names.csv
 * gives the evidence per member). `damp_loc` itself is the PS1 name of the first member, the position; the PC
 * symbol for the whole record is not known, so the catalog keeps that name for the record's address.
 * collis, stats and teleport are the PS1 structures AlCol, dampy_stats and dampy_teleport. They are written out
 * here without type names: a new typedef in this header moves the BSS of units that include it (Watcom orders
 * a unit's uninitialised data by groups of 25 declarations).
 * The pointer members that the save game stores as indices have an `_id` twin.
 * Angles are degrees, speeds are world units per tick (1/30 s), times are ticks unless a comment says seconds. */
typedef struct {
    Point3D pos;                                                    /* 000 PS1 damp_loc */
    Point3D lastloc;
    Point3D2D tloc;
    float vpn;                                                      /* 030 heading */
    BoundBox bbox;
    arena_struct *arena;                                            /* 04c the arena the player is in */
    int cursor_x, cursor_y;
    struct {                                                        /* 058 PS1 AlCol: the alien stood on */
        union { int flags; byte flag_bits; };
        float alplatheight, platlockheight;
        union { alien_data *alplat; int alplat_id; };
        int alplatobj;
    } collis;
    int enemies, gravity, enable_control, firing;
    float zvel;
    int hang, chuting;                                              /* 084 parachute open */
    float falling;
    int jumping, hold, landing, newturnhyst, jump_lock;
    int sniper, snipergo;
    arena_struct *arenashow; /* 0a8 resident neighbor, drawn when arenashowon is set */
    int arenashowon, anim, animlast, animframe;
    float run_frame;
    int animpri, animdir, fwdbck, enemylock;
    Point3D lock_offset;
    union { alien_data *lockalien; int lockalien_id; };
    float lock_scale;                                               /* 0e0 */
    int gametimer;
    float shakesize;
    int shake_lx[2], shake_ly[2];
    float sshakex, sshakey;
    int idle, tracking, view_active, bullet_hyst;
    struct ssam *song_a, *song_b;                                   /* 114 */
    int song_volume;
    struct ssam *previous_song_a, *previous_song_b;
    int previous_song_volume, alerting, exit_alarm_ticks;
    arena_struct *current_arena;
    int active, sturbo, mat_loading, corr_loading;
    union { int bullet_view; float speed; };                        /* 148 two files read this word with two types */
    float forward, side, turn, zoom_speed;                          /* 14c PS1 damp_inertia[4] */
    float lookud, hurtmeter;
    arena_struct *oldarena, *oldarenashow;
    int song_loading;
    arena_struct *song_overlay;
    char music[12], ambient[12];                                    /* 174 */
    float vars[4];
    unsigned long varflags;
    int level_ending, flight, flashlut, flashlutlast, hurtlut;
    union { int hurtlutlast; float fade; };                         /* 1b4 two files read this word with two types */
    float pivot_distance, pivot_height;
    int sprite_scale;
    union { alien_data *alienplat; int alienplat_id; };
    unsigned platform_mask;                                         /* 1c8 */
    int platlocked, palette_count;
    struct ssam *ovsounds[16];
    float indestructible;                                           /* 214 */
    int airstrike;
    Point3D airstriketarget;
    int sliding, wind_zone;
    float slide_velocity[2], slide_limit;
    Point3D slide_normal;
    float push_x, push_y;
#ifdef MDK_NATIVE
    /* The collision code writes the floor plane through a pointer to this slot. */
    int floor_padding;
#endif
    Triangle *standface;                                            /* 250 the floor face under the player */
    void *standplane;                                               /* 254 Plane3D *: see STAND_PLANE in tr_damp.h */
    int activepowerup, teeth_in_flight;
    union { alien_data *decoy; int decoy_id; };
    union { alien_data *wmib; int wmib_id; };                       /* 264 the World's Most Interesting Bomb */
    union { float targetvpn; int count; };                          /* 268 */
    union { alien_data *aliencoll; int aliencoll_id; };
    union { alien_data *controlalien; int controlalien_id; };       /* 270 what the player rides or steers */
    int draw_flags, fadedout;
    struct {                                                        /* 27c PS1 dampy_stats: cg chain gun, sg sniper gun */
        int num_cg_shots, num_cg_hits, num_sg_shots, num_sg_hits, numheadkills, naliens, nkills;
    } stats;
    float scope_scale_x, scope_scale_y;
    int muse_action, brun_bombs;
    float brun_bomb_timer;
#ifdef MDK_NATIVE
    /* Align the list head accessed through badguy ** in clear_dead_aliens. */
    int debris_padding;
#endif
    badguy *debris_list;
    int cheats_used;
    float alienhealth_timer;
    union { alien_data *alienhealth; int alienhealth_id; };
    int death_timer;
    struct {                                                        /* 2c0 PS1 dampy_teleport: newarena NULL = none pending */
        arena_struct *newarena;
        float x, y, z, vpn;
    } teleport;
} Damp;
#pragma pack()

#endif
