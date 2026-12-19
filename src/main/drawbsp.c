/* BSP visibility, object placement and triangle shattering. */
/* DRAWBSP.CPP is the corresponding PS1 unit. The retail PC path is inferred. */
#include "state.h"
#include <math.h>
#include "drawbsp.h"
#include "inasm.h"

#include "fields.h"

/* Triangle visibility and outline flags. */
#define TRI_HIDDEN 0x10
#define TRI_OUTLINE 0x800000
#define TRI_EDGE_12 0x100000
#define TRI_EDGE_23 0x200000
#define TRI_EDGE_13 0x400000

/* BSP object sort flags and capacity. */
#define BSPOBJ_SORT_AS_ONE 1
#define BSPOBJ_LINE_FLAGS 6
#define BSPOBJ_SPLIT_LINE 4
#define BSPOBJ_WITH_PLAYER 8
#define DRAW_OBJECT_LAST_SLOT 191

/* Script operations for triangle groups. */
#define BSP_GROUP_HIDE_BOTH 0
#define BSP_GROUP_SHOW_BOTH 1
#define BSP_GROUP_HIDE_DRAW 2
#define BSP_GROUP_SHOW_DRAW 3
#define BSP_GROUP_DISABLE_COLLISION 4
#define BSP_GROUP_ENABLE_COLLISION 5

/* Group hit flags and lifetime units. */
#define BSP_HIT_GROUPS 16
#define BSP_HIT_REVEAL 0x80
#define BSP_HIT_COUNT 0x40
#define BSP_HIT_REPORT 0x20
#define TICKS_PER_SECOND 30.0f

int force_edge_color = 0;
static BspObject **dampobjlist = 0;
static Point3D2D *vertlist;
static int nobjs;
static BspNode *nodelist;
static Triangle *trilist;
static Point3D *vrp;

static BspObject *objlist;
/* front and node are unused by draw_trilist. The traversal supplies them as part of the original
 * signature. */
void draw_trilist(int front, int count, int start, BspNode *node)
{
    int tn;
    Triangle *tri = trilist + start;

    count += start;
    for (tn = start; tn < count; tn++, tri++) {
        Point3D2D *p[3];
        int colour, edge;

        if (tri->extra.flags & TRI_HIDDEN)
            continue;
        colour = tri->matindx;
        /* The original records the per-triangle floor state even though this build has no rendering
         * consumer for it. */
        FIELD(tri_is_floor) = (tri->extra.flags & 1) ? FIELD(camera_noroll) != 0 : 0;
        p[0] = vertlist + tri->t1;
        p[1] = vertlist + tri->t2;
        p[2] = vertlist + tri->t3;
        draw_tri(p[0], p[1], p[2], &tri->tx1, &tri->tx2, &tri->tx3, colour);
        if (force_edge_color) {
            draw_line_3d(p[0], p[1], force_edge_color);
            draw_line_3d(p[1], p[2], force_edge_color);
            draw_line_3d(p[2], p[0], force_edge_color);
        }
        if ((tri->extra.flags & TRI_OUTLINE) && FIELD(drawscreen)) {
            edge = 1;
            if (colour < 0) {
                if (colour > -256)
                    edge = -colour;
                else
                    edge = colour;
            }
            if (tri->extra.flags & TRI_EDGE_12)
                draw_line_3d(p[0], p[1], edge);
            if (tri->extra.flags & TRI_EDGE_23)
                draw_line_3d(p[1], p[2], edge);
            if (tri->extra.flags & TRI_EDGE_13)
                draw_line_3d(p[0], p[2], edge);
        }
    }
}

void DrawObjects(BspObject *first, int sorttype)
{
    if (GAME_STATE.interobject_polysort) {
        DRAW_SetSortType(sorttype);
        DRAW_ClearPolyList();
        DRAW_PushVertexSpaceState();
        for (; first; first = first->next) {
            if (first->flags & BSPOBJ_SORT_AS_ONE)
                DRAW_CreateDummyPolyInList(first);
            else
                first->func(first);
        }
        DRAW_SortAndDrawPolyList();
        DRAW_PopVertexSpaceState();
        DRAW_ClearPolyList();
    } else {
        for (; first; first = first->next)
            first->func(first);
    }
}

