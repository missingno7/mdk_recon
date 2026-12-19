/* Inferred path main/tr_alops.c from the PC function group. */
#include "state.h"
#include "alien_views.h"
#include "tr_actor.h"
#include "camera.h"
#include <math.h>
#include <string.h>
#include <stdio.h>
#include "inasm.h"
#include "xform3d.h"
int FAN_Check(arena_struct *arena, Point3D *pos, Point3D *vel, int checktype);

float dir_to_obj(Point3D *src, Point3D *obj)
{
    float xdiff, ydiff, ang;
    xdiff = obj->x - src->x;
    ydiff = obj->y - src->y;
    if (xdiff == 0 && ydiff == 0)
        ang = 0;
    else
        ang = atand2pos(ydiff, xdiff);
    return ang;
}

int opcompare(int type, float a, float b, float c)
{
    float diff;
    if (type == 1) return a < b;
    if (type == 2) return a > b;
    /* Codes 3 and 4 use a 0.05 tolerance. The range tests below include their endpoints. */
    if (type == 3) return a - 0.05 < b;
    if (type == 4) return a + 0.05 > b;
    diff = a - b;
    if (type == 5) return fabs(diff) < 0.05;
    if (type == 6) return fabs(diff) >= 0.05;
    if (type == 7) return a >= b && a <= c;
    if (type == 8) return a <= b || a >= c;
    return 0;
}

#include <stdlib.h>
int rndint(int limit);
float DISTANCE2(Point3D *a, Point3D *b);

#define DEST(a) (*(Point3D *)((a)->commandState + 8))
#define MOVE_MODE(a) ((a)->commandState[6])
#define MOVEMENT(a) (*(Point3D *)((a)->limits + 0x28))
#define RESET_MOVE(a) do { \
    (a)->movement[0] = 0; \
    (a)->movement[1] = 0; \
    MOVEMENT(a).x = MOVEMENT(a).y = MOVEMENT(a).z = 0; \
    (a)->status &= ~8; \
} while (0)
#define HOT_POS(pt,h) do { \
    (pt).x = (h)->pos.x; (pt).y = (h)->pos.y; (pt).z = (h)->pos.z; \
} while (0)

BspNode *intersect_bsp(Point3D *inp1, Point3D *inp2, BspNode *in_nodelist, Triangle *in_itrilist, Point3D *in_ivertlist, Point3D *outhitpt);
BspNode *intersect_floor_bsp(Point3D *inp1, Point3D *inp2, BspNode *in_nodelist, Triangle *in_itrilist, Point3D *in_ivertlist, Point3D *outhitpt);
#define TRACE(fn,room,from,to,hit) \
    fn(from, to, (room)->nodes, (room)->tris, (room)->verts, hit)

#include "world.h"

/* Alien contact bits. */
#define CONTACT_WALL 1
#define CONTACT_FLOOR 2
#define CONTACT_ACTOR 16

/* The compare and clamp use their original literal types. */
#define TERMINAL_FALL_SPEED_THRESHOLD 220.
#define TERMINAL_FALL_SPEED 220

float DISTANCE(Point3D *a, Point3D *b);

#pragma pack(1)
typedef struct { float dist; Point3D pos; } HidePoint;
#pragma pack()

#define SET_HIDE(a,mode,pt) do { \
    MOVE_MODE(a) = mode; \
    DEST(a) = pt; \
    *(Point3D *)((a)->commandState + 20) = DEST(a); \
    RESET_MOVE(a); \
} while (0)
void find_hide(alien_data *a)
{
    Hotspot *h;
    Point3D pt, end, start, hit;
    float dist, playerDist, pick;
    int n, count, i, j;
    float sum;
    arena_struct *room = a->arena;
    HidePoint best[3];

    count = 0;
    for (n = room->nhot, h = room->hotlist; n > 0; --n, ++h) {
        if (h->type != 5) continue;
        HOT_POS(pt, h);
        dist = DISTANCE(&pt, &MOTION(a).pos);
        if (dist < 10.f || dist > 400.f) continue;
        playerDist = DISTANCE(&damp_loc.pos, &MOTION(a).pos);
        if (playerDist < dist || DISTANCE(&damp_loc.pos, &pt) > playerDist) continue;

        start = damp_loc.pos;
        start.z += 5.f;
        end = pt;
        end.z += 5.f;
        room = damp_loc.arena;
        if (!TRACE(intersect_bsp, room, &start, &end, &hit)) {
            room = damp_loc.arenashow;
            if (damp_loc.mat_loading || !room || !TRACE(intersect_bsp, room, &start, &end, &hit))
                continue;
        }
        start = MOTION(a).pos;
        start.z += 5.f;
        end = pt;
        end.z += 5.f;
        room = a->arena;
        if (TRACE(intersect_bsp, room, &start, &end, &hit)) continue;

        for (i = 0; i < count; ++i)
            if (dist < best[i].dist) break;
        for (j = 2; j > i; --j) best[j] = best[j-1];
        if (i < 3) {
            best[i].dist = dist;
            best[i].pos = pt;
            if (count < 3) ++count;
        }
    }
    if (!count) {
        MOVE_MODE(a) = 0;
        return;
    }
    if (count == 1) {
        SET_HIDE(a, 0x2b, best[0].pos);
        return;
    }
    sum = 0;
    for (i = 0; i < count; ++i) sum += best[i].dist;
    for (i = 0; i < count; ++i) best[i].dist = sum - best[i].dist;
    sum = 0;
    for (i = 0; i < count; ++i) sum += best[i].dist;
    pick = rndint((int)sum);
    for (i = 0; i < count - 1; ++i) {
        pick -= best[i].dist;
        if (pick <= 0) break;
    }
    SET_HIDE(a, 0x2b, best[i].pos);
}
void move_hide(alien_data *a)
{
    Hotspot *h;
    Point3D pt;
    float dist, playerDist, pick, sum;
    int n, count, i, j;
    arena_struct *room = a->arena;
    HidePoint best[3];

    count = 0;
    for (n = room->nhot, h = room->hotlist; n > 0; --n, ++h) {
        if (h->type != 5) continue;
        HOT_POS(pt, h);
        dist = DISTANCE2(&pt, &MOTION(a).pos);
        if (dist < 5.f || dist > 400.f) continue;
        playerDist = DISTANCE2(&damp_loc.pos, &MOTION(a).pos);
        if (playerDist < dist || DISTANCE2(&damp_loc.pos, &pt) > playerDist) continue;

        for (i = 0; i < count; ++i)
            if (dist < best[i].dist) break;
        for (j = 2; j > i; --j) best[j] = best[j-1];
        if (i < 3) {
            best[i].dist = dist;
            best[i].pos = pt;
            if (count < 3) ++count;
        }
    }
    if (!count) {
        MOVE_MODE(a) = 0;
        return;
    }
    if (count == 1) {
        SET_HIDE(a, 0xc5, best[0].pos);
        return;
    }
    sum = 0;
    for (i = 0; i < count; ++i) sum += best[i].dist;
    for (i = 0; i < count; ++i) best[i].dist = sum - best[i].dist;
    sum = 0;
    for (i = 0; i < count; ++i) sum += best[i].dist;
    pick = rndint((int)sum);
    for (i = 0; i < count - 1; ++i) {
        pick -= best[i].dist;
        if (pick <= 0) break;
    }
    SET_HIDE(a, 0xc5, best[i].pos);
}

