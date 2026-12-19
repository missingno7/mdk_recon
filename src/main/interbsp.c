/* Inferred path main/interbsp.c from the TU map. No retail source path in this range. */
#include <stddef.h>
#include "bsp.h"

BspNode *intersect_bsp(Point3D *inp1, Point3D *inp2, BspNode *in_nodelist, Triangle *in_itrilist, Point3D *in_ivertlist, Point3D *outhitpt);
BspNode *intersect_floor_bsp(Point3D *inp1, Point3D *inp2, BspNode *in_nodelist, Triangle *in_itrilist, Point3D *in_ivertlist, Point3D *outhitpt);
Triangle *intersect_bsp_gettri(void);
typedef enum { ANY_FACE, FLOOR, WALL } IntersectionType;

static Plane3D *save_hitplane;
Point3D *pos1, *pos2;
static Point3D ihitpos;
static Triangle *save_hittri;
BspNode *nodelist;
static Triangle *itrilist;
static Point3D *vertlist;
static IntersectionType type;
static int backface;

int intersect_trilist(Plane3D *normal, int count, int start)
{
    Triangle *tri = itrilist + start;
    Point3D *p1, *p2, *p3;
    int tn;

    for (tn = 0; tn < count; tn++, tri++) {
        if (tri->extra.flags & TRI_NO_COLLISION)
            continue;
        p1 = vertlist + tri->t1;
        p2 = vertlist + tri->t2;
        p3 = vertlist + tri->t3;
        if (point_in_triangle(&ihitpos, normal, p1, p2, p3)) {
            save_hittri = tri;
            save_hitplane = normal;
            return 1;
        }
    }
    return 0;
}

void get_inter(float v1, Point3D *p1, Point3D *p2, Plane3D *pln, Point3D *ipt)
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

#include <math.h>

#define DIST(pl,p) ((pl).A * (p)->x + (pl).B * (p)->y + (pl).C * (p)->z + (pl).D)

BspNode *intersect_bsp_node(BspNode *node)
{
    float d1, d2;
    BspNode *ret = NULL;

    if (!node)
        return NULL;
    d1 = DIST(node->pln, pos1);
    d2 = DIST(node->pln, pos2);
    if (d1 >= 0.0) {
        if (node->posidx >= 0)
            ret = intersect_bsp_node(nodelist + node->posidx);
    } else if (node->negidx >= 0)
        ret = intersect_bsp_node(nodelist + node->negidx);

    if (ret)
        return ret;
    /* The original descends across the plane only for a strict sign change. Preserve the on-plane case. */
    if (d1 * d2 < 0.0) {
        if (type == ANY_FACE || (type == WALL && fabs(node->pln.C) <= .707) ||
            (type == FLOOR && fabs(node->pln.C) >= .5)) {
            get_inter(d1, pos1, pos2, &node->pln, &ihitpos);
            if (type != FLOOR) {
                if (intersect_trilist(&node->pln, node->samecnt, node->sameidx))
                    return node;
                if (intersect_trilist(&node->pln, node->oppcnt, node->oppidx))
                    return node;
            } else if (node->pln.C >= .5) {
                if (intersect_trilist(&node->pln, node->samecnt, node->sameidx))
                    return node;
            } else if (intersect_trilist(&node->pln, node->oppcnt, node->oppidx))
                return node;
        }
        if (d1 < 0.0) {
            if (node->posidx >= 0)
                ret = intersect_bsp_node(nodelist + node->posidx);
        } else if (node->negidx >= 0)
            ret = intersect_bsp_node(nodelist + node->negidx);
    }
    return ret;
}

BspNode *intersect_bsp(Point3D *inp1, Point3D *inp2, BspNode *in_nodelist,
                       Triangle *in_itrilist, Point3D *in_ivertlist, Point3D *outhitpt)
{
    BspNode *hit;

    if (!in_ivertlist)
        return NULL;
    nodelist = in_nodelist;
    itrilist = in_itrilist;
    vertlist = in_ivertlist;
    pos1 = inp1;
    pos2 = inp2;
    ihitpos.x = ihitpos.y = ihitpos.z = 0;
    save_hittri = NULL;
    backface = 1;
    type = ANY_FACE;
    hit = intersect_bsp_node(nodelist);
    if (hit)
        *outhitpt = ihitpos;
    return hit;
}

BspNode *intersect_floor_bsp(Point3D *inp1, Point3D *inp2, BspNode *in_nodelist,
                       Triangle *in_itrilist, Point3D *in_ivertlist, Point3D *outhitpt)
{
    BspNode *hit;

    if (!in_ivertlist)
        return NULL;
    nodelist = in_nodelist;
    itrilist = in_itrilist;
    vertlist = in_ivertlist;
    pos1 = inp1;
    pos2 = inp2;
    ihitpos.x = ihitpos.y = ihitpos.z = 0;
    save_hittri = NULL;
    type = FLOOR;
    backface = 0;
    hit = intersect_bsp_node(nodelist);
    if (hit)
        *outhitpt = ihitpos;
    return hit;
}

Triangle *intersect_bsp_gettri(void)
{
    return save_hittri;
}
