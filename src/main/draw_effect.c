/* Inferred path main/draw_effect.c from the PC function group. */
#include "xform3d.h"

enum {
    CLIP_TOP = 1, CLIP_BOTTOM = 2, CLIP_RIGHT = 4,
    CLIP_LEFT = 8, CLIP_NEAR = 16
};

void project_clipped_point(Point3D2D *);
void emit_effect_line(Point3D2D *, Point3D2D *, int, int);
/* UNRESOLVED: stack-slots */
void draw_effect(Point3D2D *a, Point3D2D *b, int color_a, int color_b)
{
    struct {
        Point3D2D b, a;
    } clipped;
    Point3D2D *point;
    int color;
    int flags;
    float weight_a, weight_b;
    int clipped_color_a, clipped_color_b;

    if (a->clipflags & b->clipflags)
        return;

    flags = a->clipflags | b->clipflags;
    weight_a = weight_b = 1;

    if (flags) {
        float weight, fraction;

        if (a->clipflags) {
            clipped.a = *a;
            a = &clipped.a;
        }
        if (b->clipflags) {
            clipped.b = *b;
            b = &clipped.b;
        }

#define SWAP_ENDPOINTS() do {               \
            point = a; a = b; b = point;    \
            color = color_a;                 \
            color_a = color_b;               \
            color_b = color;                 \
            weight = weight_a;               \
            weight_a = weight_b;             \
            weight_b = weight;               \
        } while (0)

        if (flags & CLIP_NEAR) {
            if (a->clipflags & CLIP_NEAR)
                SWAP_ENDPOINTS();
            fraction = (0.05 - a->z) / (b->z - a->z);
            b->x = (b->x - a->x) * fraction + a->x;
            b->y = (b->y - a->y) * fraction + a->y;
            b->z = 0.05f;
            weight_b *= fraction;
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
                project_clipped_point(b);
            }
            flags = a->clipflags | b->clipflags;
        }
        if (flags & CLIP_LEFT) {
            if (a->clipflags & CLIP_LEFT)
                SWAP_ENDPOINTS();
            fraction = (-a->z - a->x) / ((b->z - a->z) + (b->x - a->x));
            b->x = a->x + fraction * (b->x - a->x);
            b->y = (b->y - a->y) * fraction + a->y;
            b->z = -b->x;
            weight_b *= fraction;
            if (b->y > b->z)
                b->clipflags = CLIP_TOP;
            else if (b->y < -b->z)
                b->clipflags = CLIP_BOTTOM;
            else {
                b->clipflags = 0;
                project_clipped_point(b);
            }
            flags = a->clipflags | b->clipflags;
        }
        if (flags & CLIP_RIGHT) {
            if (a->clipflags & CLIP_RIGHT)
                SWAP_ENDPOINTS();
            fraction = (a->z - a->x) / ((b->x - a->x) - (b->z - a->z));
            b->x = a->x + fraction * (b->x - a->x);
            b->y = (b->y - a->y) * fraction + a->y;
            b->z = b->x;
            weight_b *= fraction;
            if (b->y > b->z)
                b->clipflags = CLIP_TOP;
            else if (b->y < -b->z)
                b->clipflags = CLIP_BOTTOM;
            else {
                b->clipflags = 0;
                project_clipped_point(b);
            }
            flags = a->clipflags | b->clipflags;
        }
        if (flags & CLIP_TOP) {
            if (a->clipflags & CLIP_TOP)
                SWAP_ENDPOINTS();
            fraction = (a->z - a->y) / ((b->y - a->y) - (b->z - a->z));
            b->x = (b->x - a->x) * fraction + a->x;
            b->y = (b->y - a->y) * fraction + a->y;
            b->z = b->y;
            weight_b *= fraction;
            b->clipflags = 0;
            project_clipped_point(b);
            flags = a->clipflags;
        }
        if (flags & CLIP_BOTTOM) {
            if (a->clipflags & CLIP_BOTTOM)
                SWAP_ENDPOINTS();
            fraction = (-a->z - a->y) / ((b->y - a->y) + (b->z - a->z));
            b->x = (b->x - a->x) * fraction + a->x;
            b->y = (b->y - a->y) * fraction + a->y;
            b->z = -b->y;
            weight_b *= fraction;
            b->clipflags = 0;
            project_clipped_point(b);
            flags = a->clipflags;
        }
#undef SWAP_ENDPOINTS
    }

    if (!flags) {
        clipped_color_a = (int)((color_a - color_b) * weight_a + color_b);
        clipped_color_b = (int)((color_b - color_a) * weight_b + color_a);
        emit_effect_line(a, b, -clipped_color_a, -clipped_color_b);
    }
}