#define NODE_DIST(node, p) ((node)->pln.A * (p)->x + (node)->pln.B * (p)->y + \
                            (node)->pln.C * (p)->z + (node)->pln.D)
#define DRAW_LIST(list) \
    if (node->list) { \
        if (&node->list == (void **)dampobjlist) \
            DrawObjects(node->list, 1); \
        else \
            DrawObjects(node->list, 0); \
        node->list = 0; \
    }
#define DRAW_CHILD(child) \
    if (node->child >= 0) \
        draw_bsp_node(nodelist + node->child, node->child)
void draw_bsp_node(BspNode *node, int nodeid)
{
    float dis;

    if (node) {
        dis = NODE_DIST(node, vrp);
        if (reverse_bsp_order) {
            if (dis > 0) {
                DRAW_CHILD(negidx);
                DRAW_LIST(rear);
                draw_trilist(1, node->samecnt, node->sameidx, node);
                DRAW_LIST(front);
                DRAW_CHILD(posidx);
            } else {
                DRAW_CHILD(posidx);
                DRAW_LIST(front);
                draw_trilist(1, node->oppcnt, node->oppidx, node);
                DRAW_LIST(rear);
                DRAW_CHILD(negidx);
            }
        } else {
            if (dis <= 0) {
                DRAW_CHILD(negidx);
                DRAW_LIST(rear);
                draw_trilist(1, node->oppcnt, node->oppidx, node);
                DRAW_LIST(front);
                DRAW_CHILD(posidx);
            } else {
                DRAW_CHILD(posidx);
                DRAW_LIST(front);
                draw_trilist(1, node->samecnt, node->sameidx, node);
                DRAW_LIST(rear);
                DRAW_CHILD(negidx);
            }
        }
    }
}

void xget_inter(float v1, Point3D *p1, Point3D *p2, Plane3D *pln, Point3D *ipt)
{
    float v2, d;

    v2 = (p2->x - p1->x) * pln->A + (p2->y - p1->y) * pln->B
       + (p2->z - p1->z) * pln->C;
    if (v2 == 0)
        d = 1;
    else
        d = -(v1 / v2);
    ipt->x = p1->x + (p2->x - p1->x) * d;
    ipt->y = p1->y + (p2->y - p1->y) * d;
    ipt->z = p1->z + (p2->z - p1->z) * d;
}

#define MIDPOINT(dst, a, b) \
    (dst).x = ((a).x + (b).x) * 0.5; \
    (dst).y = ((a).y + (b).y) * 0.5; \
    (dst).z = ((a).z + (b).z) * 0.5
#define HALF_EXTENT(dst, bounds) \
    (dst).x = ((bounds).max.x - (bounds).min.x) * 0.5; \
    (dst).y = ((bounds).max.y - (bounds).min.y) * 0.5; \
    (dst).z = ((bounds).max.z - (bounds).min.z) * 0.5
#define SQUARE(x) ((x) * (x))
#define LENGTH_SQUARED(p) (SQUARE((p).x) + SQUARE((p).y) + SQUARE((p).z))
#define EXTEND_BOUNDS(dst, src) \
    if ((dst).min.x > (src).min.x) (dst).min.x = (src).min.x; \
    if ((dst).max.x < (src).max.x) (dst).max.x = (src).max.x; \
    if ((dst).min.y > (src).min.y) (dst).min.y = (src).min.y; \
    if ((dst).max.y < (src).max.y) (dst).max.y = (src).max.y; \
    if ((dst).min.z > (src).min.z) (dst).min.z = (src).min.z; \
    if ((dst).max.z < (src).max.z) (dst).max.z = (src).max.z