#define WRAP_DIFF(d) do { \
    if ((d) > 180.f) (d) = (d) - (int)(((d) + 180.f) * (1.f / 360.f)) * 360.; \
    else if ((d) < (float)-180.) (d) = (d) + (int)((180.f - (d)) * (1.f / 360.f)) * 360.; \
} while (0)
void thome_turn2(alien_data *a, Point3D *home, float *angle)
{
    float newvpn, xdiff, ydiff, diff, turnspeed;
    xdiff = home->x - MOTION(a).pos.x;
    ydiff = home->y - MOTION(a).pos.y;
    if (xdiff == 0 && ydiff == 0)
        newvpn = MOTION(a).vpn;
    else
        newvpn = atand2pos(ydiff, xdiff);
    diff = newvpn - MOTION(a).vpn;
    WRAP_DIFF(diff);
    *angle = diff;
    turnspeed = g_timing.g_frame_dt * 180.f;
    if (diff < 0) {
        float remaining = -diff;
        if (turnspeed > remaining) turnspeed = remaining;
        MOTION(a).vpn -= turnspeed;
        if (MOTION(a).vpn < 0) MOTION(a).vpn += 360.f;
    } else if (diff > 0) {
        if (turnspeed > diff) turnspeed = diff;
        MOTION(a).vpn += turnspeed;
        if (MOTION(a).vpn >= 360.f) MOTION(a).vpn -= 360.f;
    }
}

void thome_turn(alien_data *a, Point3D *home)
{
    float diff;
    thome_turn2(a, home, &diff);
}

void ALIEN_Strafe(alien_data *a, Point3D *dir);
void thome_weak(alien_data *a, Point3D *home)
{
    float newvpn, turn, dy, diff, c, s, speed, step, delta, dx;
    dx = home->x - MOTION(a).pos.x;
    dy = home->y - MOTION(a).pos.y;
    if (dx == 0 && dy == 0) newvpn = MOTION(a).vpn;
    else newvpn = atand2pos(dy, dx);
    diff = fabs(MOTION(a).vpn - newvpn);
    while (diff >= 360.f) diff -= 360.f;
    if (diff > 180.f) diff = 360.f - diff;
    if (diff < 30.f) {
        Point3D dir;
        sincosd(MOTION(a).vpn, &s, &c);
        dir.x = c * 0.866;
        dir.y = s * 0.866;
        dir.z = -0.5f;
        ALIEN_Strafe(a, &dir);
    }
    speed = MOTION(a).speed;
    if (diff < 90.f || fabs(MOTION(a).pos.x - home->x) > 30. ||
        fabs(MOTION(a).pos.y - home->y) > 30.) {
        delta = newvpn - MOTION(a).vpn;
        turn = g_timing.g_frame_dt * 180.f;
        if (delta < (float)-180.) {
            MOTION(a).vpn += turn;
            if (MOTION(a).vpn >= 360.f) {
                MOTION(a).vpn -= 360.f;
                if (MOTION(a).vpn > newvpn) MOTION(a).vpn = newvpn;
            }
        } else if (delta < 0) {
            MOTION(a).vpn -= turn;
            if (MOTION(a).vpn < newvpn) MOTION(a).vpn = newvpn;
        } else if (delta < 180.f) {
            MOTION(a).vpn += turn;
            if (MOTION(a).vpn > newvpn) MOTION(a).vpn = newvpn;
        } else {
            MOTION(a).vpn -= turn;
            if (MOTION(a).vpn < 0) {
                MOTION(a).vpn += 360.f;
                if (MOTION(a).vpn < newvpn) MOTION(a).vpn = newvpn;
            }
        }
        if (diff > 22.5) {
            speed -= g_timing.dt_ticks * 0.05;
            if (speed < 0.33333333) speed = 0.33333333;
        } else {
            speed += g_timing.dt_ticks * 0.16666667 * (22.5 - diff) * 0.044444444444444446;
            if (speed > 2.33333333) speed = 2.33333333;
        }
        MOTION(a).speed = speed;
    }
    sincosd(MOTION(a).vpn, &s, &c);
    step = speed * g_timing.dt_ticks;
    MOTION(a).pos.x += step * c;
    MOTION(a).pos.y += step * s;
    if (MOTION(a).pos.z < home->z) {
        MOTION(a).pos.z += step * 0.25;
        if (MOTION(a).pos.z > home->z) MOTION(a).pos.z = home->z;
    } else {
        MOTION(a).pos.z -= step * 0.25;
        if (MOTION(a).pos.z < home->z) MOTION(a).pos.z = home->z;
    }
}

void tgrav_alien(alien_data *a)
{
    if (a->flags & 2) {
        MOTION(a).vel.z -= MOTION(a).ginertia * g_timing.g_frame_dt;
        if ((GAME_STATE.level_index != 1 || !(a->flags & 0x40)) &&
            FAN_Check(a->arena, &MOTION(a).pos, &MOTION(a).vel, 2) &&
            (a->flags & 0x45000) == 0x1000 &&
            a->pickup.kind != 128 && a->pickup.kind != 4) {
            MOTION(a).vel.x *= 0.1;
            MOTION(a).vel.y *= 0.1;
        }
        if (MOTION(a).vel.z < -TERMINAL_FALL_SPEED_THRESHOLD) MOTION(a).vel.z = -TERMINAL_FALL_SPEED;
    }
}

Triangle *tpush_alien(alien_data *a, float dx, float dy, float dz, Point3D *coll, float threshold, Plane3D **plane);
int FAN_CheckConveyors(arena_struct *arena, Point3D *pos, Point3D *vel, Triangle *standface);
arena_struct *check_connect(arena_struct *, Point3D *, Point3D *);
void destroy_alien_quiet_ds(alien_data *alien);

#define PUSH(a) (*(Point3D *)((a)->limits + 24))
#define BBOX(a) (CONTACT(a).bbox)
/* The first vector gives the horizontal extents and the second the center offset. The caller fills in z. */
#define CYLINDER(a,cyl) do { \
    cyl[0].x = (BBOX(a).max.x - BBOX(a).min.x) * 0.25; \
    cyl[0].y = (BBOX(a).max.y - BBOX(a).min.y) * 0.25; \
    cyl[0].z = fabs(BBOX(a).max.z - MOTION(a).pos.z) * 0.5; \
    cyl[1].x = (BBOX(a).max.x + BBOX(a).min.x) * 0.5 - MOTION(a).pos.x; \
    cyl[1].y = (BBOX(a).max.y + BBOX(a).min.y) * 0.5 - MOTION(a).pos.y; \
} while (0)

