#ifndef MDK_TRAVERSE_H
#define MDK_TRAVERSE_H

#include "geometry.h"

typedef struct chunk chunk;
#pragma pack(1)
typedef struct alien_data alien_data;
typedef struct arena_struct arena_struct;
typedef struct Fan Fan;
struct alien_data {
    alien_data *next;
    int type, hitpts;
    badguy *model;
    byte motion[0x60 - 0x10];
    arena_struct *arena;
    byte bounds[0x7c - 0x64];
    int saveId;
    byte transform[0xec - 0x80];
    void *path;
    byte pathState[0x108 - 0xf0];
    void *cmdptr, *ordercmdptr, *death_command, *anim;
    byte commandState[0x138 - 0x118];
    alien_data *commander;
    float vpnz;
    void *soundno;
    int soundFrame;
    unsigned flags, status;
    void *hitsound, *diesound, *ambient, *ambname;
    void *wounds[8];
    byte collision[0x230 - 0x180];
    void *pauseloc;
    byte vars[0x24c - 0x234];
    void *gosubsr[4], *gosubsl[4];
    byte timers[12];
    alien_data *gluealien;
    byte limits[0x2b0 - 0x27c];
    void *standface, *standplane;
    alien_data *buddy;
    arena_struct *newarena;
    byte lines[0x302 - 0x2c0];
    void *context, *script, *command;
    int param;
    alien_data *target;
    void *commands[4];
    byte extra[8];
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
    Point3D bounds[2];
    Fan *fans;
    float normalzang;
};

typedef struct {
    int active;
    byte origin[20];
    arena_struct *arena;
    void *transient;
    byte motion[0xd4 - 0x20];
    unsigned kind;
    alien_data *owner;
    Object *part;
    int partIndex;
    byte extra[24];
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