void BSP_PlaceObjects(BspNode *in_dnodelist, int in_nobjs, BspObject *in_objlist)
{
    BspObject *obj, *split;
    float first, radius;
    unsigned bit, splitparts;
    int n, nodeid, dampnode;
    BspNode *node;
    float second;

    dampobjlist = 0;
    for (n = 0; n < in_nobjs; n++) {
        obj = &in_objlist[n];
        node = in_dnodelist;
        nodeid = 0;
        if ((obj->flags & BSPOBJ_WITH_PLAYER) && dampobjlist) {
            BSP_PutObjectAtNode(obj, (void **)dampobjlist, dampnode);
            continue;
        }
        /* Line objects can straddle the plane. Keep the piece at the first endpoint. */
        if (obj->flags & BSPOBJ_LINE_FLAGS) {
            while (node) {
                inasm_MAT_planedist(&obj->bbox.min, &node->pln, &first);
                inasm_MAT_planedist(&obj->bbox.max, &node->pln, &second);
                if (first * second < 0.0) {
                    if ((obj->flags & BSPOBJ_SPLIT_LINE) && in_nobjs < DRAW_OBJECT_LAST_SLOT) {
                        split = in_objlist + in_nobjs;
                        *split = *obj;
                        xget_inter(first, &obj->bbox.min, &obj->bbox.max,
                                   &node->pln, &in_objlist[in_nobjs].bbox.min);
                        in_nobjs++;
                        obj->bbox.max = split->bbox.min;
                        obj->avgz = (obj->bbox.min.z + obj->bbox.max.z) * 0.5;
                        split->avgz = (split->bbox.min.z + split->bbox.max.z) * 0.5;
                    } else {
                        if (fabs(first) > fabs(second)) {
                            if (first >= 0.0) goto line_front;
                            goto line_rear;
                        }
                        goto longer_second;
                    }
                } else goto same_side;
                if (first >= 0.0) goto line_front;
                goto line_rear;
line_front:
                if (node->posidx < 0) goto line_front_leaf;
                nodeid = node->posidx;
                node = in_dnodelist + nodeid;
                continue;
line_rear:
                if (node->negidx < 0) goto line_rear_leaf;
                nodeid = node->negidx;
                node = in_dnodelist + nodeid;
                continue;
line_front_leaf:
                BSP_PutObjectAtNode(obj, &node->front, nodeid);
                goto next_obj;
line_rear_leaf:
                BSP_PutObjectAtNode(obj, &node->rear, nodeid);
                goto next_obj;
longer_second:
                if (second >= 0.0) goto line_front;
                goto line_rear;
same_side:
                if (first > 0.0) goto line_front;
                if (first < 0.0) goto line_rear;
                if (second >= 0.0) goto line_front;
                goto line_rear;
            }
        } else {
            Point3D centre, half_extent;
            float mid;
            double half;

            centre.x = (obj->bbox.min.x + obj->bbox.max.x) * 0.5;
            centre.y = mid = (obj->bbox.min.y + obj->bbox.max.y) * 0.5;
            centre.z = (obj->bbox.min.z + obj->bbox.max.z) * 0.5;
            half_extent.x = (obj->bbox.max.x - obj->bbox.min.x) * 0.5;
            half_extent.y = (obj->bbox.max.y - obj->bbox.min.y) * 0.5;
            half = (obj->bbox.max.z - obj->bbox.min.z) * 0.5;
            half_extent.z = half;
            radius = sqrt(half_extent.y * half_extent.y + half_extent.x * half_extent.x + half_extent.z * half_extent.z);
            while (node) {
                inasm_MAT_planedist(&centre, &node->pln, &first);
                if (first >= radius) {
positive:
                    if (node->posidx < 0) {
                        if (obj->func == draw_damp) {
                            dampobjlist = (BspObject **)&node->front;
                            dampnode = nodeid;
                        }
                        BSP_PutObjectAtNode(obj, &node->front, nodeid);
                        break;
                    }
                    nodeid = node->posidx;
                    node = in_dnodelist + nodeid;
                } else if (first <= -radius) {
negative:
                    if (node->negidx < 0) {
                        if (obj->func == draw_damp) {
                            dampobjlist = (BspObject **)&node->rear;
                            dampnode = nodeid;
                        }
                        BSP_PutObjectAtNode(obj, &node->rear, nodeid);
                        break;
                    }
                    nodeid = node->negidx;
                    node = in_dnodelist + nodeid;
                } else {
                    /* Test the box corner furthest across the plane from its centre. */
                    second = node->pln.D;
                    /* The bound tests use the original mix of float and double comparisons. */
                    if (node->pln.A * (double)first < 0.0)
                        second += obj->bbox.max.x * node->pln.A;
                    else
                        second += obj->bbox.min.x * node->pln.A;
                    if (node->pln.B * (double)first < 0.0)
                        second += obj->bbox.max.y * node->pln.B;
                    else
                        second += obj->bbox.min.y * node->pln.B;
                    if (node->pln.C * first < 0.0)
                        second += obj->bbox.max.z * node->pln.C;
                    else
                        second += obj->bbox.min.z * node->pln.C;
                    if (second * first >= 0.0) {
                        if (first >= 0.0) goto positive;
                        goto negative;
                    } else {
                        if (GAME_STATE.bsp_split_aliens && obj->func == draw_alien &&
                            obj->partflags && in_nobjs < DRAW_OBJECT_LAST_SLOT) {
                            badguy *model;
                            Point3D part_centre;
                            int i;

                            split = &in_objlist[in_nobjs];
                            model = obj->owner.alien->model;
                            splitparts = 0;
                            for (i = 0; i < model->numobjs; i++) {
                                Object *part;

                                bit = 1U << i;
                                if (!(obj->partflags & bit))
                                    continue;
                                part = &model->objlist[i];

                                part_centre.x = (part->tf_bbox.min.x + part->tf_bbox.max.x) * 0.5;
                                part_centre.y = (part->tf_bbox.min.y + part->tf_bbox.max.y) * 0.5;
                                part_centre.z = (part->tf_bbox.min.z + part->tf_bbox.max.z) * 0.5;
                                second = part_centre.x * node->pln.A + part_centre.y * node->pln.B +
                                         part_centre.z * node->pln.C + node->pln.D;
                                if (second * first < 0.0) {
                                    splitparts |= bit;
                                    obj->partflags ^= bit;
                                }
                            }
                            /* Keep attached parts on the same side as the holding part. */
                            if (model->HoldPart < 32) {
                                bit = 1U << model->HoldPart;
                                if (obj->partflags & bit) {
                                    obj->partflags |= (unsigned)model->AttachParts & splitparts;
                                    splitparts &= ~(unsigned)model->AttachParts;
                                } else if (splitparts & bit) {
                                    splitparts |= (unsigned)model->AttachParts & obj->partflags;
                                    obj->partflags &= ~(unsigned)model->AttachParts;
                                }
                            }
                            if (obj->partflags) {
                                if (splitparts) {
                                    /* The empty box starts with opposite extreme bounds so each axis can
                                     * grow to fit the first point. */
                                    obj->bbox.min.z = 90000000.0f;
                                    obj->bbox.max.z = -90000000.0f;
                                    obj->bbox.min.x = obj->bbox.min.y = obj->bbox.min.z;
                                    obj->bbox.max.x = obj->bbox.max.y = obj->bbox.max.z;
                                    *split = *obj;
                                    split->partflags = splitparts;
                                    in_nobjs++;
                                    for (i = 0; i < model->numobjs; i++) {
                                        Object *part;
                                        BoundBox *bounds;

                                        bit = 1U << i;
                                        if (obj->partflags & bit)
                                            bounds = &obj->bbox;
                                        else if (split->partflags & bit)
                                            bounds = &split->bbox;
                                        else
                                            continue;
                                        part = &model->objlist[i];
                                        if (bounds->min.x > part->tf_bbox.min.x) bounds->min.x = (double)part->tf_bbox.min.x;
                                        if (bounds->max.x < part->tf_bbox.max.x) bounds->max.x = part->tf_bbox.max.x;
                                        if (bounds->min.y > part->tf_bbox.min.y) bounds->min.y = part->tf_bbox.min.y;
                                        if (bounds->max.y < part->tf_bbox.max.y) bounds->max.y = part->tf_bbox.max.y;
                                        if (bounds->min.z > part->tf_bbox.min.z) bounds->min.z = part->tf_bbox.min.z;
                                        if (bounds->max.z < part->tf_bbox.max.z) bounds->max.z = part->tf_bbox.max.z;
                                    }
                                    centre.x = (obj->bbox.min.x + obj->bbox.max.x) * 0.5;
                                    centre.y = (obj->bbox.min.y + obj->bbox.max.y) * 0.5;
                                    centre.z = (obj->bbox.min.z + obj->bbox.max.z) * 0.5;
                                    half_extent.x = (obj->bbox.max.x - obj->bbox.min.x) * 0.5;
                                    half_extent.y = (obj->bbox.max.y - obj->bbox.min.y) * 0.5;
                                    half_extent.z = (obj->bbox.max.z - obj->bbox.min.z) * 0.5;
                                    radius = sqrt(half_extent.y * half_extent.y + half_extent.x * half_extent.x + half_extent.z * half_extent.z);
                                }
                            } else {
                                obj->partflags = splitparts;
                                first = -first;
                            }
                            if (first >= 0.0) goto positive;
                            goto negative;
                        } else if (first / second > -1.0) {
                            first = node->pln.A * vrp->x + node->pln.B * vrp->y + node->pln.C * vrp->z + node->pln.D;
                        }
                    }
                    if (first >= 0.0) goto positive;
                    goto negative;
                }
            }
        }
next_obj: ;
    }
}

