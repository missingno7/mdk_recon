/* Inferred path share/drawobj.c from the PC function group. */
#include <stdio.h>
#include <stdlib.h>
#include "drawtri.h"
#include "state.h"
#include "materials.h"
#include "xform3d.h"

enum { MAX_VERTICES = 4096, VERTEX_STACK_DEPTH = 8, MAX_POLYGONS = 4096 };
enum { CLIP_NEAR = 0x10 };
/* The sort selector uses 0, 1, and 2 independently of the clip flags. */
enum { DEPTH_SUM = 0, DEPTH_MAX, DEPTH_MIN };

#include "bsp_object.h"
#pragma pack(1)

typedef union { float value; int key; } SortDepth;

typedef struct {
    SortDepth z;
    Triangle *triptr;
    union {
        Point3D2D *verts;
        BspObject *effect;
    } subject;
    matdef **matlkup;
} sorttri;
#pragma pack()

void draw_tri(Point3D2D *, Point3D2D *, Point3D2D *,
                         TexUV *, TexUV *, TexUV *, int);
void draw_effect(Point3D2D *, Point3D2D *, int, int);

Point3D2D *vstackbaseptr[VERTEX_STACK_DEPTH];
int vstacknverts[VERTEX_STACK_DEPTH];
Point3D2D tfverts[MAX_VERTICES];
int nsorts;

int ntfverts = 0;
int vstatestackindex = 0;
Point3D2D *tf_base = tfverts;
static unsigned sort_type = DEPTH_SUM;

#include "camera.h"

#define SORT_DEPTH_BIAS 8000.0f
#define LINE_RAMP_LAST 0x25
#define LINE_RAMP_FIRST 0x11

static sorttri sort_records[MAX_POLYGONS];
static sorttri *polysort_list[MAX_POLYGONS];

void DRAW_SetSortType(int type)
{
    sort_type = type;
}

void DRAW_PushVertexSpaceState(void)
{
    if (vstatestackindex == VERTEX_STACK_DEPTH) {
        debug_error("No more vertex stack space");
    } else {
        vstackbaseptr[vstatestackindex] = tf_base;
        vstacknverts[vstatestackindex++] = ntfverts;
    }
}

void DRAW_PopVertexSpaceState(void)
{
    if (vstatestackindex == 0) {
        debug_error("cannot pop from vertex stack");
    } else {
        --vstatestackindex;
        tf_base = vstackbaseptr[vstatestackindex];
        ntfverts = vstacknverts[vstatestackindex];
    }
}

Point3D2D *DRAW_GetVertexSpace(int count)
{
    Point3D2D *base;

    if (ntfverts + count > MAX_VERTICES) {
        char message[256];
        sprintf(message, "Too many vertices requested: %d req, %d in use", count, ntfverts);
        debug_error(message);
        if (!GAME_STATE.drawscreen)
            debug_error("Guess what?");
        base = NULL;
        GAME_STATE.quit_game = 1;
    } else {
        base = tf_base;
        tf_base += count;
        ntfverts += count;
    }
    return base;
}

void DRAW_ReleaseVertexSpace(Point3D2D *base, int count)
{
    int used = tf_base - base;
    if (used == count) {
        ntfverts -= count;
        tf_base = base;
    } else if (used > count) {
        debug_error("Vertices released in wrong order or not enough vertices released");
    } else {
        debug_error("Too many vertices released for this pointer");
    }
}

static int compare(const void *left, const void *right)
{
    /* Positive floating-point depths sort in the same order as their bit patterns. */
    return (*(sorttri * const *)right)->z.key -
           (*(sorttri * const *)left)->z.key;
}

#define FACE_TRIANGLE(result, a, b, c) \
    if (((a)->clipflags | (b)->clipflags | (c)->clipflags) & CLIP_NEAR) { \
        struct { Point3D u, v, normal; } face; \
        face.u.x = (b)->x - (a)->x; \
        face.u.y = (b)->y - (a)->y; \
        face.u.z = (b)->z - (a)->z; \
        face.v.x = (c)->x - (b)->x; \
        face.v.y = (c)->y - (b)->y; \
        face.v.z = (c)->z - (b)->z; \
        face.normal.x = face.u.y * face.v.z - face.v.y * face.u.z; \
        face.normal.y = face.v.x * face.u.z - face.u.x * face.v.z; \
        face.normal.z = face.u.x * face.v.y - face.v.x * face.u.y; \
        (result) = (b)->y * face.normal.y + (b)->x * face.normal.x + (b)->z * face.normal.z; \
    } else { \
        (result) = ((b)->sx - (a)->sx) * ((c)->sy - (a)->sy) - \
                   ((b)->sy - (a)->sy) * ((c)->sx - (a)->sx); \
    }

