/* Inferred path share/cyl_coll.c from the TU map. No retail source path in this range. */
#include "bsp.h"
#include <math.h>
#include "plane.h"

/* Mac spellings with the established PC linkage names. */
#define cyl_bsp_coll_trilist bsp_leaf_tri_test

typedef void (*CollisionCallback)(Plane3D *, Triangle *, Point3D *, int);
void cyl_bsp_coll_node(BspNode *node);
int cyl_bsp_coll_trilist(Point3D *, Plane3D *, Point3D *, int, int, Triangle **);
void plane_pushout(Point3D *, Plane3D *, float);
void plane_pushout_xy(Point3D *, Plane3D *, float);
int cyl_pt_in_tri(Point3D *, Point3D *, Plane3D *, Point3D *, Point3D *, Point3D *);

Triangle *cyl_bsp_coll(Point3D *, Point3D *, Point3D *, Point3D *, int, BspNode *,
                       Triangle *, Point3D *, float, Plane3D **, CollisionCallback);

static Triangle *tlist;
static Point3D *vlist;
static int allow_slide, slid;
static BspNode *nodes;
static Triangle *hittri;
static Plane3D *hitpln;
static CollisionCallback callback;
static Point3D startpos, endpos, dir, origdir, cylinder, hitpos, slidepos;
static float firstcolltime, stopmevalue, cylmag, maxslidedot;
/* PS1 cyl_bsp_coll_rout. The other boundary label sweep_state_end is slidepos.z. */
int (*sweep_state_start)(Point3D *, Plane3D *, Point3D *, int, int, Triangle **);

#include <stddef.h>
#include <string.h>
#include "inasm.h"

#define WALL_Z_LIMIT 0.75

#define SUBTRACT(out,a,b) \
    (out).x = (a).x - (b).x; \
    (out).y = (a).y - (b).y; \
    (out).z = (a).z - (b).z

#define AT_TIME(pos,time) \
    (pos).x = startpos.x + (time)*dir.x; \
    (pos).y = startpos.y + (time)*dir.y; \
    (pos).z = startpos.z + (time)*dir.z

Triangle *cyl_bsp_coll(Point3D *start, Point3D *end, Point3D *cyl, Point3D *finalpos,
                       int maxslides, BspNode *root, Triangle *trilist, Point3D *vertlist,
                       float hitvalue, Plane3D **apln, CollisionCallback fn)
{
    if (apln) *apln = NULL;
    /* Without geometry, the sweep clears the optional plane slot and leaves finalpos untouched. */
    if (!vertlist || !root) return NULL;
    sweep_state_start = cyl_bsp_coll_trilist;
    vlist = vertlist;
    startpos = *start;
    tlist = trilist;
    endpos = *end;
    cylinder = *cyl;
    nodes = root;
    stopmevalue = hitvalue;
    slid = 1;
    SUBTRACT(origdir,endpos,startpos);
    hittri = NULL;
    hitpln = NULL;
    callback = fn;
    inasm_MAT_dot(&origdir, &origdir, &maxslidedot);
    maxslidedot *= stopmevalue;
    cylmag = (fabs(cylinder.x) + fabs(cylinder.y) + fabs(cylinder.z))*2.0;

    while (maxslides >= 0 && slid) {
        hittri = NULL;
        allow_slide = maxslides ? 1 : 0;
        slid = 0;
        firstcolltime = 5000;
        SUBTRACT(dir,endpos,startpos);
        cyl_bsp_coll_node(root);
        if (slid) {
            startpos = hitpos;
            endpos = slidepos;
            if (callback) callback(hitpln,hittri,&hitpos,0);
        } else if (callback && hittri) {
            callback(hitpln,hittri,&hitpos,1);
        }
        maxslides--;
    }
    if (firstcolltime < 100.0) {
        *finalpos = hitpos;
        if (apln) *apln = hitpln;
        return hittri;
    }
    *finalpos = endpos;
    return NULL;
}

Plane3D *cyl_bsp_col_plane(void)
{
    return hitpln;
}

