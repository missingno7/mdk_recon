#ifndef MDK_XFORM3D_H
#define MDK_XFORM3D_H

#include "projected.h"


void transformPoint(float *, Point3D *, Point3D *);
void project_point(float *, Point3D *, Point3D2D *);
void set_projection(int);
void matmult(float *, float *, float *);
void make_xform_deg_xyzs(float, float, float, float, float, float, float, float *);
float sin_deg(float);

#endif
