/* Based on PS1 endlev, arena_struct and endpoly records. PC coordinates are floats. */
#include <stdlib.h>
#include "traverse.h"
#include "mdkmem.h"
#include "player.h"

#include "menu.h"
#include "video.h"
#include "3d_snd2.h"
/* Mac spellings with the established PC linkage names. */
#define ENDPOLY_Check4Split splitPoly
#pragma pack(1)
typedef struct BspNode {
    float a, b, c, d;
    short negidx, posidx;
    unsigned short samecnt;
    short sameidx;
    unsigned short oppcnt;
    short oppidx;
    void *pospvs, *negpvs, *front, *rear;
} BspNode;















extern struct { int cursorX, cursorY; } cursor;



typedef struct endpolyrec {
    struct endpolyrec *next;
    Triangle *mytri;
    arena_struct *arena;
    float z;
} EndPolyRec;

typedef struct bsp_object {
    struct bsp_object *next;
    void (*func)(struct bsp_object *);
    float avgz;
    int flags;
} BspObject;

typedef struct endpoly {
    BspObject BspObj;
    struct endpoly *next;
    Triangle me;
    Point3D vertices[4];
    arena_struct *arena;
    int (*fn)(struct endpoly *);
    float angvel, vel[3];
    float *tumble;
} EndPoly;

typedef struct endlev {
    unsigned char *ReservedMem;
    EndPolyRec *FreePolyRec;
    EndPoly *FreePoly;
    EndPolyRec SortedPolyRecs;
    EndPoly EndPolys;
    int finished, ntri, maxendpolys, nFreePolys;
    Point3D cpos;
    float maxarea, maxmovedht, angvel_accel, z_accel;
    unsigned char startlut[768], lut[768];
    int fadetowhite;
} ENDLEV;
#pragma pack()
extern ENDLEV endlev;
float tumbleMatrices[8][12];
extern arena_struct *damp_arena, *damp_arenashow, *draw_arena_current;
extern int damp_arenashowon, damp_mat_loading;
extern int town_flags, damp_firing;
extern char *levelSound;
extern float camera_shake;



extern void damp_chaingunsound(int), traverse_free_all_aliens(int);



extern void transformPoint(float *, const Point3D *, Point3D *);
extern void BSP_PutObjectAtNode(BspObject *, void **, int);
extern void project_point(float *, Point3D *, Point3D2D *);
extern void draw_tri(Point3D2D *, Point3D2D *, Point3D2D *,
                                TexUV *, TexUV *, TexUV *, int);
extern float viewMatrix[12];


extern int white_flash;
extern float movement_or_cursor, pitch_adjust, damp_vpn;
extern float verticalSpeed, viewAngle;
extern Damp damp_loc;
#include "control_data.h"
void ENDLEV_SortPolyIn(arena_struct *);
void ENDLEV_ActivatePolygon(EndPolyRec *);
void ENDLEV_DrawPoly(BspObject *);
int ENDPOLY_Check4Split(EndPoly *), delayPoly(EndPoly *), ENDPOLY_Rise(EndPoly *);
void ENDPOLY_GetAvgPnt(EndPoly *), ENDPOLY_RotateMe(EndPoly *), tumblePoly(EndPoly *, float *);
#define RANDOM_ANGLE ((rand() - 16834) * (28.0 / 32768.0))
#define USE_SECOND (damp_arenashow && !damp_mat_loading && damp_arenashowon)
void ENDLEV_Init(Point3D *cpos)
{
    int i, maxpolys;
    if (player.health <= 0)
        player.health = 1;
    level_over = 1;
    town_flags = damp_varflags;
    endlev.SortedPolyRecs.next = NULL;
    endlev.EndPolys.next = NULL;
    endlev.angvel_accel = 0.15;
    endlev.z_accel = 0.025;
    for (i = 0; i < 8; i++)
        make_xform_deg(RANDOM_ANGLE, RANDOM_ANGLE, RANDOM_ANGLE, 1, 0, 0, 0, tumbleMatrices[i]);
    endlev.ntri = damp_arena->ntris;
    if (USE_SECOND)
        endlev.ntri += damp_arenashow->ntris;
    maxpolys = 4 * endlev.ntri;
    endlev.maxendpolys = maxpolys;
    endlev.maxmovedht = 500;
    endlev.maxarea = 100000;
    endlev.cpos = *cpos;
    SOUND_SpotEffectDup(SOUND_Lookup(levelSound));
    SOUND_SpotEffectDup(SOUND_Lookup("TORNADO"));
    if (damp_firing) {
        damp_firing = 0;
        damp_chaingunsound(0);
    }
    traverse_free_all_aliens(0);
    endlev.ReservedMem = NULL;
    while (!endlev.ReservedMem && endlev.maxendpolys > 0) {
        endlev.ReservedMem = MemAllocMsg(endlev.maxendpolys * sizeof(EndPoly) + endlev.ntri * sizeof(EndPolyRec), "END_LEVEL", SOURCE, __LINE__);
        if (!endlev.ReservedMem)
            endlev.maxendpolys -= endlev.ntri;
    }
    if (endlev.ReservedMem) {
        int nrecords;
        endlev.FreePolyRec = (EndPolyRec *)endlev.ReservedMem;
        endlev.SortedPolyRecs.next = NULL;
        nrecords = endlev.ntri;
        endlev.FreePoly = (EndPoly *)(endlev.FreePolyRec + nrecords);
        for (i = 0; i < endlev.maxendpolys - 1; i++)
            endlev.FreePoly[i].next = &endlev.FreePoly[i + 1];
        endlev.EndPolys.next = NULL;
        endlev.FreePoly[endlev.maxendpolys - 1].next = NULL;
        endlev.nFreePolys = endlev.maxendpolys;
        ENDLEV_SortPolyIn(damp_arena);
        if (USE_SECOND)
            ENDLEV_SortPolyIn(damp_arenashow);
    }
}








