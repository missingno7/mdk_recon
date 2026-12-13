#ifndef MDK_TRAVERSE_H
#define MDK_TRAVERSE_H

#include "geometry.h"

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
            byte lost_part;
            signed char hitType, hitPart;
            byte hitFlags;
            int hitCount;
            float hitAngle, hitPitch;
            float pausetime;
        };
    };
    byte *pauseloc;
    byte vars[0x24c - 0x234];
    void *gosubsr[4], *gosubsl[4];
    unsigned short timers[5];
    byte gluePart, glueRef;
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

typedef struct {
    Point3D pos;
    byte motion[0x4c - 12];
    arena_struct *player_arena;
    byte cursor[20];
    alien_data *attachment;
    byte view[0xa8 - 0x68];
    arena_struct *second_arena;
    byte camera[0xdc - 0xac];
    alien_data *focus;
    byte movement[0x114 - 0xe0];
    void *contact1, *contact2;
    int contactFlags;
    void *contact3, *contact4;
    byte surface[12];
    arena_struct *g_current_arena;
    int active, mode, disable_neighbour_test, neighbour;
    byte angles[0x164 - 0x148];
    arena_struct *from, *to;
    int transition;
    arena_struct *next;
    byte state[0x1c4 - 0x174];
    alien_data *platform_object;
    byte palettes[12];
    void *palette[16];
    byte collision[0x250 - 0x214];
    void *on_floor, *standplane;
    int floorState[2];
    alien_data *decoy, *interesting_bomb;
    int count;
    alien_data *touched_objects, *mount;
    byte inventory[0x2ac - 0x274];
    void *temporary;
    int counters[2];
    alien_data *health_bar_object;
    int delay;
    arena_struct *teleport;
    byte extra[16];
} Damp;
#pragma pack()

#endif
