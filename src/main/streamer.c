/* Inferred path main/streamer.c from the TU map. No retail source path in this range. */
#include <string.h>

#include "traverse.h"
#include "materials.h"

#include "stream.h"
#include "xform3d.h"

#define SECTION_MASK 31

extern Object *ALIEN_FindPart(alien_data *me, char *name);
extern void draw_tri(Point3D2D *a, Point3D2D *b, Point3D2D *c, TexUV *uv_a, TexUV *uv_b, TexUV *uv_c, int material);
extern TexUV null_uv;
extern matdef *wmibtex;

extern STREAMER streamers[64];

/* Shared stream rendering storage. The material lies between state_scale
 * and timer. Its use in stream.c is certain, its grouping here inferred. */
matdef stream_light;

float trail_width[] = {1, 1.25f, 1.2f, 1.1f, 1.05f, 1};
TexUV edge_columns[] = {{.5f,32}, {15.5f,32}, {15.5f,47.5f}, {.5f,47.5f}};
TexUV trail_middle[] = {{.5f,16}, {15.5f,16}, {15.5f,32}, {.5f,32}};
TexUV trail_start[] = {{.5f,.5f}, {15.5f,.5f}, {15.5f,16}, {.5f,16}};

void STREAMER_InitStreamers(void)
{
    int i;
    memset(streamers, 0, sizeof(streamers));
    for (i = 0; i < 63; i++)
        streamers[i].next = &streamers[i+1];
    firstfreestreamer = streamers;
    streamers[63].next = NULL;
}

STREAMER *STREAMER_Free(STREAMER *me, STREAMER *head)
{
    if (head) {
        while (head->next) {
            if (me == head->next) {
                head->next = me->next;
                break;
            }
            head = head->next;
        }
    }
    me->next = firstfreestreamer;
    firstfreestreamer = me;
    return NULL;
}

STREAMER *STREAMER_GetStreamer(STREAMER *parent)
{
    STREAMER *me = firstfreestreamer;
    if (me) {
        firstfreestreamer = me->next;
        if (parent) {
            me->next = parent->next;
            parent->next = me;
        } else
            me->next = NULL;
    }
    return me;
}

void STREAMER_Init(STREAMER *me, alien_data *parent, int maxlength)
{
    me->alien = parent;
    me->mat = parent->rmat;
    me->length = 0;
    me->maxlength = maxlength;
    me->nparts = 0;
    me->writeindex = me->readindex = me->length;
}

void STREAMER_InitRaw(STREAMER *me, Object *obj, float *mat, int maxlength)
{
    me->alien = NULL;
    me->object = obj;
    me->mat = mat;
    me->length = 0;
    me->maxlength = maxlength;
    me->nparts = 0;
    me->writeindex = me->readindex = me->length;
}

#define AXIS(p, i) ((float *)(p))[i]
#define SQUARE(x) ((x)*(x))
#define LENGTH2(p) (SQUARE((p).x) + SQUARE((p).y) + SQUARE((p).z))

void STREAMER_AddSection(STREAMER *me, char *partname, int index)
{
    float min, max;
    int i;
    Point3D *p1, *p2;
    Object *part;

    if (me->nparts >= 2)
        return;
    if (me->alien) {
        if (!partname)
            part = me->alien->model->objlist;
        else {
            part = ALIEN_FindPart(me->alien, partname);
            if (!part) {
                debug_error(partname);
                return;
            }
        }
    } else
        part = me->object;

    min = max = AXIS(part->verts, index);
    p1 = p2 = part->verts;
    for (i = 1; i < part->nverts; i++) {
        if (AXIS(&part->verts[i], index) < min) {
            min = AXIS(&part->verts[i], index);
            p1 = &part->verts[i];
        } else if (AXIS(&part->verts[i], index) > max) {
            max = AXIS(&part->verts[i], index);
            p2 = &part->verts[i];
        }
    }
    if (!me->nparts) {
        me->p[0] = p1;
        me->p[1] = p2;
    } else {
        Point3D pd1, pd2;
        float d;
        pd1.x = p1->x - me->p[me->nparts]->x;
        pd1.y = p1->y - me->p[me->nparts]->y;
        pd1.z = p1->z - me->p[me->nparts]->z;
        pd2.x = p2->x - me->p[me->nparts]->x;
        pd2.y = p2->y - me->p[me->nparts]->y;
        pd2.z = p2->z - me->p[me->nparts]->z;
        d = LENGTH2(pd1) - LENGTH2(pd2);
        if (d > 0)
            me->p[me->nparts + 1] = p1;
        else
            me->p[me->nparts + 1] = p2;
    }
    ++me->nparts;
}