void ENDLEV_finit(void)
{
    if (endlev.ReservedMem)
        mem_free(endlev.ReservedMem, SOURCE, __LINE__);
    endlev.ReservedMem = NULL;
    endlev.EndPolys.next = NULL;
}

void ENDLEV_SortPolyIn(arena_struct *arena)
{
    int i;
    Point3D *v;
    Triangle *tri;
    EndPolyRec *p, *prev;
    tri = arena->tris;
    v = arena->verts;

    for (i = 0; i < arena->ntris; i++, tri++) {
        if (tri->extra.flags & 0x10)
            continue;
        p = endlev.FreePolyRec++;
        p->mytri = tri;
        p->arena = arena;
        p->z = v[tri->t1].z;
        if (v[tri->t2].z > p->z)
            p->z = v[tri->t2].z;
        if (v[tri->t3].z > p->z)
            p->z = v[tri->t3].z;
        prev = &endlev.SortedPolyRecs;
        while (prev->next && p->z < prev->next->z)
            prev = prev->next;
        p->next = prev->next;
        prev->next = p;
    }
}

void ENDLEV_Run(void)
{
    int count;
    EndPolyRec *rec;
    EndPoly *prev, *p;
    if (player.health <= 0)
        player.health = 1;
    if (!level_over)
        return;
    if (camera_shake < 5.0)
        camera_shake += g_timing.g_frame_dt_ticks;
    if (!endlev.ReservedMem)
        return;
    if (endlev.nFreePolys && endlev.SortedPolyRecs.next) {
        count = rand() & 7;
        while (count-- && endlev.nFreePolys && endlev.SortedPolyRecs.next) {
            rec = endlev.SortedPolyRecs.next;
            endlev.SortedPolyRecs.next = rec->next;
            ENDLEV_ActivatePolygon(rec);
        }
    }
    prev = &endlev.EndPolys;
    while (prev->next) {
        p = prev->next;
        if (p->fn(p)) {
            prev->next = p->next;
            p->next = endlev.FreePoly;
            endlev.FreePoly = p;
            endlev.nFreePolys++;
        } else {
            prev = p;
        }
    }
}

void ENDLEV_ActivatePolygon(EndPolyRec *p)
{
    EndPoly *poly = endlev.FreePoly;
    endlev.FreePoly = poly->next;
    poly->next = endlev.EndPolys.next;
    endlev.EndPolys.next = poly;
    endlev.nFreePolys--;
    poly->vertices[0] = p->arena->verts[p->mytri->t1];
    poly->vertices[1] = p->arena->verts[p->mytri->t2];
    poly->vertices[2] = p->arena->verts[p->mytri->t3];
    ENDPOLY_GetAvgPnt(poly);
    poly->BspObj.func = ENDLEV_DrawPoly;
    poly->BspObj.flags = 1;
    poly->BspObj.avgz = poly->vertices[3].z;
    poly->me = *p->mytri;
    poly->arena = p->arena;
    poly->me.t1 = 0;
    poly->me.t2 = 1;
    poly->me.t3 = 2;
    p->mytri->extra.flags |= 0x30;
    poly->angvel = 0;
    poly->fn = ENDPOLY_Check4Split;
}