#define REFLECT(v,p,dot) do { \
    inasm_MAT_dot((Point3D *)(p), &(v), &(dot)); \
    dot *= -1.8; \
    (v).x += (p)->A * dot; (v).y += (p)->B * dot; (v).z += (p)->C * dot; \
} while (0)

#define SQ(x) ((x)*(x))
void tinertia_alien(alien_data *a)
{
    float dot;
    Point3D cyl[2], step;
    Plane3D *plane;
    float newspeed;
    double square;
    a->status &= ~(CONTACT_WALL | CONTACT_FLOOR | CONTACT_ACTOR);
    if (!(a->flags & 2)) {
        square = SQ(MOTION(a).vel.z) + SQ(MOTION(a).vel.x) + SQ(MOTION(a).vel.y);
        if (square != 0) {
            float speed = sqrt(square);

            newspeed = speed;
            newspeed -= MOTION(a).ainertia * g_timing.g_frame_dt;
            if (newspeed < 0.0) newspeed = 0;
            newspeed /= speed;
            MOTION(a).vel.x *= newspeed;
            MOTION(a).vel.y *= newspeed;
            MOTION(a).vel.z *= newspeed;
        }
    } else {
        square = SQ(MOTION(a).vel.x) + SQ(MOTION(a).vel.y);
        if (square != 0) {
            float speed = sqrt(square);

            newspeed = speed;
            newspeed -= MOTION(a).ainertia * g_timing.g_frame_dt;
            if (newspeed < 0.0) newspeed = 0;
            newspeed /= speed;
            MOTION(a).vel.x *= newspeed;
            MOTION(a).vel.y *= newspeed;
        }
    }

    CYLINDER(a, cyl);
    cyl[1].z = cyl[0].z + 0.5;
    step.x = step.y = step.z = 0;
    if (a->standface) FAN_CheckConveyors(a->arena, &MOTION(a).pos, &step, a->standface);
    step.x += (MOTION(a).vel.x + PUSH(a).x) * g_timing.g_frame_dt;
    step.y += (MOTION(a).vel.y + PUSH(a).y) * g_timing.g_frame_dt;
    step.z += (MOTION(a).vel.z + PUSH(a).z) * g_timing.g_frame_dt;
    if (tpush_alien(a, step.x, step.y, 0, cyl, 0.75f, &plane)) {
        a->status |= 1;
        if (a->flags & 0x20000000) {
            REFLECT(MOTION(a).vel, plane, dot);
            step.z += plane->C * dot * g_timing.g_frame_dt;
        }
    }
    cyl[0].z += MOTION(a).flooroff * 0.5;
    cyl[1].z += -MOTION(a).flooroff * 0.5 - 0.5;
    a->standface = tpush_alien(a, 0, 0, step.z, cyl, 0.5f, (Plane3D **)&a->standplane);
    if (a->standface) {
        if (step.z <= 0.0) a->status |= 2;
        else a->standface = NULL;
        if (a->flags & 0x20000000) {
            float dot;
            REFLECT(MOTION(a).vel, (Plane3D *)a->standplane, dot);
        } else MOTION(a).vel.z = 0;
    }
    PUSH(a).x = PUSH(a).y = PUSH(a).z = 0;
    if (MOTION(a).pos.z < a->arena->bounds[0].z - 200.f)
        destroy_alien_quiet_ds(a);
    if ((a->flags & 0x80000) && !a->newarena)
        a->newarena = check_connect(a->arena, &CONTACT(a).lastpos, &MOTION(a).pos);
}

void create_ricochet(arena_struct *arena, Point3D *pos, char *name, int count, int kind);
void hurt_damp(int, Point3D *);

#define DOT(v,p) ((v)->x * (p).x + (v)->y * (p).y + (v)->z * (p).z)
#define PROJECT(out,p,v,t) do { \
    (out).x = (p).x + (v)->x * (t); \
    (out).y = (p).y + (v)->y * (t); \
    (out).z = (p).z + (v)->z * (t); \
} while (0)

void ALIEN_Strafe(alien_data *a, Point3D *dir)
{
    int hitdamp = 0;
    float d1, d;
    Point3D target, hit;
    arena_struct *room;

    d1 = DOT(dir, damp_loc.pos);
    d = -(DOT(dir, MOTION(a).pos) - d1);
    if (d > 0. && d < 150.f) {
        PROJECT(target, MOTION(a).pos, dir, d);
        d1 = target.x - damp_loc.pos.x;
        d = target.y - damp_loc.pos.y;
        if (d1*d1 + d*d < 3. && damp_loc.pos.z - 0.5 < target.z && damp_loc.pos.z + 5. > target.z) {
            hitdamp = 1;
            goto trace;
        }
    }
    PROJECT(target, MOTION(a).pos, dir, 150.f);
trace:
    room = a->arena;
    if (room && TRACE(intersect_bsp, room, &MOTION(a).pos, &target, &hit)) {
        create_ricochet(room, &hit, NULL, 1, 1);
        return;
    }
    room = room == damp_loc.arena ? damp_loc.arenashow : damp_loc.arena;
    if (room && !damp_loc.mat_loading && TRACE(intersect_bsp, room, &MOTION(a).pos, &target, &hit)) {
        create_ricochet(room, &hit, NULL, 1, 1);
        return;
    }
    if (hitdamp) {
        create_ricochet(damp_loc.arena, &target, NULL, 1, 0);
        hurt_damp(1, &MOTION(a).pos);
    }
}

int strmatch(char *s1, char *s2);

Object *ALIEN_FindPart(alien_data *me, char *name)
{
    int i;
    for (i = 0; i < me->model->numobjs; ++i)
        if (strmatch(me->model->objlist[i].oname, name))
            return &me->model->objlist[i];
    return NULL;
}

int ALIEN_FindPartN(alien_data *me, char *name)
{
    int i;
    for (i = 0; i < me->model->numobjs; ++i)
        if (strmatch(me->model->objlist[i].oname, name))
            return i;
    return -1;
}

#define SCALE_AXIS(k) \
    size = (box->max.k - box->min.k) * 0.5f * scale; \
    cen = (box->max.k + box->min.k) * 0.5f; \
    box->min.k = cen - size; \
    box->max.k = cen + size

void scale_bbox(float scale, BoundBox *box)
{
    float size, cen;
    SCALE_AXIS(x);
    SCALE_AXIS(y);
    SCALE_AXIS(z);
}

int hit_bbox_bbox(BoundBox *a, BoundBox *b);

int hit_bbox_albox(BoundBox *box, BoundBox *hit, alien_data *a)
{
    int i;
    Object *obj = a->model->objlist;
    for (i = 0; i < a->model->numobjs; ++i, ++obj) {
        BoundBox *part = &obj->tf_bbox;
        if (HIDE_FLAGS(a) & (1u << i)) continue;
        if (hit_bbox_bbox(box, part)) {
            *hit = *part;
            return 1;
        }
    }
    return 0;
}

