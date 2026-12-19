#ifndef MDK_OPTD3D_TYPES_H
#define MDK_OPTD3D_TYPES_H

#include "materials.h"
#include "drawtri.h"
#include "xform3d.h"

#include "glass.h"

/* Texture size bits in renderer_options. */
#define OPT_SIZE_SHIFT 30
#define OPT_SIZE_STEP 0x40000000UL

/* Timed stages of the Direct3D test. */
#define D3D_STAGE_SECONDS 2.0
#define D3D_STAGE_LIMIT 8

extern unsigned long renderer_options, device_caps;
extern int max_texture_size;
#include <fields.h>

void d3d_reset_batch(struct Batch *);
void normalize_vector(Point3D *);
void draw_effect(Point3D2D *, Point3D2D *, int, int);
void draw_test_gradient(Point3D2D *, Point3D2D *, Point3D2D *, int, int, int);
void draw_test_line(Point3D2D *, Point3D2D *, int);
void draw_tri(Point3D2D *, Point3D2D *, Point3D2D *,
                         TexUV *, TexUV *, TexUV *, int);

#endif
