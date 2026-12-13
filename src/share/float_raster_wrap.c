/* Inferred path share/float_raster_wrap.c from the PC function group. */
#include "xform3d.h"

struct RasterContext;
extern void raster_triangle_sorted(struct RasterContext *, const Point3D2D *,
                                   const Point3D2D *, const Point3D2D *);
/* UNRESOLVED: held */
void raster_triangle_clipped(struct RasterContext *raster, const Point3D2D *a,
                             const Point3D2D *b, const Point3D2D *c)
{
    const Point3D2D *swap;

    if (0.0f > a->sx || 0.0f > a->sy ||
        0.0f > b->sx || 0.0f > b->sy ||
        0.0f > c->sx || 0.0f > c->sy ||
        a->sx >= 600.0f || a->sy >= 360.0f ||
        b->sx >= 600.0f || b->sy >= 360.0f ||
        c->sx >= 600.0f || c->sy >= 360.0f)
        return;

    if (a->sy > b->sy) {
        swap = a;
        a = b;
        b = swap;
    }
    if (b->sy > c->sy) {
        swap = b;
        b = c;
        c = swap;
    }
    if (a->sy > b->sy) {
        swap = a;
        a = b;
        b = swap;
    }
    raster_triangle_sorted(raster, a, b, c);
}