/* The PC caller passes a node index. This insertion path only uses the list. */
void BSP_PutObjectAtNode(BspObject *obj, void **puthere, int nodeid)
{
    BspObject *current;

    if (GAME_STATE.interobject_polysort) {
        obj->next = *puthere;
        *puthere = obj;
    } else {
        current = *puthere;
        if (current && current->avgz > obj->avgz) {
            while (current->next && current->next->avgz > obj->avgz)
                current = current->next;
            if (current->next) {
                obj->next = current->next;
                current->next = obj;
            } else {
                current->next = obj;
                obj->next = 0;
            }
        } else {
            obj->next = current;
            *puthere = obj;
        }
    }
}

void draw_bsp(Point3D *in_vrp, BspNode *in_dnodelist, Triangle *in_trilist,
              Point3D2D *in_vertlist, int in_nobjs, BspObject *in_objlist)
{
    if (!in_vertlist)
        return;
    nodelist = in_dnodelist;
    trilist = in_trilist;
    vertlist = in_vertlist;
    vrp = in_vrp;
    ENDLEV_PlacePolys(in_dnodelist);
    BSP_PlaceObjects(in_dnodelist, in_nobjs, in_objlist);
    objlist = in_objlist;
    nobjs = in_nobjs;
    draw_bsp_node(nodelist, 0);
}