#define SET_TRIANGLE_DEPTH(depth, a, b, c) \
    switch (sort_type) { \
    case DEPTH_SUM: \
        (depth) = (a)->z; \
        (depth) += (b)->z; \
        (depth) += (c)->z; \
        break; \
    case DEPTH_MAX: \
        (depth) = (a)->z; \
        if ((b)->z > (depth)) (depth) = (b)->z; \
        if ((c)->z > (depth)) (depth) = (c)->z; \
        break; \
    case DEPTH_MIN: \
        (depth) = (a)->z; \
        if ((b)->z < (depth)) (depth) = (b)->z; \
        if ((c)->z < (depth)) (depth) = (c)->z; \
        break; \
    }
/* This entry starts at index zero in the shared sort buffers, replacing any open polygon list. */
void DRAW_objects(Object *objects, int count, float *matrix, unsigned long hide_mask)
{
    /* The same local is a triangle vertex during sorting and the vertex-array base during drawing. */
    Point3D2D *vertices;
    int part, i, queued = 0;
    int face;
    Point3D point;
    int index;
    Triangle *tri;
    sorttri **item;
    Point3D2D *c, *a;
    float depth;

    FIELD(tri_is_floor) = 0;
    DRAW_PushVertexSpaceState();
    for (part = 0; part < count; ++part, ++objects) {
        if (hide_mask & (1UL << part))
            continue;
        objects->tfvertbase = DRAW_GetVertexSpace(objects->nverts);
        if (!objects->tfvertbase)
            continue;
        for (i = 0; i < objects->nverts; ++i) {
            point = objects->verts[i];
            project_point(matrix, &point, (Point3D2D *)objects->tfvertbase + i);
        }
        tri = objects->tris;
        for (face = 0; face < objects->ntris; ++face, ++tri) {
            a = (Point3D2D *)objects->tfvertbase + tri->t1;
            vertices = (Point3D2D *)objects->tfvertbase + tri->t2;
            c = (Point3D2D *)objects->tfvertbase + tri->t3;
            FACE_TRIANGLE(depth, a, vertices, c)
            if (0.0f <= depth) {
                SET_TRIANGLE_DEPTH(depth, a, vertices, c)
                depth += SORT_DEPTH_BIAS;
                if (queued >= MAX_POLYGONS) {
                    debug_error("Too many polygons for current sort list");
                    break;
                }
                polysort_list[queued] = &sort_records[queued];
                sort_records[queued].z.value = depth;
                sort_records[queued].subject.verts = objects->tfvertbase;
                sort_records[queued].triptr = tri;
                ++queued;
            }
        }
    }

    qsort(polysort_list, queued, sizeof *polysort_list, compare);
    item = polysort_list;
    for (index = 0; index < queued; ++index, ++item) {
        vertices = (*item)->subject.verts;
        tri = (*item)->triptr;
        draw_tri(vertices + tri->t1, vertices + tri->t2, vertices + tri->t3,
                 &tri->tx1, &tri->tx2, &tri->tx3, tri->matindx);
    }
    DRAW_PopVertexSpaceState();
}

/* Address the game-state member directly. The native short-name macro is restored below. */

void DRAW_objects_nosort(Object *objects, int count, float *matrix, unsigned long hide_mask)
{
    Triangle *tri;
    int part, i;
    Point3D point;
    float facing;
    Point3D2D *vertices;

    GAME_STATE.tri_is_floor = 0;
    for (part = 0; part < count; ++part, ++objects) {
        if (hide_mask & (1UL << part))
            continue;
        objects->tfvertbase = DRAW_GetVertexSpace(objects->nverts);
        if (!objects->tfvertbase)
            continue;
        for (i = 0; i < objects->nverts; ++i) {
            point = objects->verts[i];
            project_point(matrix, &point, (Point3D2D *)objects->tfvertbase + i);
        }
        tri = objects->tris;
        for (i = 0; i < objects->ntris; ++tri, ++i) {
            Point3D2D *c, *a;
            a = (Point3D2D *)objects->tfvertbase + tri->t1;
            vertices = (Point3D2D *)objects->tfvertbase + tri->t2;
            c = (Point3D2D *)objects->tfvertbase + tri->t3;
            FACE_TRIANGLE(facing, a, vertices, c)
            if (0.0f <= facing) {
                draw_tri(a, vertices, c, &tri->tx1, &tri->tx2, &tri->tx3, tri->matindx);
            }
        }

        DRAW_ReleaseVertexSpace(objects->tfvertbase, objects->nverts);
    }
}



