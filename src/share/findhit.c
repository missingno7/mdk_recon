/* Inferred path share/findhit.c from the TU map. No retail source path in this range. */
#include "motion.h"
#include "plane.h"

static Point3D *verts;

int find_hit2(Point3D *p1, Point3D *p2, Triangle *tri)
{
    Point3D *pt1, *pt2, *pt3, ipt;
    Plane3D pln;
    float v1, v2, d1, d;

    pt1 = &verts[tri->t1];
    pt2 = &verts[tri->t2];
    pt3 = &verts[tri->t3];

    pln.A = (pt3->y-pt1->y)*(pt2->z-pt1->z) - (pt3->z-pt1->z)*(pt2->y-pt1->y);
    pln.B = (pt2->x-pt1->x)*(pt3->z-pt1->z) - (pt2->z-pt1->z)*(pt3->x-pt1->x);
    pln.C = (pt2->y-pt1->y)*(pt3->x-pt1->x) - (pt2->x-pt1->x)*(pt3->y-pt1->y);
    pln.D = -DOT(pln, *pt1);
    v1 = DIST(pln, *p1);
    v2 = DIST(pln, *p2);
    if (v1*v2 > 0) return 0;

    d1 = pln.A*(p2->x-p1->x) + pln.B*(p2->y-p1->y) + pln.C*(p2->z-p1->z);
    if (d1 == 0) /* A parallel segment selects the start endpoint. */
        d = 0;
    else
        d = -(v1/d1);
    ipt.x = p1->x + d*(p2->x-p1->x);
    ipt.y = p1->y + d*(p2->y-p1->y);
    ipt.z = p1->z + d*(p2->z-p1->z);
    if (point_in_triangle(&ipt, &pln, pt1, pt2, pt3)) {
        *p2 = ipt;
        return 1;
    }
    return 0;
}

#define COLUMN(m,i,p) ((p).x*(m)[i] + (p).y*(m)[i+4] + (p).z*(m)[i+8])
#define ROW(m,i,p) ((p).x*(m)[i] + (p).y*(m)[i+1] + (p).z*(m)[i+2] + (m)[i+3])
#define TO_LOCAL(src,dst) \
    tp3.x = (src)->x - in_rmat[3]; \
    tp3.y = (src)->y - in_rmat[7]; \
    tp3.z = (src)->z - in_rmat[11]; \
    (dst).x = COLUMN(in_rmat,0,tp3); \
    (dst).y = COLUMN(in_rmat,1,tp3); \
    (dst).z = COLUMN(in_rmat,2,tp3); \
    (dst).x *= scale; (dst).y *= scale; (dst).z *= scale

void find_hit(Point3D *p1, Point3D *p2, alien_data *alien, int *aobjindx, int *atriindx)
{
    int no, nt;
    Object *object;
    Point3D tp1, tp2, tp3;
    badguy *enemy = alien->model;
    float *in_rmat = TRANSFORM(alien).rmat;
    float scale = 1.0 / (MOTION(alien).scale * MOTION(alien).scale);

    TO_LOCAL(p1,tp1);
    TO_LOCAL(p2,tp2);
    *aobjindx = *atriindx = -1;
    for (no = 0; no < enemy->numobjs; no++) {
        object = &enemy->objlist[no];
        /* The original signed part mask can reach bit 31 on the PC. */
        if (HIDE_FLAGS(alien) & (1 << no)) continue;
        verts = object->verts;
        for (nt = 0; nt < object->ntris; nt++) {
            if (find_hit2(&tp1, &tp2, &object->tris[nt])) {
                *aobjindx = no;
                *atriindx = nt;
            }
        }
    }
    if (*aobjindx != -1) {
        p2->x = ROW(in_rmat,0,tp2);
        p2->y = ROW(in_rmat,4,tp2);
        p2->z = ROW(in_rmat,8,tp2);
    }
}