#define GROUP_MASK 0xff000000UL
#define SET_GROUP_FLAGS(operation) \
    for (tn = 0; tn < ntris; tn++, tri++) \
        if ((tri->extra.flags & GROUP_MASK) == no) \
            tri->extra.flags operation

void bsp_set_vis(int no, int onoff, int ntris, Triangle *tris)
{
    Triangle *tri;
    int tn;

    if (no <= 0 || no > 255)
        return;
    no <<= 24;
    switch (onoff) {
    case BSP_GROUP_HIDE_DRAW:
        tri = tris;
        SET_GROUP_FLAGS(|= TRI_HIDDEN);
        return;
    case BSP_GROUP_SHOW_DRAW:
        tri = tris;
        SET_GROUP_FLAGS(&= ~TRI_HIDDEN);
        return;
    case BSP_GROUP_DISABLE_COLLISION:
        tri = tris;
        SET_GROUP_FLAGS(|= TRI_NO_COLLISION);
        return;
    case BSP_GROUP_ENABLE_COLLISION:
        tri = tris;
        SET_GROUP_FLAGS(&= ~TRI_NO_COLLISION);
        return;
    case BSP_GROUP_HIDE_BOTH:
        tri = tris;
        SET_GROUP_FLAGS(|= 0x30);
        return;
    case BSP_GROUP_SHOW_BOTH:
    default:
        tri = tris;
        SET_GROUP_FLAGS(&= ~0x30);
        return;
    }
}

void bsp_setcolour(int no, short newcolour, arena_struct *arena)
{
    Triangle *tri;
    int tn;

    /* The original shifts the supplied group byte without the range check used by the other group
     * routines. */
    no <<= 24;
    tri = arena->tris;
    for (tn = 0; tn < arena->ntris; tn++, tri++)
        if ((tri->extra.flags & GROUP_MASK) == no)
            tri->matindx = newcolour;
}

static arena_struct *bsphitarena;
Point3D bsphitdir;
static float bsphitmovespeed;
static float bsphitlife;
static float bspmaxdist2hit2;
static float bspqmaxareasqd;
static int bspexplode;
Point3D bsphitpos;
static int quitshatter;

