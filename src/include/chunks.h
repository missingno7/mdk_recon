#ifndef MDK_CHUNKS_H
#define MDK_CHUNKS_H

#include "traverse.h"

struct bsp_object;
struct streamer;

#pragma pack(1)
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
    int flags;
    float spd[3];
    int life, priority, smokefreq, defsmokefreq;
    arena_struct *newarena;
};
#pragma pack()
matdef *CHUNK_GetBlit(char *);

#endif