void cyl_bsp_coll_node(BspNode *node)
{
    int sflags;
    float cyldot;
    int eflags;
    float startdot;
    Triangle *tri;
    float enddot;
    float mindist;
    float t;
    float PnRd;
    float t2;
    Point3D tpos;
    Point3D tpos2;

    for (;;) {
        cyldot = fabs(cylinder.x*node->pln.A) + fabs(cylinder.y*node->pln.B)
               + fabs(cylinder.z*node->pln.C);
        inasm_MAT_planedist(&startpos, &node->pln, &startdot);
        sflags = 0;
        if (startdot >= -cylmag) {
            sflags |= 1;
            if (node->posidx >= 0) cyl_bsp_coll_node(&nodes[node->posidx]);
        }
        if (startdot <= cylmag) {
            sflags |= 2;
            if (node->negidx >= 0) cyl_bsp_coll_node(&nodes[node->negidx]);
        }
        inasm_MAT_planedist(&endpos, &node->pln, &enddot);
        eflags = 0;
        if (enddot >= -cylmag) eflags |= 1;
        if (enddot <= cylmag) eflags |= 2;
        if ((sflags | eflags) == 3 &&
            ((startdot < 0 && enddot >= startdot) ||
             (startdot >= 0 && enddot <= startdot))) {
            if (startdot < 0.0) {
                if (startdot > -cyldot) mindist = startdot;
                else mindist = -cyldot;
            } else {
                if (startdot < cyldot) mindist = startdot;
                else mindist = cyldot;
            }
            inasm_MAT_dot(&dir, (Point3D *)&node->pln, &PnRd);
            if (PnRd == 0.0) goto far_side;
            t = -(startdot - mindist) / PnRd;
            if (t <= firstcolltime && t <= 1.0) {
                AT_TIME(tpos,t);

                /* Retry at the plane if the leading surface missed the triangle list. */
                if (startdot >= 0.0) {
                    if (sweep_state_start(&tpos,&node->pln,&cylinder,node->samecnt,node->sameidx,&tri) == 1) goto found;
                    t2 = -startdot/PnRd;
                    if (t2 > 1.0) t2 = 1;
                    AT_TIME(tpos2,t2);
                    if (sweep_state_start(&tpos2,&node->pln,&cylinder,node->samecnt,node->sameidx,&tri) != 1)
                        goto far_side;
                    /* The original retry changes the time but retains the first position. */
                    t = t2;
                } else {
                    if (sweep_state_start(&tpos,&node->pln,&cylinder,node->oppcnt,node->oppidx,&tri) == 1) goto found;
                    t2 = -startdot/PnRd;
                    if (t2 > 1.0) t2 = 1;
                    AT_TIME(tpos2,t2);
                    if (sweep_state_start(&tpos2,&node->pln,&cylinder,node->oppcnt,node->oppidx,&tri) != 1)
                        goto far_side;
                    t = t2;
                }
found:
                hittri = tri;
                hitpln = &node->pln;
                if (allow_slide) {
                    float dot;
                    inasm_MAT_dot(&origdir, (Point3D *)&node->pln, &dot);
                    if (dot*dot > maxslidedot) {
                        slid = 0;
                        slidepos = tpos;
                    } else {
                        dot = (1.0-t)*PnRd;
                        slidepos.x = endpos.x - dot*node->pln.A;
                        slidepos.y = endpos.y - dot*node->pln.B;
                        slid = 1;
                        if ((node->pln.C >= 0 && node->pln.C < WALL_Z_LIMIT && PnRd <= 0.0) ||
                            (node->pln.C <= 0 && node->pln.C > -WALL_Z_LIMIT && 0.0 <= PnRd)) {
                            slidepos.z = endpos.z;
                            plane_pushout_xy(&slidepos,&node->pln,cyldot+0.01);
                        } else {
                            slidepos.z = endpos.z - dot*node->pln.C;
                            plane_pushout(&slidepos,&node->pln,cyldot+0.01);
                        }
                    }
                }
                firstcolltime = t;
                hitpos = tpos;
            }
        }

far_side:
        sflags = (sflags ^ eflags) & eflags;
        if (sflags & 1) {
            if (node->posidx >= 0) {
                node = &nodes[node->posidx];
                continue;
            }
        } else if (sflags & 2) {
            if (node->negidx >= 0) {
                node = &nodes[node->negidx];
                continue;
            }
        }
        break;
    }
}

int cyl_bsp_coll_trilist(Point3D *pos, Plane3D *normal, Point3D *cyl,
                      int count, int start, Triangle **trime)
{
    Triangle *tri = &tlist[start];
    Point3D *p1, *p2, *p3;
    int tn;
    for (tn = 0; tn < count; tn++, tri++) {
        if (tri->extra.flags & 0x20) continue;
        p1 = &vlist[tri->t1];
        p2 = &vlist[tri->t2];
        p3 = &vlist[tri->t3];
        if (cyl_pt_in_tri(pos,cyl,normal,p1,p2,p3)) {
            if (trime) *trime = tri;
            return 1;
        }
    }
    if (trime) *trime = NULL;
    return 0;
}

void plane_pushout(Point3D *pos, Plane3D *plane, float dist)
{
    float dot = pos->x*plane->A + pos->y*plane->B + pos->z*plane->C + plane->D;
    if (dot > dist || dot < -dist) return;
    if (dot >= 0.0)
        dot = dist - dot;
    else
        dot = -dot - dist;
    pos->x += plane->A * dot;
    pos->y += plane->B * dot;
    pos->z += plane->C * dot;
}