void STREAMER_Update(STREAMER *me)
{
    int i;
    if (!me->alien && !me->object)
        return;
    if (!me->nparts)
        return;

#define V(i) me->vertices[me->writeindex][i]
    for (i = 0; i <= me->nparts; i++)
        transformPoint(me->mat, me->p[i], &V(i));
    V(3) = V(0);
    for (i = 1; i <= me->nparts; i++) {
        V(3).x += V(i).x;
        V(3).y += V(i).y;
        V(3).z += V(i).z;
    }
    {
        float scale = 1.0 / (me->nparts + 1);
        V(3).x *= scale;
        V(3).y *= scale;
        V(3).z *= scale;
    }
    for (i = 0; i <= me->nparts; i++) {
        V(i).x -= V(3).x;
        V(i).y -= V(3).y;
        V(i).z -= V(3).z;
    }
#undef V
    me->writeindex = (me->writeindex + 1) & SECTION_MASK;
    if (me->length != me->maxlength)
        ++me->length;
    else
        me->readindex = (me->readindex + 1) & 31;
}

#define SECTION(j) me->vertices[rindex][j]
void STREAMER_Draw2(STREAMER *me, float *cammat)
{
    Point3D pt;
    int age, j, i;
    Point3D2D pnts[32][4];
    float z;
    int rindex, colour, row, part;

    rindex = me->readindex;
    if (me->length <= 1 || !me->nparts)
        return;
    for (i = 0; i < me->length; i++) {
        age = -(i + 1 - me->length);
        if (age < 6)
            z = trail_width[age];
        else
            /* This division runs only for older sections, beyond the first six age steps. */
            z = 1.0f - (float)(age - 6) / (me->maxlength - 6);
        for (j = 0; j <= me->nparts; j++) {
            pt.x = SECTION(j).x * z + SECTION(3).x;
            pt.y = SECTION(j).y * z + SECTION(3).y;
            pt.z = SECTION(j).z * z + SECTION(3).z;
            project_point(cammat, &pt, &pnts[i][j]);
        }
        rindex = (rindex + 1) & 31;
    }
    for (row = 1; row < me->length; row++) {
        if (row >= me->length - 8)
            colour = -1029 - (37 + row - me->length);
        else
            colour = -1054;
        for (part = 0; part < me->nparts; part++) {
            draw_tri(&pnts[row-1][part], &pnts[row-1][part+1], &pnts[row][part+1],
                                &null_uv, &null_uv, &null_uv, colour);
            draw_tri(&pnts[row-1][part], &pnts[row][part], &pnts[row][part+1],
                                &null_uv, &null_uv, &null_uv, colour);
        }
    }
}

void STREAMER_Draw3(STREAMER *me, float *cammat)
{
    int rindex = me->readindex, i, j;
    Point3D2D pnts[32][4];
    Point3D pt;
    TexUV *uv;
    matdef **saved;
    if (me->length <= 1 || !me->nparts)
        return;
    for (i = 0; i < me->length; i++) {
        float z;
        if (i < me->length - 2)
            /* The original divides as integers before storing the float scale. Preserve the collapsed
             * older sections. */
            z = (i + 1 + me->maxlength - me->length) / (me->maxlength - 1);
        else
            z = 1;
        for (j = 0; j <= me->nparts; j++) {
            pt.x = SECTION(j).x * z + SECTION(3).x;
            pt.y = SECTION(j).y * z + SECTION(3).y;
            pt.z = SECTION(j).z * z + SECTION(3).z;
            project_point(cammat, &pt, &pnts[i][j]);
        }
        rindex = (rindex + 1) & 31;
    }
    saved = materials.matdefindx;
    materials.matdefindx = &wmibtex;
    for (i = 1; i < me->length; i++) {
        if (i == 1)
            uv = trail_start;
        else if (i == me->length - 1)
            uv = edge_columns;
        else
            uv = trail_middle;
        for (j = 0; j < me->nparts; j++) {
            draw_tri(&pnts[i-1][j], &pnts[i-1][j+1], &pnts[i][j+1],
                                &uv[0], &uv[1], &uv[2], 0);
            draw_tri(&pnts[i-1][j], &pnts[i][j], &pnts[i][j+1],
                                &uv[0], &uv[3], &uv[2], 0);
        }
    }
    materials.matdefindx = saved;
}
