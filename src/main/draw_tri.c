/* Inferred path main/draw_tri.c from the PC function group. */
#include "draw_tri.h"
#include "mac_names.h"
matdef **draw_tri_materials;

#define LERP(a, b, t) ((a) + (t) * ((b) - (a)))

#define COPY_NEAR(a, uv_a, out, uv_out) \
    if (!((a)->clipflags & CLIP_NEAR)) { \
        ++count; \
        remaining_clip |= (a)->clipflags; \
        *(out) = *(a); \
        *(uv_out) = *(uv_a); \
        ++(out); \
        ++(uv_out); \
    }

#define COPY_INSIDE(plane, a, uv_a, out, uv_out) \
    if (!((a)->clipflags & (plane))) { \
        *(out) = *(a); \
        *(uv_out) = *(uv_a); \
        remaining_clip |= (a)->clipflags; \
        ++(out); \
        ++(uv_out); \
        ++count; \
    }

/* A new near-plane vertex may still lie outside a side plane. */
#define INTERSECT_NEAR(a, b, uv_a, uv_b, out, uv_out) \
    if (((a)->clipflags ^ (b)->clipflags) & CLIP_NEAR) { \
        edge_fraction = (0.05 - (a)->z) / ((b)->z - (a)->z); \
        (out)->x = LERP((a)->x, (b)->x, edge_fraction); \
        (out)->y = LERP((a)->y, (b)->y, edge_fraction); \
        (out)->z = 0.05; \
        (uv_out)->u = LERP((uv_a)->u, (uv_b)->u, edge_fraction); \
        (uv_out)->v = LERP((uv_a)->v, (uv_b)->v, edge_fraction); \
        if ((out)->x < -(out)->z) { \
            remaining_clip |= ((out)->clipflags = CLIP_LEFT); \
        } else if ((out)->x > (out)->z) { \
            remaining_clip |= ((out)->clipflags = CLIP_RIGHT); \
        } else if ((out)->y > (out)->z) { \
            remaining_clip |= ((out)->clipflags = CLIP_TOP); \
        } else if ((out)->y < -(out)->z) { \
            remaining_clip |= ((out)->clipflags = CLIP_BOTTOM); \
        } else { \
            (out)->clipflags = 0; \
            xform_pt3D2D(out); \
        } \
        ++count; \
        ++(out); \
        ++(uv_out); \
    }

#define LEFT_FRACTION(a, b) \
    (-(a)->z - (a)->x) / (((b)->z - (a)->z) + ((b)->x - (a)->x))
#define RIGHT_FRACTION(a, b) \
    ((a)->z - (a)->x) / (((b)->x - (a)->x) - ((b)->z - (a)->z))
#define TOP_FRACTION(a, b) \
    ((a)->z - (a)->y) / (((b)->y - (a)->y) - ((b)->z - (a)->z))
#define BOTTOM_FRACTION(a, b) \
    (-(a)->z - (a)->y) / (((b)->y - (a)->y) + ((b)->z - (a)->z))

/* After the X passes only the Y bounds need to be tested again. */
#define PROJECT_SIDE(out) \
    if ((out)->y > (out)->z) { \
        remaining_clip |= ((out)->clipflags = CLIP_TOP); \
    } else if ((out)->y < -(out)->z) { \
        remaining_clip |= ((out)->clipflags = CLIP_BOTTOM); \
    } else { \
        (out)->clipflags = 0; \
        xform_pt3D2D(out); \
    }

#define PROJECT_VERTICAL(out) \
    (out)->clipflags = 0; \
    xform_pt3D2D(out);

#define INTERSECT_PLANE(plane, ratio, depth, project, a, b, uv_a, uv_b, out, uv_out) \
    if (((a)->clipflags ^ (b)->clipflags) & (plane)) { \
        edge_fraction = ratio(a, b); \
        (out)->x = LERP((a)->x, (b)->x, edge_fraction); \
        (out)->y = LERP((a)->y, (b)->y, edge_fraction); \
        (out)->z = depth; \
        (uv_out)->u = LERP((uv_a)->u, (uv_b)->u, edge_fraction); \
        (uv_out)->v = LERP((uv_a)->v, (uv_b)->v, edge_fraction); \
        project(out) \
        ++(out); \
        ++(uv_out); \
        ++count; \
    }