void plane_pushout_xy(Point3D *pos, Plane3D *plane, float dist)
{
    float dot = pos->x*plane->A + pos->y*plane->B + pos->z*plane->C + plane->D;
    if (dot > dist || dot < -dist) return;
    if (dot >= 0.0)
        dot = dist - dot;
    else
        dot = -dot - dist;
    pos->x += plane->A * dot;
    pos->y += plane->B * dot;
}

/* Project onto the two remaining axes, then clip against the cylinder extents. */
#define COMPONENT(p,i) (((float *)(p))[i])
#define CX COMPONENT(cyl,x)
#define CY COMPONENT(cyl,y)
#define EDGE_Y(bound) (tp[i][1] + (tp[nexti][1]-tp[i][1])*((bound)-tp[i][0]) / (tp[nexti][0]-tp[i][0]))
#define EDGE_X(bound) (tp[i][0] + ((bound)-tp[i][1])*(tp[nexti][0]-tp[i][0]) / (tp[nexti][1]-tp[i][1]))

int cyl_pt_in_tri(Point3D *pos, Point3D *cyl, Plane3D *normal,
                  Point3D *p1, Point3D *p2, Point3D *p3)
{
    int x, y, interflags, dclip, clip[3];
    int i, nexti, j;
    float tp[3][2], intery;
    static int xy[3][2] = {{1,2},{0,2},{0,1}};

    for (j = 0; j < 3; j++) {
        if (fabs(COMPONENT(normal,j)) < 0.1) continue;
        x = xy[j][0];
        y = xy[j][1];
        tp[0][0] = COMPONENT(p1,x) - COMPONENT(pos,x);
        tp[0][1] = COMPONENT(p1,y) - COMPONENT(pos,y);
        tp[1][0] = COMPONENT(p2,x) - COMPONENT(pos,x);
        tp[1][1] = COMPONENT(p2,y) - COMPONENT(pos,y);
        tp[2][0] = COMPONENT(p3,x) - COMPONENT(pos,x);
        tp[2][1] = COMPONENT(p3,y) - COMPONENT(pos,y);
        for (i = 0; i < 3; i++) {
            clip[i] = 0;
            if (tp[i][0] < -CX) clip[i] = 1;
            else if (tp[i][0] > CX) clip[i] = 2;
            if (tp[i][1] < -CY) clip[i] |= 4;
            else if (tp[i][1] > CY) clip[i] |= 8;
            if (!clip[i]) break;
        }
        if (i != 3) continue;
        if (clip[0] & clip[1] & clip[2]) return 0;
        dclip = clip[0] | clip[1] | clip[2];
        if (dclip & 3) {
            dclip = 12;
            for (i = 0; i < 3; i++) {
                if (i == 2) nexti = 0;
                else nexti = i+1;
                if (!(clip[i] & 3)) dclip &= clip[i];
                interflags = clip[i] ^ clip[nexti];
                if (interflags & 1) {
                    intery = EDGE_Y(-CX);
                    if (intery < -CY) dclip &= 4;
                    else if (intery > CY) dclip &= 8;
                    else dclip = 0;
                }
                if (interflags & 2) {
                    intery = EDGE_Y(CX);
                    if (intery < -CY) dclip &= 4;
                    else if (intery > CY) dclip &= 8;
                    else dclip = 0;
                }
                if (!dclip) break;
            }
            if (dclip) return 0;
        } else {
            /* Both C tests below repeat bounds checks inside the accepted
             * interval. Retain the PC comparisons at 40a1d1 and 40a246. */
            dclip = 3;
            for (i = 0; i < 3; i++) {
                if (i == 2) nexti = 0;
                else nexti = i+1;
                interflags = clip[i] ^ clip[nexti];
                if (interflags & 4) {
                    intery = EDGE_X(-CY);
                    /* The original outside tests are nested inside the in-range branch and cannot
                     * execute. Preserve the clipping tests. */
                    if (intery >= -CX && intery <= CX) {
                        if (intery < -CX) dclip &= 1;
                        else if (intery > CX) dclip &= 2;
                        else dclip = 0;
                    }
                }
                if (interflags & 8) {
                    intery = EDGE_X(CY);
                    if (intery >= -CX && intery <= CX) {
                        if (intery < -CX) dclip &= 1;
                        else if (intery > CX) dclip &= 2;
                        else dclip = 0;
                    }
                }
                if (!dclip) break;
            }
            if (dclip) return 0;
        }
    }
    return 1;
}