/* Test crossing a face, retaining the earliest intersection. */
#define INSIDE(k) (i.k <= box->max.k && i.k >= box->min.k)
#define CROSS_FACE(k,u,w,side,op,bit,check_w) do { \
    outside |= bit; \
    if (p2->k op box->side.k) { \
        nt = (box->side.k - p1->k) / v.k; \
        if (nt < t) { \
            i.k = box->side.k; \
            i.u = p1->u + nt * v.u; \
            i.w = p1->w + nt * v.w; \
            if (INSIDE(u) && (check_w)) { \
                t = nt; \
                *inter = i; \
                if (slide) { \
                    slide->k = box->side.k; \
                    slide->u = p2->u; \
                    slide->w = p2->w; \
                } \
            } \
        } \
    } \
} while (0)
#define TEST_AXIS(k,u,w,lo,hi,check_w) do { \
    if (p1->k <= box->min.k) CROSS_FACE(k,u,w,min,>,lo,check_w); \
    else if (p1->k >= box->max.k) CROSS_FACE(k,u,w,max,<,hi,check_w); \
} while (0)
#define SLIDE_OUT(k) \
    if ((p1->k <= c.k && (double)v.k < 0.) || (p1->k >= c.k && (double)v.k > 0.)) \
        slide->k = p2->k; \
    else slide->k = p1->k
int hit_vec_bbox_2(Point3D *p1, Point3D *p2, BoundBox *box, Point3D *inter, Point3D *slide)
{
    /* Keep the nearest crossing and project the endpoint onto its face. */
    int outside;
    Point3D i;
    float t, nt;
    Point3D v;

    v.x = (double)p2->x - p1->x;
    v.y = p2->y - p1->y;
    v.z = p2->z - p1->z;
    outside = 0;
    t = 1.1f;
    if (p1->x <= box->min.x) {
        outside |= 1;
        if (p2->x > box->min.x) {
            nt = box->min.x - p1->x;
            nt /= v.x;
            if (nt < t) {
                i.x = box->min.x;
                i.y = p1->y + nt * v.y;
                i.z = p1->z + nt * v.z;
                if (INSIDE(y) && INSIDE(z)) {
                    t = nt;
                    *inter = i;
                    if (slide) {
                        slide->x = box->min.x;
                        slide->y = p2->y;
                        slide->z = p2->z;
                    }
                }
            }
        }
    } else if (p1->x >= box->max.x) {
        outside |= 2;
        if (p2->x < box->max.x) {
            nt = box->max.x - p1->x;
            nt /= v.x;
            if (nt < t) {
                i.x = box->max.x;
                i.y = p1->y + nt * v.y;
                i.z = p1->z + nt * v.z;
                if (INSIDE(y) && INSIDE(z)) {
                    t = nt;
                    *inter = i;
                    if (slide) {
                        slide->x = box->max.x;
                        slide->y = p2->y;
                        slide->z = p2->z;
                    }
                }
            }
        }
    }
    if (p1->y <= box->min.y) {
        outside |= 4;
        if (p2->y > box->min.y) {
            nt = box->min.y - p1->y;
            nt /= v.y;
            if (nt < t) {
                i.y = box->min.y;
                i.x = p1->x + nt * v.x;
                i.z = p1->z + nt * v.z;
                if (INSIDE(x) && INSIDE(z)) {
                    t = nt;
                    *inter = i;
                    if (slide) {
                        slide->y = (double)box->min.y;
                        slide->x = p2->x;
                        slide->z = p2->z;
                    }
                }
            }
        }
    } else if (p1->y >= box->max.y) {
        outside |= 8;
        if (p2->y < box->max.y) {
            nt = box->max.y - p1->y;
            nt /= v.y;
            if (nt < t) {
                i.y = box->max.y;
                i.x = p1->x + nt * v.x;
                i.z = p1->z + nt * v.z;
                if (INSIDE(x) && INSIDE(z)) {
                    t = nt;
                    *inter = i;
                    if (slide) {
                        slide->y = box->max.y;
                        slide->x = p2->x;
                        slide->z = p2->z;
                    }
                }
            }
        }
    }
    if (p1->z <= box->min.z) {
        outside |= 16;
        if (p2->z > box->min.z) {
            nt = box->min.z - p1->z;
            nt /= v.z;
            if (nt < t) {
                i.z = box->min.z;
                i.x = p1->x + nt * v.x;
                i.y = p1->y + nt * v.y;
                if (INSIDE(x) && INSIDE(y)) {
                    t = nt;
                    *inter = i;
                    if (slide) {
                        slide->z = box->min.z;
                        slide->x = p2->x;
                        slide->y = p2->y;
                    }
                }
            }
        }
    } else if (p1->z >= box->max.z) {
        outside |= 32;
        if (p2->z < box->max.z) {
            nt = box->max.z - p1->z;
            nt /= v.z;
            if (nt < t) {
                i.z = box->max.z;
                i.x = p1->x + nt * v.x;
                i.y = p1->y + nt * v.y;
                if (INSIDE(x) && INSIDE(y)) {
                    t = nt;
                    *inter = i;
                    if (slide) {
                        slide->z = box->max.z;
                        slide->x = p2->x;
                        slide->y = p2->y;
                    }
                }
            }
        }
    }
    if (!outside) {
        *inter = *p1;
        if (slide) {
            Point3D c;
            float left = box->min.x;
            c.x = (left + box->max.x) * 0.5;
            c.y = (box->min.y + box->max.y) * 0.5;
            c.z = (box->min.z + box->max.z) * 0.5;
            SLIDE_OUT(x);
            SLIDE_OUT(y);
            SLIDE_OUT(z);
        }
        return 2;
    }
    return (double)t <= 1.;
}
int hit_vec_bbox_2_noz(Point3D *p1, Point3D *p2, BoundBox *box, Point3D *inter, Point3D *slide)
{
    /* Clip against the four side faces. */
    int outside;
    float t;
    Point3D v;
    Point3D i;
    double mid_y;
    float nt;

    v.x = p2->x - p1->x;
    v.y = p2->y - p1->y;
    v.z = p2->z - p1->z;
    outside = 0;
    t = 1.1f;
    if (p1->z < box->min.z && p2->z < box->min.z) return 0;
    if (p1->z > box->max.z && p2->z > box->max.z) return 0;

    if (p1->x <= box->min.x) {
        outside |= 1;
        if (p2->x > box->min.x) {
            nt = (box->min.x - p1->x) / v.x;
            if (nt < t) {
                i.x = box->min.x;
                i.y = p1->y + nt * v.y;
                i.z = p1->z + nt * v.z;
                if (i.y <= box->max.y && i.y >= box->min.y) {
                    t = nt;
                    *inter = i;
                    if (slide) {
                        slide->x = box->min.x;
                        slide->y = p2->y;
                        slide->z = p2->z;
                    }
                }
            }
        }
    } else if (p1->x >= box->max.x) {
        outside |= 2;
        if (p2->x < box->max.x) {
            nt = (box->max.x - p1->x) / v.x;
            if (nt < t) {
                i.x = box->max.x;
                i.y = p1->y + nt * v.y;
                i.z = p1->z + nt * v.z;
                if (i.y <= box->max.y && i.y >= box->min.y) {
                    t = nt;
                    *inter = i;
                    if (slide) {
                        slide->x = box->max.x;
                        slide->y = p2->y;
                        slide->z = p2->z;
                    }
                }
            }
        }
    }

    if (p1->y <= box->min.y) {
        outside |= 4;
        if (p2->y > box->min.y) {
            nt = (box->min.y - p1->y) / v.y;
            if (nt < t) {
                i.y = box->min.y;
                i.x = p1->x + nt * v.x;
                i.z = p1->z + nt * v.z;
                if (i.x <= box->max.x && i.x >= box->min.x) {
                    t = nt;
                    *inter = i;
                    if (slide) {
                        slide->y = box->min.y;
                        slide->x = p2->x;
                        slide->z = p2->z;
                    }
                }
            }
        }
    } else if (p1->y >= box->max.y) {
        outside |= 8;
        if (p2->y < box->max.y) {
            nt = (box->max.y - p1->y) / v.y;
            if (nt < t) {
                i.y = box->max.y;
                i.x = p1->x + nt * v.x;
                i.z = p1->z + nt * v.z;
                if (i.x <= box->max.x && i.x >= box->min.x) {
                    t = nt;
                    *inter = i;
                    if (slide) {
                        slide->y = box->max.y;
                        slide->x = p2->x;
                        slide->z = p2->z;
                    }
                }
            }
        }
    }

    if (!outside) {
        *inter = *p1;
        if (slide) {
            Point3D c;
            double mid_x;

            mid_x = (box->min.x + box->max.x) * 0.5;
            c.x = mid_x;
            mid_y = (box->min.y + box->max.y) * 0.5;
            c.y = mid_y;

            if ((p1->x <= c.x && v.x < 0.0) ||
                (p1->x >= c.x && v.x > 0.0))
                slide->x = p2->x;
            else
                slide->x = p1->x;
            if ((p1->y <= c.y && v.y < 0.0) ||
                (p1->y >= c.y && v.y > 0.0))
                slide->y = p2->y;
            else
                slide->y = p1->y;
            slide->z = p2->z;
        }
        return 2;
    }
    return t <= 1.0;
}