/* Treat the closing edge separately so sequential edges can use pointer increments. */
#define CLIP_POLYGON(plane, ratio, depth, project) \
    if (remaining_clip & (plane)) { \
        first = in = points[active]; \
        first_uv = uv_in = uv[active]; \
        out = points[other]; \
        uv_out = uv[other]; \
        edges = count; \
        count = 0; \
        remaining_clip = 0; \
        while (--edges) { \
            COPY_INSIDE(plane, in, uv_in, out, uv_out) \
            INTERSECT_PLANE(plane, ratio, depth, project, in, in + 1, \
                            uv_in, uv_in + 1, out, uv_out) \
            ++in; \
            ++uv_in; \
        } \
        COPY_INSIDE(plane, in, uv_in, out, uv_out) \
        INTERSECT_PLANE(plane, ratio, depth, project, in, first, uv_in, first_uv, out, uv_out) \
        if (count < 3) \
            return; \
        other = active; \
        active ^= 1; \
    }
/* UNRESOLVED: same-size */
void draw_tri(Point3D2D *a, Point3D2D *b, Point3D2D *c,
              TexUV *uv_a, TexUV *uv_b, TexUV *uv_c, int material)
{
    /* Each clipping pass reads one buffer and writes the other. */
    int active, other;
    Point3D2D *out, *in, *first;
    TexUV *uv_out, *uv_in, *first_uv;
    int edges;
    Point3D2D points[2][10];
    TexUV uv[2][10];
    int count, remaining_clip;
    float edge_fraction;

    if (!drawscreen)
        return;
    if (a->clipflags & b->clipflags & c->clipflags)
        return;

    draw_tri_materials = materials.active_textures;
    remaining_clip = a->clipflags | b->clipflags | c->clipflags;
    if (!remaining_clip) {
        d3d_submit_triangle(0, 1, a, b, c, uv_a, uv_b, uv_c, material);
        return;
    }

    if (remaining_clip & CLIP_NEAR) {
        count = 0;
        out = points[0];
        uv_out = uv[0];
        remaining_clip = 0;

        /* Seed the polygon with the first vertex when it is visible. */
        if (!(a->clipflags & CLIP_NEAR)) {
            count = 1;
            remaining_clip = a->clipflags;
            *out = *a;
            *uv_out = *uv_a;
            ++out;
            ++uv_out;
        }
        INTERSECT_NEAR(a, b, uv_a, uv_b, out, uv_out)
        COPY_NEAR(b, uv_b, out, uv_out)
        INTERSECT_NEAR(b, c, uv_b, uv_c, out, uv_out)
        COPY_NEAR(c, uv_c, out, uv_out)
        INTERSECT_NEAR(c, a, uv_c, uv_a, out, uv_out)
    } else {
        points[0][0] = *a;
        points[0][1] = *b;
        points[0][2] = *c;
        uv[0][0] = *uv_a;
        uv[0][1] = *uv_b;
        uv[0][2] = *uv_c;
        count = 3;
    }

    active = 0;
    other = 1;
    CLIP_POLYGON(CLIP_LEFT, LEFT_FRACTION, -out->x, PROJECT_SIDE)
    CLIP_POLYGON(CLIP_RIGHT, RIGHT_FRACTION, out->x, PROJECT_SIDE)
    CLIP_POLYGON(CLIP_TOP, TOP_FRACTION, out->y, PROJECT_VERTICAL)
    CLIP_POLYGON(CLIP_BOTTOM, BOTTOM_FRACTION, -out->y, PROJECT_VERTICAL)

    if (remaining_clip)
        return;

    in = points[active];
    uv_in = uv[active];
    if (count != 3)
        d3d_submit_polygon(in, uv_in, material, count);
    else
        d3d_submit_triangle(0, 1, in, in + 1, in + 2,
                            uv_in, uv_in + 1, uv_in + 2, material);
}

