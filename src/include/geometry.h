#ifndef MDK_GEOMETRY_H
#define MDK_GEOMETRY_H

#include "mdk.h"

#pragma pack(1)
typedef struct { float x, y, z; } Point3D;
typedef struct { float u, v; } TexUV;
typedef struct { Point3D min, max; } BoundBox;
typedef struct {
    unsigned short t1, t2, t3;
    short matindx;
    TexUV tx1, tx2, tx3;
    union { int flags; struct matdef **matlkup; } extra;
} Triangle;

/* Triangle flag shared by visibility changes and collision. */
#define TRI_NO_COLLISION 0x20

typedef struct matdef {
    int pow2, xsize, ysize, opts;
    union { struct matdef *blit; TexUV *uv; int xmask; } mmask;
    union { TexUV *uv; int ymask; } mmask2;
    int ymask;
    union { float MinNonPerspDist; unsigned signature; } distance;
    float NonPerspectiveFactor;
    byte *bitmap;
    char name[12];
    struct TextureSlot *texture;
} matdef;

typedef struct Object {
    char oname[12];
    int nverts, ntris;
    Point3D *verts;
    Triangle *tris;
    void *tfvertbase;
    Point3D pivot;
    BoundBox bbox, tf_bbox;
} Object;

typedef struct badguy {
    char ename[9]; unsigned char epad, overlaid, HoldPart; int AttachParts;
    struct matdef **matlkup; struct matdef *blit; int nmats, numobjs;
    struct Object *objlist; Point3D refs[8]; struct badguy *debris;
} badguy;
#pragma pack()
void make_xform_deg(float angx, float angy, float angz, float scl, float tx, float ty, float tz, float *mat);
void sincosd(float angle, float *s, float *c);

#endif