#define SPAN(k) \
    if (p1->k < p2->k) { pbox.min.k = p1->k; pbox.max.k = p2->k; } \
    else { pbox.min.k = p2->k; pbox.max.k = p1->k; }

#define OVERLAPS(a,b,k) ((a)->max.k >= (b)->min.k && (a)->min.k <= (b)->max.k)

int hit_vec_bbox_ugly(Point3D *p1, Point3D *p2, BoundBox *box)
{
    BoundBox pbox;
    int xhit, yhit, zhit;
    SPAN(x);
    SPAN(y);
    SPAN(z);
    xhit = OVERLAPS(&pbox, box, x);
    yhit = OVERLAPS(&pbox, box, y);
    zhit = OVERLAPS(&pbox, box, z);
    return xhit && yhit && zhit;
}

#define EXPANDED_HIT(k) (box->min.k - radius->k <= pbox.max.k && \
                         box->max.k + radius->k >= pbox.min.k)

int hit_vec_bbox_bbox_ugly(Point3D *p1, Point3D *p2, BoundBox *box, Point3D *radius)
{
    BoundBox pbox;
    int xhit, yhit, zhit;
    SPAN(x);
    SPAN(y);
    SPAN(z);
    xhit = EXPANDED_HIT(x);
    yhit = EXPANDED_HIT(y);
    zhit = EXPANDED_HIT(z);
    return xhit && yhit && zhit;
}

int hit_bbox_bbox(BoundBox *a, BoundBox *b)
{
    int xhit, yhit, zhit;
    xhit = OVERLAPS(a, b, x);
    yhit = OVERLAPS(a, b, y);
    zhit = OVERLAPS(a, b, z);
    return xhit && yhit && zhit;
}

extern alien_data *free_alien;

void free_enemy_clone(badguy *enemy);
void put_free_alien(alien_data *a);
void debug_error(const char *);

void free_all_debris(void)
{
    badguy **link = &damp_loc.debris_list, *enemy;
    while (*link) {
        enemy = *link;
        *link = enemy->debris;
        free_enemy_clone(enemy);
    }
}

void clear_dead_aliens(arena_struct *arena)
{
    alien_data *a, *next;
    badguy **link, *enemy;
    if (arena == damp_loc.arena) {
        link = &damp_loc.debris_list;
        while (*link) {
            enemy = *link;
            if (--enemy->epad == 0) { /* Debris clones count down this field before release. */
                *link = enemy->debris;
                free_enemy_clone(enemy);
            } else {
                link = &(*link)->debris;
            }
        }
    }
    for (a = arena->alive_alien; a; a = next) {
        next = a->next;
        if (!ALIEN_KIND(a).alive) put_free_alien(a);
    }
}

void put_free_alien(alien_data *a)
{
    alien_data **chase = &a->arena->alive_alien;
    while (*chase) {
        if (a == *chase) break;
        chase = &(*chase)->next;
    }
    if (!*chase) {
        debug_error("Cannot delete alien from chain because its not in it!!");
        GAME_STATE.quit_game = 1;
        return;
    }
    *chase = a->next;
    memset(a, 0, sizeof(*a));
    a->next = free_alien;
    free_alien = a;
}

extern int num_arenas;
#include "level_data.h"
extern badguy enemies[];
extern char diagnostic_buffer[];
void destroy_alien_quiet(alien_data *alien);
alien_data *get_free_alien(arena_struct *arena)
{
    alien_data *a;
    int i, en;
    arena_struct *room;
    badguy *enemy;
    if (!free_alien) {
        for (i = 0, room = arena_list; i < num_arenas; ++i, ++room) {
            if (room != damp_loc.arena && room != damp_loc.arenashow) {
                for (a = room->alive_alien; a; a = a->next) {
                    en = ALIEN_KIND(a).atype;
                    if (en && en != 0xffff) {
                        enemy = &enemies[en];
                        if (strmatch(enemy->ename, "XG") || strmatch(enemy->ename, "XF")) {
                            if (!a->death_command && !(a->flags & 32) && a->hitpts < INDESTRUCTIBLE_HP) {
                                destroy_alien_quiet(a);
                                put_free_alien(a);
                                goto allocate;
                            }
                        } else if (strmatch(enemy->ename, "BOLT") || strmatch(enemy->ename, "BIGBOLT")) {
                            destroy_alien_quiet(a);
                            put_free_alien(a);
                            goto allocate;
                        }
                    }
                }
            }
        }
        sprintf(diagnostic_buffer, "No Aliens available!");
        debug_error(diagnostic_buffer);
        return NULL;
    }
allocate:
    a = free_alien;
    free_alien = a->next;
    memset(a, 0, sizeof(*a));
    a->next = arena->alive_alien;
    ALIEN_KIND(a).alive = 1;
    a->arena = arena;
    arena->alive_alien = a;
    return a;
}

