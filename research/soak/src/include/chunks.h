#ifndef MDK_CHUNKS_H
#define MDK_CHUNKS_H

#include "traverse.h"

struct bsp_object;
struct streamer;

#pragma pack(1)

/* Chunk flags for resources released with the list entry. */
#define CHUNK_OWNS_OBJECTS 2
#define CHUNK_OWNS_STREAMER 4

/* Chunk impact and streamer timing. */
#define CHUNK_IMPACT_TICKS 20
#define STREAMER_DEG_PER_SEC 720.0
#define STREAMER_SPIRAL_DEG 1440

struct chunk {
    chunk *next, *prev;
    arena_struct *arena;
    int (*runme)(chunk *);
    void (*drawme)(struct bsp_object *);
    float mat[12], dmat[12];
    BoundBox bbox;
    union {
        struct {
            int ntris, nverts;
            byte basecol;
            signed char ncols;
            Triangle tris[4];
            Point3D normals[4], verts[4];
        } chunk;
        struct { int nobjs; matdef **matlkup; struct Object *objlist; } object;
        struct { struct streamer *streamer; } streamer;
    } data;
#ifdef MDK_NATIVE
    /* The packed geometry ends on a halfword. Keep subsequent chunk matrices aligned. */
    byte data_padding[2];
#endif
    int flags;
    float spd[3];
    int life, priority, smokefreq, defsmokefreq;
    arena_struct *newarena;
};
#pragma pack()
matdef *CHUNK_GetBlit(char *);

#endif
