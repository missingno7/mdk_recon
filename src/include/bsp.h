#ifndef MDK_BSP_H
#define MDK_BSP_H

#include "geometry.h"

#pragma pack(1)
typedef struct { float A, B, C, D; } Plane3D;
typedef struct BspNode {
    Plane3D pln;
    short negidx, posidx;
    unsigned short samecnt;
    short sameidx;
    unsigned short oppcnt;
    short oppidx;
    unsigned char *pospvs, *negpvs;
    void *front, *rear;
} BspNode;
#pragma pack()
int point_in_triangle(Point3D *, Plane3D *, Point3D *, Point3D *, Point3D *);

#endif