Triangle *cyl_bsp_coll(Point3D *, Point3D *, Point3D *, Point3D *, int,
                       BspNode *, Triangle *, Point3D *, float, Plane3D **,
                       void (*)(Plane3D *, Triangle *, Point3D *, int));
int BSP_RegisterHit(arena_struct *arena, Triangle *tri, int damage, int hitkind, int hittype, Point3D *hitpos, Point3D *pos, Point3D *lastpos);

#define LIMITS(a) (*(BoundBox *)(a)->limits)
#define CLAMP_POS(a,p) do { \
    if (LIMITS(a).max.x - LIMITS(a).min.x > 0) { \
        if ((p).x < LIMITS(a).min.x) (p).x = LIMITS(a).min.x; \
        if ((p).y < LIMITS(a).min.y) (p).y = LIMITS(a).min.y; \
        if ((p).z < LIMITS(a).min.z) (p).z = LIMITS(a).min.z; \
        if ((p).x > LIMITS(a).max.x) (p).x = LIMITS(a).max.x; \
        if ((p).y > LIMITS(a).max.y) (p).y = LIMITS(a).max.y; \
        if ((p).z > LIMITS(a).max.z) (p).z = LIMITS(a).max.z; \
    } \
} while (0)

Triangle *tpush_alien(alien_data *a, float dx, float dy, float dz, Point3D *coll,
                      float threshold, Plane3D **plane)
{
    Point3D cyl[2], end, start, hit;
    arena_struct *room, *other;
    Triangle *face = NULL;

    if (dx*dx + dy*dy + dz*dz == 0) return NULL;
    if (a->flags & 4) {
        start = MOTION(a).pos;
        room = a->arena;
        if (!coll) {
            CYLINDER(a, cyl);
            if ((double)dz == 0.0) cyl[1].z = cyl[0].z + 0.5;
            else cyl[1].z = cyl[0].z + 0.05;
            coll = cyl;
        }
        start.x += coll[1].x;
        start.y += coll[1].y;
        start.z += coll[1].z;
        end.x = start.x + dx;
        end.y = start.y + dy;
        end.z = start.z + dz;
        CLAMP_POS(a, end);
        face = cyl_bsp_coll(&start, &end, coll, &hit, 2, room->nodes, room->tris,
                            room->verts, threshold, plane, NULL);
        if ((a->flags & 0x80000) && !face) {
            end = hit;
            other = room == damp_loc.arena ? damp_loc.arenashow : damp_loc.arena;
            if (other && !damp_loc.mat_loading) {
                face = cyl_bsp_coll(&start, &end, coll, &hit, 2, other->nodes, other->tris,
                                    other->verts, threshold, plane, NULL);
                if (face) a->newarena = other;
            }
        }
        MOTION(a).pos.x += hit.x - start.x;
        MOTION(a).pos.y += hit.y - start.y;
        MOTION(a).pos.z += hit.z - start.z;
    } else {
        MOTION(a).pos.x += dx;
        MOTION(a).pos.y += dy;
        MOTION(a).pos.z += dz;
        CLAMP_POS(a, MOTION(a).pos);
    }
    /* A hit in the neighboring arena still reaches BSP_RegisterHit with the original room. */
    if (face) BSP_RegisterHit(room, face, 0, 16, -10, &hit, &MOTION(a).pos, &start);
    return face;
}

float asin_deg(float);
void matmult3x3(float *, float *, float *);
void make_rform_deg_xy(float angx, float angy, float *mat);
void troll_alien(alien_data *a)
{
    float radius, dy, dist, dx, inv, xang, yang, degrees;
    float result[9], rotation[9];
    float *matrix;

    dx = MOTION(a).pos.x - CONTACT(a).lastpos.x;
    dy = MOTION(a).pos.y - CONTACT(a).lastpos.y;
    dist = sqrt(dx * dx + dy * dy);
    if (dist <= 0) return;
    inv = 1.f / dist;
    xang = asin_deg(dy * inv);
    yang = asin_deg(dx * inv);
    radius = a->rotation_radius;
    if (radius <= 0) radius = 1;
    degrees = dist / (radius * 6.28318530717958) * 360.;
    xang = xang * (1.f / 90.f) * degrees;
    yang = yang * (1.f / 90.f) * degrees;
    make_rform_deg_xy(-xang, yang, rotation);
    matrix = a->rotation;
    matmult3x3(rotation, matrix, result);
    memcpy(matrix, result, sizeof(result));
}
int alien_wall_ad(alien_data *a, float ang, float dist)
{
    float s, c;
    Point3D end, hit, start;
    start = MOTION(a).pos;
    if (a->flags & 2) start.z += 4.f;
    end = start;
    sincosd(MOTION(a).vpn + ang, &s, &c);
    end.x += c * dist;
    end.y += s * dist;
    if (TRACE(intersect_bsp, a->arena, &start, &end, &hit)) return 1;
    return 0;
}

BspNode *alien_floor_blu(alien_data *a, float back, float left, float up)
{
    Point3D start, end, hit;
    float s, c;
    sincosd(MOTION(a).vpn, &s, &c);
    start.x = MOTION(a).pos.x - back*c - left*s;
    start.y = MOTION(a).pos.y - left*c - back*s;
    start.z = MOTION(a).pos.z + 3.f;
    end = start;
    if (up == 0) end.z -= 6.f;
    else end.z += up - 3.f;
    return TRACE(intersect_floor_bsp, a->arena, &start, &end, &hit);
}

int damp_visible_loc(Point3D *pos, float maxdist)
{
    Point3D hit, eye;
    arena_struct *room;
    if (DISTANCE(&damp_loc.pos, pos) > maxdist) return 0;
    eye = damp_loc.pos;
    eye.z += 5.f;
    room = damp_loc.arena;
    if (TRACE(intersect_bsp, room, &eye, pos, &hit)) return 0;
    room = damp_loc.arenashow;
    if (room && !damp_loc.mat_loading && TRACE(intersect_bsp, room, &eye, pos, &hit)) return 0;
    return 1;
}
int damp_visible(alien_data *a, float maxdist, float maxang)
{
    float dist, dx, dy, avpn, dvpn, diff, limit;
    Point3D hit, target, eye;
    arena_struct *room;

    dist = DISTANCE(&damp_loc.pos, &MOTION(a).pos);
    if (dist > maxdist) return 0;
    dx = damp_loc.pos.x - MOTION(a).pos.x;
    dy = damp_loc.pos.y - MOTION(a).pos.y;
    dvpn = atand2pos(dy, dx);
    avpn = MOTION(a).vpn;
    diff = fabs(avpn - dvpn);
    while (diff >= 360.f) diff -= 360.f;
    limit = (maxang - 90.f) / maxdist * dist + 90.f;
    if (diff > limit && diff < 360.f - limit) return 0;
    eye = damp_loc.pos;
    eye.z += 5.f;
    target = MOTION(a).pos;
    target.z += 10.f - MOTION(a).flooroff;
    room = damp_loc.arena;
    if (TRACE(intersect_bsp, room, &eye, &target, &hit)) return 0;
    room = damp_loc.arenashow;
    if (room && !damp_loc.mat_loading && TRACE(intersect_bsp, room, &eye, &target, &hit)) return 0;
    return 1;
}

