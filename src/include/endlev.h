#ifndef MDK_ENDLEV_H
#define MDK_ENDLEV_H

#include "traverse.h"

#pragma pack(1)
typedef struct endpolyrec {
    struct endpolyrec *next;
    Triangle *mytri;
    arena_struct *arena;
    float z;
} EndPolyRec;

typedef struct bsp_object {
    struct bsp_object *next;
    void (*func)(struct bsp_object *);
    float avgz;
    int flags;
} BspObject;

typedef struct endpoly {
    BspObject BspObj;
    struct endpoly *next;
    Triangle me;
    Point3D vertices[4];
    arena_struct *arena;
    int (*fn)(struct endpoly *);
    float angvel, vel[3];
    float *tumble;
} EndPoly;

typedef struct endlev {
    unsigned char *ReservedMem;
    EndPolyRec *FreePolyRec;
    EndPoly *FreePoly;
    EndPolyRec SortedPolyRecs;
    EndPoly EndPolys;
    int finished, ntri, maxendpolys, nFreePolys;
    Point3D cpos;
    float maxarea, maxmovedht, angvel_accel, z_accel;
    unsigned char startlut[768], lut[768];
    int fadetowhite;
} ENDLEV;
#pragma pack()
typedef char EndlevSize[(sizeof(void *) != 4 || (sizeof(ENDLEV) == 1744)) ? 1 : -1];
extern ENDLEV endlev;

#endif