#define LENGTH_SQ(v) ((v).x*(v).x + (v).y*(v).y + (v).z*(v).z)
int ENDPOLY_Check4Split(EndPoly *p)
{
    Point3D a, b, d;
    TexUV uv;
    float bc, ab, ac;
    Point3D *first, *second;
    TexUV *t1, *t2;
    EndPoly *child;

    a.x = p->vertices[0].x - p->vertices[1].x;
    a.y = p->vertices[0].y - p->vertices[1].y;
    a.z = p->vertices[0].z - p->vertices[1].z;
    b.x = p->vertices[2].x - p->vertices[1].x;
    b.y = p->vertices[2].y - p->vertices[1].y;
    b.z = p->vertices[2].z - p->vertices[1].z;
    d.x = a.y * b.z - a.z * b.y;
    d.y = a.z * b.x - a.x * b.z;
    d.z = a.x * b.y - a.y * b.x;
    if (LENGTH_SQ(d) <= endlev.maxarea) {
        if (rand() & 3)
            p->tumble = tumbleMatrices[rand() & 7];
        else
            p->tumble = NULL;
        p->fn = delayPoly;
        p->angvel = rand() * 0.0002;
    } else {
        if (endlev.nFreePolys < 1)
            return 0;
        d.x = p->vertices[2].x - p->vertices[0].x;
        d.y = p->vertices[2].y - p->vertices[0].y;
        d.z = p->vertices[2].z - p->vertices[0].z;
        ac = LENGTH_SQ(d);
        ab = LENGTH_SQ(a);
        bc = LENGTH_SQ(b);
        if (bc > ab && bc > ac) {
            first = &p->vertices[1];
            second = &p->vertices[2];
            t1 = &p->me.tx2;
            t2 = &p->me.tx3;
        } else if (ab > bc && ab > ac) {
            first = &p->vertices[0];
            second = &p->vertices[1];
            t1 = &p->me.tx1;
            t2 = &p->me.tx2;
        } else {
            first = &p->vertices[0];
            second = &p->vertices[2];
            t1 = &p->me.tx1;
            t2 = &p->me.tx3;
        }

        child = endlev.FreePoly;
        endlev.FreePoly = child->next;
        *child = *p;
        child->next = endlev.EndPolys.next;
        endlev.EndPolys.next = child;
        endlev.nFreePolys--;
        d.x = (first->x + second->x) * 0.5;
        d.y = (first->y + second->y) * 0.5;
        d.z = (first->z + second->z) * 0.5;
        uv.u = (t1->u + t2->u) * 0.5;
        uv.v = (t1->v + t2->v) * 0.5;
        *first = d;
        *t1 = uv;
        /* Same member offsets in the new polygon. */
        *(Point3D *)((unsigned)second + (unsigned)child - (unsigned)p) = d;
        *(TexUV *)((unsigned)t2 + (unsigned)child - (unsigned)p) = uv;
        ENDPOLY_GetAvgPnt(p);
        ENDPOLY_GetAvgPnt(child);
    }
    return 0;
}
int delayPoly(EndPoly *p)
{
    p->angvel -= g_timing.g_frame_dt_ticks;
    if (p->angvel < 0.0) {
        p->angvel = 0;
        p->vel[2] = 0;
        p->vel[0] = 0;
        p->fn = ENDPOLY_Rise;
    }
    return 0;
}

int ENDPOLY_Rise(EndPoly *p)
{
    p->vel[2] += endlev.z_accel * g_timing.g_frame_dt_ticks;
    p->vel[0] += p->vel[2] * g_timing.g_frame_dt_ticks;
    p->vertices[0].z += p->vel[2] * g_timing.g_frame_dt_ticks;
    p->vertices[1].z += p->vel[2] * g_timing.g_frame_dt_ticks;
    p->vertices[2].z += p->vel[2] * g_timing.g_frame_dt_ticks;
    if (p->vel[0] > endlev.maxmovedht)
        return 1;
    if (p->angvel < 2.5)
        p->angvel += endlev.angvel_accel * g_timing.g_frame_dt_ticks;
    ENDPOLY_RotateMe(p);
    ENDPOLY_GetAvgPnt(p);
    if (p->tumble)
        tumblePoly(p, p->tumble);
    return 0;
}

void ENDPOLY_GetAvgPnt(EndPoly *p)
{
    p->vertices[3].x = (p->vertices[0].x + p->vertices[1].x + p->vertices[2].x) * 0.3333333333;
    p->vertices[3].y = (p->vertices[0].y + p->vertices[1].y + p->vertices[2].y) * 0.3333333333;
    p->BspObj.avgz = p->vertices[3].z = (p->vertices[0].z + p->vertices[1].z + p->vertices[2].z) * 0.3333333333;
}