int alien_visible(alien_data *a, float mindist, float maxdist, float maxang)
{
    float dist, dx, dy, avpn, dvpn, diff, limit;
    Point3D hit, target, eye;
    arena_struct *room;

    dist = DISTANCE(&damp_loc.pos, &MOTION(a).pos);
    if (dist < mindist || dist > maxdist) return 0;
    dx = MOTION(a).pos.x - damp_loc.pos.x;
    dy = MOTION(a).pos.y - damp_loc.pos.y;
    avpn = atand2pos(dy, dx);
    dvpn = damp_loc.vpn;
    diff = fabs(dvpn - avpn);
    while (diff < 0) diff += 360.f;
    while (diff >= 360.f) diff -= 360.f;
    limit = (maxang - 90.f) / maxdist * dist + 90.f;
    if (diff > limit && diff < 360.f - limit) return 0;
    eye = damp_loc.pos;
    eye.z += 5.f;
    target = MOTION(a).pos;
    target.z += 2.f;
    room = damp_loc.arena;
    if (TRACE(intersect_bsp, room, &eye, &target, &hit)) return 0;
    room = damp_loc.arenashow;
    if (room && !damp_loc.mat_loading && TRACE(intersect_bsp, room, &eye, &target, &hit)) return 0;
    return 1;
}

void alien_object_center(alien_data *a, char *name, Point3D *cen)
{
    Object *obj;
    Point3D centre;
    int i;
    *cen = MOTION(a).pos;
    obj = ALIEN_FindPart(a, name);
    if (obj) {
        /* The original seeds the sum with vertex zero and includes it again in the loop. */
        centre.x = obj->verts[0].x;
        centre.y = obj->verts[0].y;
        centre.z = obj->verts[0].z;
        for (i = 0; i < obj->nverts; ++i) {
            centre.x += obj->verts[i].x;
            centre.y += obj->verts[i].y;
            centre.z += obj->verts[i].z;
        }
        centre.x /= obj->nverts;
        centre.y /= obj->nverts;
        centre.z /= obj->nverts;
        transformPoint(TRANSFORM(a).rmat, &centre, cen);
    }
}

float TurnToAngle(float goal, float vpn, float speed)
{
    float diff = goal - vpn;
    float result = vpn;
    if (diff < (float)-180.) {
        result += speed;
        if (result >= 360.f) {
            result -= 360.f;
            if (result > goal) result = goal;
        }
    } else if (diff < 0) {
        result -= speed;
        if (result < goal) result = goal;
    } else if (diff < 180.f) {
        result += speed;
        if (result > goal) result = goal;
    } else {
        result -= speed;
        if (result < 0) {
            result += 360.f;
            if (result < goal) result = goal;
        }
    }
    return result;
}

void find_jump_set(int type, alien_data *a)
{
    arena_struct *room;
    Hotspot *h;
    Point3D pt;
    int n, closest, weight, sum, pick;
    float best, dist, dplayer;

    if (type == 1) {
        closest = 0;
        room = a->arena;
        n = room->nhot;
        best = 999999;
        for (h = room->hotlist; n > 0; --n, ++h) {
            if (h->type != 8) continue;
            HOT_POS(pt, h);
            dist = DISTANCE(&pt, &MOTION(a).pos);
            if (dist < best) {
                best = dist;
                closest = h->info;
            }
        }
    }
    room = a->arena;
    sum = 0;
    for (n = room->nhot, h = room->hotlist; n > 0; --n, ++h) {
        if (h->type != 8) continue;
        HOT_POS(pt, h);
        dist = DISTANCE2(&pt, &MOTION(a).pos);
        if (type == 1) {
            if (h->info == closest || abs(h->info - closest) > 3) {
                h->info2 = 0;
                continue;
            }
        } else if (dist < 50.f || dist > 500.f) {
            h->info2 = 0;
            continue;
        }
        weight = 500.f - dist;
        dplayer = DISTANCE2(&pt, &damp_loc.pos);
        if (dplayer < 200.f) weight += 200.f - dplayer;
        if (DISTANCE2(&MOTION(a).pos, &damp_loc.pos) < dist && dplayer > dist) weight += 250;
        weight -= fabs(pt.z - MOTION(a).pos.z) * 0.5;
        if (weight <= 0) weight = 1;
        h->info2 = weight;
        sum += weight;
    }
    if (!sum) {
        MOVE_MODE(a) = 0;
        return;
    }
    pick = rndint(sum);
    for (n = room->nhot, h = room->hotlist; n > 0; --n, ++h) {
        if (h->type != 8) continue;
        pick -= h->info2;
        if (pick < 0) break;
    }
    if (n <= 0) {
        MOVE_MODE(a) = 0;
        return;
    }
    MOVE_MODE(a) = 0xdd;
    HOT_POS(DEST(a), h);
    RESET_MOVE(a);
}
/* 00460d24 */
void find_jump_turngo(alien_data *a, float rate)
{
    float dx, vpn, g, v0, height, tmp, t, dy, dist, vxy, inv_dist;

    vpn = atand2pos(DEST(a).y - MOTION(a).pos.y, DEST(a).x - MOTION(a).pos.x);
    MOTION(a).vpn = TurnToAngle(vpn, MOTION(a).vpn, rate * g_timing.g_frame_dt);
    if (MOTION(a).vpn != vpn) return;
    MOVE_MODE(a) = 0xe5;
    RESET_MOVE(a);
    if (MOTION(a).pos.z > DEST(a).z) {
        height = MOTION(a).pos.z + 10.f;
        tmp = DEST(a).z + 30.f;
        if (height < tmp) height = tmp;
    } else {
        height = DEST(a).z + 10.f;
        tmp = MOTION(a).pos.z + 30.f;
        if (height < tmp) height = tmp;
    }
    g = MOTION(a).ginertia;
    v0 = sqrt((height - MOTION(a).pos.z) * 2.f * g);
    tmp = (MOTION(a).pos.z - DEST(a).z) * (2.f * g) + v0 * v0;
    if (tmp < 0) tmp = 0;
    tmp = sqrt(tmp);
    t = (v0 + tmp) / g;
    a->duration = t;
    dx = DEST(a).x - MOTION(a).pos.x;
    dy = DEST(a).y - MOTION(a).pos.y;
    dist = sqrt(dx*dx + dy*dy);
    vxy = (dist + MOTION(a).ainertia * 0.5 * t * t) / t;
    dx = vxy * dx;
    inv_dist = 1.f / dist;
    MOTION(a).vel.x = dx * inv_dist;
    MOTION(a).vel.y = vxy * dy * inv_dist;
    MOTION(a).vel.z = v0;
    a->elapsed = 0;
}
void alien_target_place(alien_data *a, float xmin, float xmax, float y)
{
    float x, width;
    int pct = rndint(100);
    alien_data *b;
    if (pct < 25 || damp_loc.pos.x < xmin || damp_loc.pos.x > xmax || damp_loc.pos.y > y)
        x = xmin + rndint(10000) * (xmax - xmin) * 0.0001f;
    else if (pct < 50)
        x = damp_loc.pos.x;
    else
        x = damp_loc.pos.x + (damp_loc.pos.x - damp_loc.lastloc.x) / g_timing.g_frame_dt * 2.673333333333334;
    width = xmax - xmin;
    do {
        if (x < xmin) x += width;
        for (b = a->arena->alive_alien; b; b = b->next) {
            if (!ALIEN_KIND(b).alive || a == b) continue;
            if (MOTION(a).pos.y == MOTION(b).pos.y &&
                fabs(x - MOTION(b).pos.x) < 11.5) {
                x = MOTION(b).pos.x - 12.f;
                break;
            }
        }
    } while (b);
    MOTION(a).pos.x = x;
}