#define DIFFERENCE(dst, a, b) \
    (dst).x = (a)->x - (b)->x; \
    (dst).y = (a)->y - (b)->y; \
    (dst).z = (a)->z - (b)->z
#define CROSS_PRODUCT(dst, a, b) \
    (dst).x = (a).y * (b).z - (a).z * (b).y; \
    (dst).y = (a).z * (b).x - (a).x * (b).z; \
    (dst).z = (a).x * (b).y - (a).y * (b).x
#define CENTROID_DELTA(dst, a, b, c) \
    (dst).x = ((a)->x + (b)->x + (c)->x) * 0.3333333 - bsphitpos.x; \
    (dst).y = ((a)->y + (b)->y + (c)->y) * 0.3333333 - bsphitpos.y; \
    (dst).z = ((a)->z + (b)->z + (c)->z) * 0.3333333 - bsphitpos.z
#define SCALE_VECTOR(dst, src, scale) \
    (dst).x = (src).x * (scale); \
    (dst).y = (src).y * (scale); \
    (dst).z = (src).z * (scale)
#define SHATTER_SPEED(dir, delta, strength, normalization) \
    if (!bspexplode) { \
        (dir).x = bsphitdir.x * bsphitmovespeed * (strength); \
        (dir).y = bsphitdir.y * bsphitmovespeed * (strength); \
        (dir).z = bsphitdir.z * bsphitmovespeed * (strength); \
    } else { \
        normalization = LENGTH_SQUARED(delta); \
        if (normalization != 0.0) { \
            normalization = bsphitmovespeed * (strength) / sqrt(normalization); \
            SCALE_VECTOR(dir, delta, normalization); \
        } else { \
            (dir).x = (dir).y = 0; \
            (dir).z = bsphitmovespeed * (strength); \
        } \
    }

void bsp_shattertriangle(Point3D *p1, Point3D *p2, Point3D *p3, Triangle *me);
void bsp_shattertriangle_UV(Point3D *, Point3D *, Point3D *, Triangle *,
                           TexUV *, TexUV *, TexUV *, matdef **);

void bsp_shatter(int no, float secs, float area, arena_struct *arena, float speed)
{
    Triangle *tri;
    BoundBox bbox;
    int tn, i;

    quitshatter = 0;
    if (no <= 0 || no > 255)
        return;

    bspqmaxareasqd = area * area * 0.25;
    {
        float dsq = LENGTH_SQUARED(bsphitdir);

        bsphitarena = arena;
        no <<= 24;
        bsphitlife = secs;
        bsphitmovespeed = speed;
        if (dsq == 0.0) {
            bspexplode = 1;
            bsphitdir.x = bsphitdir.y = 0;
            bsphitdir.z = 1;
        } else {
            dsq = 1.0 / sqrt(dsq);
            SCALE_VECTOR(bsphitdir, bsphitdir, dsq);
            bspexplode = 0;
        }
    }
    bbox.min.x = bbox.min.y = bbox.min.z = 1e10f;
    bbox.max.x = bbox.max.y = bbox.max.z = -1e10f;

    tri = arena->tris;
    for (tn = 0; tn < arena->ntris; tn++, tri++) {
        if ((tri->extra.flags & GROUP_MASK) != no)
            continue;
        {
            Point3D *p[3];

            p[0] = arena->verts + tri->t1;
            p[1] = arena->verts + tri->t2;
            p[2] = arena->verts + tri->t3;
            for (i = 0; i < 3; i++) {
                /* The original checks a maximum only when the same value does not lower the minimum. */
                if (p[i]->x < bbox.min.x)
                    bbox.min.x = p[i]->x;
                else if (p[i]->x > bbox.max.x)
                    bbox.max.x = p[i]->x;
                if (p[i]->y < bbox.min.y)
                    bbox.min.y = p[i]->y;
                else if (p[i]->y > bbox.max.y)
                    bbox.max.y = p[i]->y;
                if (p[i]->z < bbox.min.z)
                    bbox.min.z = p[i]->z;
                else if (p[i]->z > bbox.max.z)
                    bbox.max.z = p[i]->z;
            }
        }
    }

    if (fabs(bsphitpos.x - bbox.min.x) > fabs(bsphitpos.x - bbox.max.x))
        bspmaxdist2hit2 = SQUARE(bsphitpos.x - bbox.min.x);
    else
        bspmaxdist2hit2 = SQUARE(bsphitpos.x - bbox.max.x);
    if (fabs(bsphitpos.y - bbox.min.y) > fabs(bsphitpos.y - bbox.max.y))
        bspmaxdist2hit2 += SQUARE(bsphitpos.y - bbox.min.y);
    else
        bspmaxdist2hit2 += SQUARE(bsphitpos.y - bbox.max.y);
    if (fabs(bsphitpos.z - bbox.min.z) > fabs(bsphitpos.z - bbox.max.z))
        bspmaxdist2hit2 += SQUARE(bsphitpos.z - bbox.min.z);
    else
        bspmaxdist2hit2 += SQUARE(bsphitpos.z - bbox.max.z);

    tri = arena->tris;
    for (tn = 0; tn < arena->ntris; tn++, tri++) {
        if ((tri->extra.flags & GROUP_MASK) == no) {
            if (tri->matindx >= 0)
                bsp_shattertriangle_UV(arena->verts + tri->t1, arena->verts + tri->t2,
                    arena->verts + tri->t3, tri, &tri->tx1, &tri->tx2, &tri->tx3, arena->matlkup);
            else
                bsp_shattertriangle(arena->verts + tri->t1, arena->verts + tri->t2,
                    arena->verts + tri->t3, tri);
        }
    }
}

