#ifndef MDK_DRAW_TRI_H
#define MDK_DRAW_TRI_H

#include "drawtri.h"
#include "xform3d.h"
#include "materials.h"
#include "mdkstate.h"
#include "win_types.h"

enum {
    CLIP_Y_MAX = 1,
    CLIP_Y_MIN = 2,
    CLIP_RIGHT = 4,
    CLIP_LEFT = 8,
    CLIP_NEAR = 16
};

void xform_pt3D2D(Point3D2D *pt);
void d3d_submit_line(Point3D2D *, Point3D2D *, int, int);
void d3d_submit_triangle(int, int, Point3D2D *, Point3D2D *, Point3D2D *,
                         TexUV *, TexUV *, TexUV *, int);
void d3d_submit_fan(Point3D2D *, TexUV *, int, int);

#endif
