#ifndef MDK_XFORM3D_H
#define MDK_XFORM3D_H

#include "geometry.h"

#pragma pack(1)
typedef struct {
    float x, y, z, sx, sy;
    int clipflags;
} Point3D2D;
#pragma pack()


void transformPoint(float *, Point3D *, Point3D *);
void project_point(float *, Point3D *, Point3D2D *);
void set_projection(int);
void matmult(float *, float *, float *);
void make_xform_deg_xyzs(float, float, float, float, float, float, float, float *);
float sin_deg(float);

#endif