void ENDPOLY_RotateMe(EndPoly *p)
{
    float s, c, x, y;
    int i;
    Point3D *v = p->vertices;
    sincosd(p->angvel, &s, &c);
    for (i = 0; i < 3; i++, v++) {
        x = v->x - endlev.cpos.x;
        y = v->y - endlev.cpos.y;
        v->x = endlev.cpos.x + x * c - y * s;
        v->y = endlev.cpos.y + y * c + x * s;
    }
}

void tumblePoly(EndPoly *p, float *mat)
{
    Point3D d;
    int i;
    mat[3] = p->vertices[3].x;
    mat[7] = p->vertices[3].y;
    mat[11] = p->vertices[3].z;
    for (i = 0; i < 3; i++) {
        d.x = p->vertices[i].x - p->vertices[3].x;
        d.y = p->vertices[i].y - p->vertices[3].y;
        d.z = p->vertices[i].z - p->vertices[3].z;
        transformPoint(mat, &d, &p->vertices[i]);
    }
}
/* UNRESOLVED: shared return and current arena binding */
void ENDLEV_PlacePolys(BspNode *node)
{
    EndPoly *p = &endlev.EndPolys;
    if (!level_over || !endlev.ReservedMem)
        return;
    while ((p = p->next) != NULL) {
        BspNode *n;
        int nodeid;
        if (p->arena != draw_arena_current)
            continue;
        n = node;
        nodeid = 0;
        while (n) {
            if (n->a*p->vertices[3].x + n->b*p->vertices[3].y
                    + n->c*p->vertices[3].z + n->d >= 0) {
                if (n->posidx < 0) {
                    BSP_PutObjectAtNode(&p->BspObj, &n->front, nodeid);
                    break;
                }
                nodeid = n->posidx;
                n = &node[nodeid];
            } else {
                if (n->negidx < 0) {
                    BSP_PutObjectAtNode(&p->BspObj, &n->rear, nodeid);
                    break;
                }
                nodeid = n->negidx;
                n = &node[nodeid];
            }
        }
    }
}

void ENDLEV_DrawPoly(BspObject *me)
{
    EndPoly *p = (EndPoly *)me;
    Point3D2D projected[3];
    int i;
    tri_is_floor = 0;
    for (i = 0; i < 3; i++)
        project_point(viewMatrix, &p->vertices[i], &projected[i]);
    draw_tri(projected, projected+1, projected+2,
                        &p->me.tx1, &p->me.tx2, &p->me.tx3, p->me.matindx);
}
void ENDLEV_HandleDamp(void)
{
    int i, flash;
    struct { int x, y; } target;
    float x, y, rise, s, accel, c;

    control_endlev();
    target.x = control.endlev_lr * 236 + 300;
    target.y = 270;
    if (control.endlev_ud > 0)
        target.y = control.endlev_ud * 106 + 270;
    else if (control.endlev_ud < 0)
        target.y = control.endlev_ud * 206 + 270;
    for (i = 0; i < g_timing.g_frame_ticks; i++) {
        cursor.cursorX = (7 * cursor.cursorX + target.x) >> 3;
        cursor.cursorY = (7 * cursor.cursorY + target.y) >> 3;
    }
    if (movement_or_cursor < 2.5)
        movement_or_cursor += endlev.angvel_accel * g_timing.g_frame_dt_ticks;
    accel = endlev.z_accel * g_timing.g_frame_dt_ticks;
    verticalSpeed += accel;
    rise = verticalSpeed * g_timing.g_frame_dt_ticks;
    damp_loc.pos.z += rise;
    endlev.maxmovedht += rise;
    if (verticalSpeed > 3.0) {
        verticalSpeed += accel * 2;
        if (pitch_adjust > (-60 - damp_arena->normalzang) * 0.5) {
            pitch_adjust -= g_timing.g_frame_dt * 22.5;
            if (pitch_adjust <= (-60 - damp_arena->normalzang) * 0.5) {
                endlev.fadetowhite = 0;
                read_palette(endlev.startlut);
                pitch_adjust = (-60 - damp_arena->normalzang) * 0.5;
            }
        } else {
            endlev.fadetowhite += g_timing.g_frame_ticks * 8;
            flash = endlev.fadetowhite;
            if (flash > 255)
                flash = 255;
            if (flash > white_flash)
                white_flash = flash;
            if (endlev.fadetowhite > 300)
                endlev.finished = 1;
        }
    }
    sincosd(movement_or_cursor, &s, &c);
    damp_vpn -= movement_or_cursor;
    viewAngle = 90 - damp_vpn;
    x = damp_loc.pos.x - endlev.cpos.x;
    y = damp_loc.pos.y - endlev.cpos.y;
    damp_loc.pos.x = endlev.cpos.x + x * c - y * s;
    damp_loc.pos.y = endlev.cpos.y + y * c + x * s;
}
