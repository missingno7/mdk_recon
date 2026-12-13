#ifndef MDK_XFORM3D_H
#define MDK_XFORM3D_H

#include "projected.h"


void transformPoint(float *, Point3D *, Point3D *);
void project_point(float *, Point3D *, Point3D2D *);
void xform_set_scr(int mode);
void matmult(float *, float *, float *);
void make_xform_deg_xyzs(float angx, float angy, float angz, float scale, float tx, float ty, float tz, float *mat);
float sind(float angle);

#endif