void DRAW_CreateDummyPolyInList(BspObject *effect)
{
    SortDepth depth;

    if (nsorts >= MAX_POLYGONS) {
        debug_error("Too many polygons for current sort list");
        return;
    }
    polysort_list[nsorts] = &sort_records[nsorts];
    switch (sort_type) {
    case DEPTH_SUM:
        depth.value = effect->avgz * 3.0f + SORT_DEPTH_BIAS;
        sort_records[nsorts].z.key = depth.key;
        break;
    case DEPTH_MAX:
    case DEPTH_MIN:
        depth.value = effect->avgz + SORT_DEPTH_BIAS;
        sort_records[nsorts].z.key = depth.key;
        break;
    }
    sort_records[nsorts].subject.effect = effect;
    sort_records[nsorts++].triptr = NULL;
}

void DRAW_CreatePolyList(Object *objects, int count, float *matrix, matdef **textures,
                       unsigned long hide_mask)
{
    int part, i;
    Point3D2D *c, *a, *b;
    Point3D point;
    float depth;

    for (part = 0; part < count; ++part, ++objects) {
        Triangle *tri;
        if (hide_mask & (1UL << part))
            continue;
        objects->tfvertbase = DRAW_GetVertexSpace(objects->nverts);
        if (!objects->tfvertbase)
            continue;
        for (i = 0; i < objects->nverts; ++i) {
            point = objects->verts[i];
            project_point(matrix, &point, (Point3D2D *)objects->tfvertbase + i);
        }
        tri = objects->tris;
        for (i = 0; i < objects->ntris; ++i, ++tri) {
            a = (Point3D2D *)objects->tfvertbase + tri->t1;
            b = (Point3D2D *)objects->tfvertbase + tri->t2;
            c = (Point3D2D *)objects->tfvertbase + tri->t3;
            FACE_TRIANGLE(depth, a, b, c)
            if (0.0f <= depth) {
                SET_TRIANGLE_DEPTH(depth, a, b, c)
                depth += SORT_DEPTH_BIAS;
                if (nsorts >= MAX_POLYGONS) {
                    debug_error("Too many polygons for current sort list");
                    return;
                }
                polysort_list[nsorts] = &sort_records[nsorts];
                sort_records[nsorts].matlkup = textures;
                sort_records[nsorts].z.value = depth;
                sort_records[nsorts].subject.verts = objects->tfvertbase;
                sort_records[nsorts++].triptr = tri;
            }
        }
    }
}

void DRAW_ClearPolyList(void)
{
    nsorts = 0;
}

void DRAW_SortAndDrawPolyList(void)
{
    matdef **previous_textures, **textures;
    int i;
    sorttri **item, *record;
    Triangle *tri;
    Point3D2D *vertices;
    BspObject *effect;

    FIELD(tri_is_floor) = 0;
    qsort(polysort_list, nsorts, sizeof *polysort_list, compare);
    textures = materials.matdefindx;
    previous_textures = textures;
    item = polysort_list;
    for (i = 0; i < nsorts; ++i, ++item) {
        record = *item;
        tri = record->triptr;
        if (tri) {
            vertices = record->subject.verts;
            textures = record->matlkup;
            materials.matdefindx = textures;
            draw_tri(vertices + tri->t1, vertices + tri->t2, vertices + tri->t3,
                                &tri->tx1, &tri->tx2, &tri->tx3, tri->matindx);
            materials.matdefindx = previous_textures;
        } else {
            effect = record->subject.effect;
            effect->func(effect);
        }
    }
    materials.matdefindx = previous_textures;
}

/* The original renderer uses a fixed line ramp and ignores the stored line colour. Preserve the two
 * indices. */
void DRAW_bsp_line(BspObject *effect)
{
    Point3D2D from, to;
    Point3D endpoint;

    project_point(VIEW.orth_mat[0], &effect->bbox.min, &from);
    endpoint = effect->bbox.max;
    endpoint.z = effect->avgz;
    project_point(VIEW.orth_mat[0], &endpoint, &to);
    draw_effect(&from, &to, LINE_RAMP_FIRST, LINE_RAMP_LAST);
}