int alien_target_fire(alien_data *a, float y, float z)
{
    alien_data *b;
    float vpn, dvpn, vpns[4], rate;
    int count, index, ok;
    rate = (damp_loc.pos.x - damp_loc.lastloc.x) / g_timing.g_frame_dt;
    dvpn = atand2pos(damp_loc.pos.y - MOTION(a).pos.y,
                     damp_loc.pos.x + rate * 1.673333333333333 - MOTION(a).pos.x);
    dvpn += rndint(500) * 0.001 - 0.25;
    ok = fabs(dvpn - 270.f) <= 3.;
    if (ok && rndint(70) < (int)fabs(rate) + 10) {
        MOTION(a).vpn = dvpn;
        return 1;
    }
    count = 0;
    for (b = a->arena->alive_alien; b; b = b->next) {
        if (!ALIEN_KIND(b).alive || fabs(MOTION(b).pos.y - y) > 2. ||
            fabs(MOTION(b).pos.z - z) > 3.) continue;
        vpn = atand2pos(MOTION(b).pos.y - MOTION(a).pos.y,
                        MOTION(b).pos.x - MOTION(a).pos.x);
        if (fabs(vpn - 270.f) <= 3.) {
            vpns[count++] = vpn;
            if (count >= 4) break;
        }
    }
    if (count > 0) {
        index = count == 1 ? 0 : rndint(count);
        dvpn = vpns[index];
        MOTION(a).vpn = dvpn;
        return 1;
    }
    if (ok) {
        MOTION(a).vpn = dvpn;
        return 1;
    }
    MOTION(a).vpn = 270;
    return rndint(100) > 70;
}

#define BOX_SCALE(a) (*(float *)(a)->lines)

void bounce_alien(alien_data *a)
{
    BoundBox own, other;
    alien_data *b;
    float angle;
    own = CONTACT(a).bbox;
    scale_bbox(BOX_SCALE(a), &own);
    for (b = a->arena->alive_alien; b; b = b->next) {
        if (!ALIEN_KIND(b).alive || b == a || (b->flags & 0x30) || !b->hitpts) continue;
        other = CONTACT(b).bbox;
        scale_bbox(BOX_SCALE(b), &other);
        if (!hit_bbox_bbox(&own, &other)) continue;
        angle = atand2pos(MOTION(b).pos.y - MOTION(a).pos.y,
                          MOTION(b).pos.x - MOTION(a).pos.x) + 180.f;
        if (angle >= 360.f) angle -= 360.f;
        MOTION(a).vpn = MOTION(a).vpn * 0.75 + angle * 0.25;
        return;
    }
}

void angle_to_me_alien(alien_data *a, int opt, float hgt)
{
    float xy, pitch, z;
    if (damp_loc.sniper) return;
    VIEW.vpn_zang_changed = 1;
    xy = atand2pos(MOTION(a).pos.y - damp_loc.pos.y, MOTION(a).pos.x - damp_loc.pos.x);
    xy = damp_loc.vpn - xy;
    if (xy >= 360.f) xy = xy - (int)(xy * (1.f / 360.f)) * 360.;
    else if (xy < 0) xy = xy + (int)((360.f - xy) * (1.f / 360.f)) * 360.;
    if (xy > 180.f) xy = 360.f - xy;
    /* Only modes 0 and 1 set the height. The original callers must supply one of them. */
    if (!opt) z = MOTION(a).pos.z * 0.3 + CONTACT(a).bbox.max.z * 0.7;
    else if (opt == 1) z = hgt * MOTION(a).scale + MOTION(a).pos.z;
    if (xy > 90.f || z < damp_loc.pos.z)
        pitch = damp_loc.arena->normalzang;
    else {
        pitch = -atand2pos(z - damp_loc.pos.z, DISTANCE2(&damp_loc.pos, &MOTION(a).pos));
        pitch = (120.f - xy) * (1.f / 120.f) * pitch;
        if (pitch > damp_loc.arena->normalzang) pitch = damp_loc.arena->normalzang;
        if (pitch < (float)-30.) pitch = (float)-30.;
    }
    VIEW.vpn_zang = VIEW.vpn_zang * 0.85 + pitch * 0.15;
}

#define BUDDY_MATCH(b,a,name) ((b) != (a) && (b)->model && strmatch((b)->model->ename, name))
void alien_get_buddy(int option, char *name, alien_data *a)
{
    alien_data *b;
    int count;
    float dist, best;

    a->buddy = NULL;
    if (option == 0) {
        count = 0;
        for (b = a->arena->alive_alien; b; b = b->next)
            if (BUDDY_MATCH(b, a, name)) ++count;
        if (!count) return;
        count = rndint(count) + 1;
        for (b = a->arena->alive_alien; b; b = b->next)
            if (BUDDY_MATCH(b, a, name) && !--count) break;
        if (b) a->buddy = b;
    } else if (option == 1) {
        best = 999999;
        for (b = a->arena->alive_alien; b; b = b->next) {
            if (!BUDDY_MATCH(b, a, name)) continue;
            dist = DISTANCE(&MOTION(a).pos, &MOTION(b).pos);
            if (dist < best) {
                a->buddy = b;
                best = dist;
            }
        }
    } else if (option == 2) {
        Point3D start, end, hit;
        best = 200;
        for (b = a->arena->alive_alien; b; b = b->next) {
            if (b == a || !b->model || !(b->flags & 0x1000) ||
                !strmatch(b->model->ename, name)) continue;
            if (MOTION(b).pos.z - MOTION(a).pos.z > 9.f) continue;
            dist = DISTANCE(&MOTION(a).pos, &MOTION(b).pos);
            if (dist >= best) continue;
            start = MOTION(a).pos;
            start.z += 20.f;
            end = MOTION(b).pos;
            end.z += 2.f;
            if (TRACE(intersect_bsp, a->arena, &start, &end, &hit)) continue;
            a->buddy = b;
            best = dist;
        }
    }
}