#define SWAP_LINE_ENDPOINTS(bit) \
    if (a->clipflags & (bit)) { \
        Point3D2D *saved = a; \
        a = b; \
        b = saved; \
    }

void draw_line_3d(Point3D2D *a, Point3D2D *b, int color)
{
    /* Keep local copies of the endpoints that can be changed by clipping. */
    struct { Point3D2D b, a; } clipped;
    int clip;
    float fraction;

    if (a->clipflags & b->clipflags)
        return;

    clip = a->clipflags | b->clipflags;
    if (clip) {
        if (a->clipflags) {
            clipped.a = *a;
            a = &clipped.a;
        }
        if (b->clipflags) {
            clipped.b = *b;
            b = &clipped.b;
        }

        if (clip & CLIP_NEAR) {
            SWAP_LINE_ENDPOINTS(CLIP_NEAR)
            fraction = (0.05 - a->z) / (b->z - a->z);
            b->x = a->x + (b->x - a->x) * fraction;
            b->y = a->y + (b->y - a->y) * fraction;
            b->z = 0.05;
            if (b->x < -b->z)
                b->clipflags = CLIP_LEFT;
            else if (b->x > b->z)
                b->clipflags = CLIP_RIGHT;
            else if (b->y > b->z)
                b->clipflags = CLIP_TOP;
            else if (b->y < -b->z)
                b->clipflags = CLIP_BOTTOM;
            else {
                b->clipflags = 0;
                xform_pt3D2D(b);
            }
            clip = a->clipflags | b->clipflags;
        }

        if (clip & CLIP_LEFT) {
            SWAP_LINE_ENDPOINTS(CLIP_LEFT)
            fraction = (-a->z - a->x) / ((b->z - a->z) + (b->x - a->x));
            b->x = a->x + fraction * (b->x - a->x);
            b->y = a->y + (b->y - a->y) * fraction;
            b->z = -b->x;
            if (b->y > b->z)
                b->clipflags = CLIP_TOP;
            else if (-b->z > b->y)
                b->clipflags = CLIP_BOTTOM;
            else {
                b->clipflags = 0;
                xform_pt3D2D(b);
            }
            clip = a->clipflags | b->clipflags;
        }

        if (clip & CLIP_RIGHT) {
            SWAP_LINE_ENDPOINTS(CLIP_RIGHT)
            fraction = (a->z - a->x) / ((b->x - a->x) - (b->z - a->z));
            b->x = a->x + fraction * (b->x - a->x);
            b->y = a->y + (b->y - a->y) * fraction;
            b->z = b->x;
            if (b->y > b->z)
                b->clipflags = CLIP_TOP;
            else if (-b->z > b->y)
                b->clipflags = CLIP_BOTTOM;
            else {
                b->clipflags = 0;
                xform_pt3D2D(b);
            }
            clip = a->clipflags | b->clipflags;
        }

        if (clip & CLIP_TOP) {
            SWAP_LINE_ENDPOINTS(CLIP_TOP)
            fraction = (a->z - a->y) / ((b->y - a->y) - (b->z - a->z));
            b->x = a->x + (b->x - a->x) * fraction;
            b->z = b->y = a->y + (b->y - a->y) * fraction;
            b->clipflags = 0;
            xform_pt3D2D(b);
            clip = a->clipflags;
        }

        if (clip & CLIP_BOTTOM) {
            SWAP_LINE_ENDPOINTS(CLIP_BOTTOM)
            fraction = (-a->z - a->y) / ((b->y - a->y) + (b->z - a->z));
            b->x = a->x + (b->x - a->x) * fraction;
            b->z = -(b->y = a->y + (b->y - a->y) * fraction);
            b->clipflags = 0;
            xform_pt3D2D(b);
            clip = a->clipflags;
        }
    }

    if (!clip)
        d3d_submit_line(a, b, color, color);
}
