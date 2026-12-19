/* Inferred path main/draw_effect.c from the PC function group. */
#include "xform3d.h"

enum {
    CLIP_Y_MAX = 1, CLIP_Y_MIN = 2, CLIP_RIGHT = 4,
    CLIP_LEFT = 8, CLIP_NEAR = 16
};

void xform_pt3D2D(Point3D2D *);
void d3d_submit_line(Point3D2D *, Point3D2D *, int, int);

/* Clips a coloured line at the near plane and the four screen edges and draws it. */
void draw_effect(Point3D2D *a, Point3D2D *b, int color_a, int color_b)
{
    float fraction;
    struct { /* Keep the two clipped points in this order to preserve the original stack layout. */
        Point3D2D second, first;
    } clipped;
    Point3D2D *saved;
    int clip, saved_color;
    float weight_a, weight_b;
    int result_b;

    if (a->clipflags & b->clipflags)
        return;

    clip = a->clipflags | b->clipflags;
    weight_a = weight_b = 1.0f;

    if (clip) {
        float saved_weight;

        if (a->clipflags) {
            clipped.first = *a;
            a = &clipped.first;
        }
        if (b->clipflags) {
            clipped.second = *b;
            b = &clipped.second;
        }

#define SWAP_ENDPOINTS() do {               \
            saved = a; a = b; b = saved;    \
            saved_color = color_a;          \
            color_a = color_b;              \
            color_b = saved_color;          \
            saved_weight = weight_a;        \
            weight_a = weight_b;            \
            weight_b = saved_weight;        \
        } while (0)

        if (clip & CLIP_NEAR) {
            if (a->clipflags & CLIP_NEAR) {
                SWAP_ENDPOINTS();
            }
            fraction = (0.05 - a->z) / (b->z - a->z);
            b->x = a->x + (b->x - a->x) * fraction;
            b->y = a->y + (b->y - a->y) * fraction;
            b->z = 0.05;
            weight_b *= fraction;
            if (b->x < -b->z)
                b->clipflags = CLIP_LEFT;
            else if (b->x > b->z)
                b->clipflags = CLIP_RIGHT;
            else if (b->y > b->z)
                b->clipflags = CLIP_Y_MAX;
            else if (b->y < -b->z)
                b->clipflags = CLIP_Y_MIN;
            else {
                b->clipflags = 0;
                xform_pt3D2D(b);
            }
            clip = a->clipflags | b->clipflags;
        }

        if (clip & CLIP_LEFT) {
            if (a->clipflags & CLIP_LEFT) {
                SWAP_ENDPOINTS();
            }
            fraction = (-a->z - a->x) / ((b->z - a->z) + (b->x - a->x));
            b->x = a->x + fraction * (b->x - a->x);
            b->y = a->y + (b->y - a->y) * fraction;
            b->z = -b->x;
            weight_b *= fraction;
            if (b->y > b->z)
                b->clipflags = CLIP_Y_MAX;
            else if (b->y < -b->z)
                b->clipflags = CLIP_Y_MIN;
            else {
                b->clipflags = 0;
                xform_pt3D2D(b);
            }
            clip = a->clipflags | b->clipflags;
        }

        if (clip & CLIP_RIGHT) {
            if (a->clipflags & CLIP_RIGHT) {
                SWAP_ENDPOINTS();
            }
            fraction = (a->z - a->x) / ((b->x - a->x) - (b->z - a->z));
            b->x = a->x + fraction * (b->x - a->x);
            b->y = a->y + (b->y - a->y) * fraction;
            b->z = b->x;
            weight_b *= fraction;
            if (b->y > b->z)
                b->clipflags = CLIP_Y_MAX;
            else if (b->y < -b->z)
                b->clipflags = CLIP_Y_MIN;
            else {
                b->clipflags = 0;
                xform_pt3D2D(b);
            }
            clip = a->clipflags | b->clipflags;
        }

        if (clip & CLIP_Y_MAX) {
            if (a->clipflags & CLIP_Y_MAX) {
                SWAP_ENDPOINTS();
            }
            fraction = (a->z - a->y) / ((b->y - a->y) - (b->z - a->z));
            b->x = a->x + (b->x - a->x) * fraction;
            b->y = a->y + (b->y - a->y) * fraction;
            b->z = b->y;
            weight_b *= fraction;
            b->clipflags = 0;
            xform_pt3D2D(b);
            clip = a->clipflags;
        }

        if (clip & CLIP_Y_MIN) {
            if (a->clipflags & CLIP_Y_MIN) {
                SWAP_ENDPOINTS();
            }
            fraction = (-a->z - a->y) / ((b->y - a->y) + (b->z - a->z));
            b->x = a->x + (b->x - a->x) * fraction;
            b->y = a->y + (b->y - a->y) * fraction;
            b->z = -b->y;
            weight_b *= fraction;
            b->clipflags = 0;
            xform_pt3D2D(b);
            clip = a->clipflags;
        }
#undef SWAP_ENDPOINTS
    }

    if (!clip) {
        int result_a = (int)((color_a - color_b) * weight_a + color_b);
        result_b = (int)((color_b - color_a) * weight_b + color_a);
        d3d_submit_line(a, b, -result_a, -result_b);
    }
}