/* The recursive shatter paths share scratch values. Each level keeps its saved split point on the stack. */
void bsp_shattertriangle(Point3D *p1, Point3D *p2, Point3D *p3, Triangle *me)
{
    Point3D l1;
    static Point3D l2, l3;
    static Point3D *swap;
    static float qareasqd, d1, d2, d3;
    static chunk *t;

    DIFFERENCE(l1, p2, p1);
    DIFFERENCE(l2, p2, p3);
    CROSS_PRODUCT(l3, l1, l2);
    qareasqd = LENGTH_SQUARED(l3);
    if (qareasqd > bspqmaxareasqd) {
        DIFFERENCE(l3, p1, p3);
        d1 = LENGTH_SQUARED(l1);
        d2 = LENGTH_SQUARED(l2);
        d3 = LENGTH_SQUARED(l3);
        if (d3 > d2 && d3 > d1) {
            swap = p3;
            p3 = p2;
            p2 = swap;
        } else if (d2 > d3 && d2 > d1) {
            swap = p3;
            p3 = p1;
            p1 = swap;
        }
        MIDPOINT(l1, *p1, *p2);
        bsp_shattertriangle(p1, &l1, p3, me);
        if (!quitshatter)
            bsp_shattertriangle(&l1, p2, p3, me);
    } else {
        CENTROID_DELTA(l2, p1, p2, p3);
        d1 = 1.0 - LENGTH_SQUARED(l2) / bspmaxdist2hit2;
        SHATTER_SPEED(l3, l2, d1, d2);
        if (me->matindx < 0)
            t = CHUNK_CreateTriangle((chunk *)&bsphitarena->chunk, p1, p2, p3,
                me->matindx, &l3, d1, &null_uv, &null_uv, &null_uv, materials.matdefindx);
        else
            t = CHUNK_CreateTriangle((chunk *)&bsphitarena->chunk, p1, p2, p3,
                -1024, &l3, d1, &null_uv, &null_uv, &null_uv, materials.matdefindx);
        if (t)
            t->life = (int)(bsphitlife * TICKS_PER_SECOND);
        else
            quitshatter = 1;
    }
}

