#ifndef MDK_OPTD3D_TYPES_H
#define MDK_OPTD3D_TYPES_H

#include "materials.h"
#include "drawtri.h"
#include "xform3d.h"

#pragma pack(1)
typedef struct {
    byte blue, green, red, alpha;
} TestColor;
#pragma pack()

extern unsigned long renderer_options, device_caps;
extern int max_texture_size;
extern TestColor glass_rgba_or_stream_alpha[4];
extern float g_frame_dt;

void d3d_reset_batch(struct Batch *);
void refresh_colors(void);
void set_palette(byte *, int);
void normalize_vector(Point3D *);
void draw_effect(Point3D2D *, Point3D2D *, int, int);
void draw_test_gradient(Point3D2D *, Point3D2D *, Point3D2D *, int, int, int);
void draw_test_line(Point3D2D *, Point3D2D *, int);
void model_draw_triangle(Point3D2D *, Point3D2D *, Point3D2D *,
                         TexUV *, TexUV *, TexUV *, int);

#endif
