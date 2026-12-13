#ifndef MDK_PROJECTED_H
#define MDK_PROJECTED_H

#include "geometry.h"

#pragma pack(1)
typedef struct {
    float x, y, z, sx, sy;
    int clipflags;
} Point3D2D;
#pragma pack()

#endif