void bsp_shattertriangle_UV(Point3D *p1, Point3D *p2, Point3D *p3, Triangle *me,
                           TexUV *t1, TexUV *t2, TexUV *t3, matdef **matlkup)
{
    Point3D l1;
    TexUV tx;
    static Point3D l2, l3;
    static Point3D *swap;
    static TexUV *swapUV;
    static float qareasqd, d1, d2, d3;
    static chunk *t;

    DIFFERENCE(l1, p2, p1);
    DIFFERENCE(l2, p2, p3);
    CROSS_PRODUCT(l3, l1, l2);
    qareasqd = LENGTH_SQUARED(l3);
    if (qareasqd > bspqmaxareasqd) {
        DIFFERENCE(l3, p1, p3);
        d1 = LENGTH_SQUARED(l1);
        d2 = LENGTH_SQUARED(l2);
        d3 = LENGTH_SQUARED(l3);
        if (d3 > d2 && d3 > d1) {
            swapUV = t3;
            swap = p3;
            t3 = t2;
            p3 = p2;
            p2 = swap;
            t2 = swapUV;
        } else if (d2 > d3 && d2 > d1) {
            swap = p3;
            p3 = p1;
            swapUV = t3;
            t3 = t1;
            p1 = swap;
            t1 = swapUV;
        }
        MIDPOINT(l1, *p1, *p2);
        tx.u = (t1->u + t2->u) * 0.5;
        tx.v = (t1->v + t2->v) * 0.5;
        bsp_shattertriangle_UV(p1, &l1, p3, me, t1, &tx, t3, matlkup);
        if (!quitshatter)
            bsp_shattertriangle_UV(&l1, p2, p3, me, &tx, t2, t3, matlkup);
    } else {
        CENTROID_DELTA(l2, p1, p2, p3);
        d1 = 1.0 - LENGTH_SQUARED(l2) / bspmaxdist2hit2;
        SHATTER_SPEED(l3, l2, d1, d2);
        t = CHUNK_CreateTriangle((chunk *)&bsphitarena->chunk, p1, p2, p3,
            me->matindx, &l3, d1, t1, t2, t3, matlkup);
        if (t)
            t->life = (int)(bsphitlife * TICKS_PER_SECOND);
        else
            quitshatter = 1;
    }
}

void bsp_reset_visibility(arena_struct *arena, int allorupdate)
{
    if (allorupdate) {
        Triangle *tri = arena->tris;
        int tn, i, onoff;

        for (tn = 0; tn < arena->ntris; tn++, tri++)
            if (tri->extra.flags & 2)
                tri->extra.flags |= 0x30;
        for (i = 0; i < 32; i++) {
            onoff = 1;
            if (arena->bspvisoff2 & (1U << i))
                onoff = 2;
            if (arena->bspvisoff1 & (1U << i)) {
                if (onoff != 1)
                    onoff = 0;
                else
                    onoff = 4;
            }
            if (onoff != 1)
                bsp_set_vis(i, onoff, arena->ntris, arena->tris);
        }
    } else if (arena->bspvisoff3) {
        int i;

        for (i = 0; i < 32; i++) {
            unsigned int bit = 1U << i;
            if (arena->bspvisoff3 & bit) {
                bsp_set_vis(i, 2, arena->ntris, arena->tris);
                arena->bspvisoff3 &= ~bit;
            }
        }
    }
}

int BSP_RegisterHit(arena_struct *arena, Triangle *tri, int damage, int hitkind,
                    int hittype, Point3D *hitpos, Point3D *pos, Point3D *lastpos)
{
    int thit, causehit = 0, ret = 0;

    if (tri->extra.flags & GROUP_MASK) {
        thit = (tri->extra.flags >> 24) - 1;
        if (thit < BSP_HIT_GROUPS) {
            if (arena->bspcolflg[thit] & hitkind) {
                if (arena->bspcolflg[thit] & BSP_HIT_REVEAL) {
                    arena->bspvisoff3 |= 1U << (thit + 1);
                    bsp_set_vis(thit + 1, 3, arena->ntris, arena->tris);
                }
                if (arena->bspcolflg[thit] & BSP_HIT_COUNT) {
                    causehit = 1;
                    if (!damage)
                        damage = causehit;
                }
                if (arena->bspcolflg[thit] & BSP_HIT_REPORT)
                    ret |= 2;
            }
            if (arena->bspviscmd[thit] && ((arena->bspvisflg[thit] & hitkind) || causehit)) {
                bsphitdir.x = pos->x - lastpos->x;
                bsphitdir.y = pos->y - lastpos->y;
                bsphitdir.z = pos->z - lastpos->z;
                bsphitpos = *hitpos;
                arena->bspvisdamage[thit] += damage;
                run_state(arena->bspviscmd[thit], arena, hittype);
                ret |= 1;
            }
        }
    }
    return ret;
}
