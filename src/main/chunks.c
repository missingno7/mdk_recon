/* Chunk effects. PS1 names with PC field sizes and packing. */
#include <math.h>
#include <stdlib.h>
#include <string.h>

#include "chunks.h"
#include "materials.h"
#include "mdkmem.h"























































extern struct streamer *STREAMER_Free(struct streamer *, struct streamer *);

#define FREE(p) mem_free(p, SOURCE, __LINE__)

enum { MAX_CHUNKS = 96 };
static chunk *chunks;
static byte *trailanim;
static int traildim[3];
static byte *slime[5];
matdef *wmibtex;
static int slimedim[5][3];
static chunk *processing_chunk = 0;
static byte *bubble[2];
static int bubdim[2][3];
static chunk unusedchunks;
#define BLIT_CACHE_SIZE 8
#define BLIT_MAX_FRAMES 32
static TexUV slime_uvs[5][32];
static TexUV blituv[BLIT_CACHE_SIZE][BLIT_MAX_FRAMES];
static TexUV bubuvs[2][8];
static TexUV trail_texcoords[16];

static matdef slimemat[5];
static matdef bubmats[2];
static matdef trailmat;
static matdef blit_mat[BLIT_CACHE_SIZE];
static int blit_mat_count;

matdef *CHUNK_FindBitmap(char *name, byte **ptr, int *dims)
{
    matdef *mat = mat_find_mat(name);

    if (mat) {
        dims[2] = mat->opts >> 16;
        dims[0] = mat->xsize;
        dims[1] = mat->ysize;
        *ptr = mat->bitmap;
    }
    return mat;
}

void CHUNK_Init(void)
{
    int i;

    /* Link consecutive records, then close the list at the sentinel. */
    chunks = memblock_level(MAX_CHUNKS * sizeof(chunk));
    for (i = 0; i < MAX_CHUNKS - 1; i++) {
        chunks[i].next = &chunks[i + 1];
        chunks[i + 1].prev = &chunks[i];
    }

    chunks[0].prev = &unusedchunks;
    chunks[MAX_CHUNKS - 1].next = &unusedchunks;
    unusedchunks.next = &chunks[0];
    unusedchunks.prev = &chunks[MAX_CHUNKS - 1];

    /* The WMIBTEX lookup reuses the second bubble's output slots.
       BUBB_POP fills them again below. */
    wmibtex = CHUNK_FindBitmap("WMIBTEX", &bubble[1], bubdim[1]);
    CHUNK_FindBitmap("TRAIL", &trailanim, traildim);

    CHUNK_FindBitmap("SL_BIG", &slime[0], slimedim[0]);
    CHUNK_FindBitmap("SL_MED", &slime[1], slimedim[1]);
    CHUNK_FindBitmap("SL_SMA", &slime[2], slimedim[2]);
    CHUNK_FindBitmap("SB_MED", &slime[3], slimedim[3]);
    CHUNK_FindBitmap("SB_SMA", &slime[4], slimedim[4]);

    CHUNK_FindBitmap("BUBB", &bubble[0], bubdim[0]);
    CHUNK_FindBitmap("BUBB_POP", &bubble[1], bubdim[1]);
}

static void CHUNK_BuildBlit(matdef *mat, TexUV *uv, byte *data, int *dims)
{
    int nx, ny;
    int i, j, k;
    int frame;
    float side = sqrt(dims[2]);
    byte *src, *dst;

    /* Choose a square grid first, then remove excess rows. */
    nx = (int)side;
    if (nx != side) nx++;
    ny = nx;
    while ((ny - 1) * nx > dims[2]) /* Keep the last row when the smaller grid would fit exactly. */
        ny--;

    mat->xsize = nx * dims[0];
    mat->ysize = ny * dims[1];
    mat->opts = 1;
    mat->texture = 0;
    mat->mmask.uv = uv;
    mat->bitmap = MemAllocMsg(mat->xsize * mat->ysize, "CHUNK blit", SOURCE, __LINE__);
    if (!mat->bitmap)
        return;

    memset(mat->bitmap, 0, mat->xsize * mat->ysize);

    /* Copy each frame a scanline at a time into its cell. */
    frame = 0;
    for (j = 0; j < ny; j++) {
        for (i = 0; i < nx; i++, frame++) {
            if (frame >= dims[2])
                break;

            uv[frame].u = i * dims[0];
            uv[frame].v = j * dims[1];

            dst = mat->bitmap + j * mat->xsize * dims[1] + i * dims[0];
            src = data + frame * dims[1] * dims[0];

            for (k = 0; k < dims[1]; k++) {
                memcpy(dst, src, dims[0]);
                dst += mat->xsize;
                src += dims[0];
            }
        }
    }

    create_texture(mat);
}
/* Build texture sheets for animations with fixed names. */

void CHUNK_InitBlits(void)
{
    int i;

    blit_mat_count = 0;

    CHUNK_BuildBlit(&trailmat, trail_texcoords, trailanim, traildim);

    for (i = 0; i < 5; i++) {
        CHUNK_BuildBlit(&slimemat[i], slime_uvs[i],
                        slime[i], slimedim[i]);
    }

    for (i = 0; i < 2; i++) {
        CHUNK_BuildBlit(&bubmats[i], bubuvs[i],
                        bubble[i], bubdim[i]);
    }
}

/* Lazily build the sheets used by make_blit_enemy_clone. */
matdef *CHUNK_GetBlit(char *name)
{
    matdef *mat = mat_find_mat_fromall(name);
    int dims[3];

    /* Cache the generated material on the source texture. */
    if (!mat->mmask.blit) {
        if (!mat->bitmap)
            return mat->mmask.blit;

        dims[0] = mat->xsize;
        dims[1] = mat->ysize;
        dims[2] = mat->opts >> 16;
        /* The sheet and frame counts must fit the fixed caches. */
        CHUNK_BuildBlit(&blit_mat[blit_mat_count], blituv[blit_mat_count],
                        mat->bitmap, dims);

        blit_mat[blit_mat_count].mmask2.uv = blituv[blit_mat_count];
        return mat->mmask.blit = &blit_mat[blit_mat_count++];
    }
    return mat->mmask.blit;
}
/* Release each device texture before freeing its source bitmap. */

void CHUNK_UnInit(void)
{
    int i;

    if (trailmat.bitmap)
    {
        release_texture(&trailmat);




        FREE(trailmat.bitmap);
        trailmat.bitmap = 0;
    }

    for (i = 0; i < 5; i++) {
        if (slimemat[i].bitmap) {
            release_texture(&slimemat[i]);

            FREE(slimemat[i].bitmap);
        }
        slimemat[i].bitmap = 0;
    }

    for (i = 0; i < 2; i++) {
        if (bubmats[i].bitmap) {
            release_texture(&bubmats[i]);

            FREE(bubmats[i].bitmap);
        }
        bubmats[i].bitmap = 0;
    }

    for (i = 0; i < blit_mat_count; i++) {
        if (blit_mat[i].bitmap) {
            release_texture(&blit_mat[i]);


            FREE(blit_mat[i].bitmap);
        }
        blit_mat[i].bitmap = 0;
    }
}





















void CHUNK_ReleaseChunk(chunk *me);
/* effect_alloc */

chunk *CHUNK_GetNewChunk(chunk *parent, int priority)
{
    chunk *me;
    arena_struct *arena;

    if (parent)
        arena = parent->arena;

    me = unusedchunks.next;
    if (me == &unusedchunks) {
        /* With an empty pool, try to recycle a lower-priority chunk. */
        if (!parent || !arena)
            return 0;
        /* Eviction takes the first unprotected entry. Appends can follow the last sort. */
        me = arena->chunk.next;
        while ((me == parent || me == processing_chunk) &&
               me != (chunk *)&arena->chunk)
            me = me->next;

        if (me == (chunk *)&arena->chunk || priority <= me->priority)
            return 0;
        CHUNK_ReleaseChunk(me);
    }

    me->next->prev = me->prev;
    me->prev->next = me->next;

    if (parent) {
        if (arena) {
            me->prev = arena->chunk.prev;
            me->next = (chunk *)&arena->chunk;
            arena->chunk.prev = me;
            me->prev->next = me;
        } else {
            me->next = parent->next;
            me->prev = parent;
            parent->next->prev = me;
            parent->next = me;
        }
        me->arena = parent->arena;
    } else {
        me->next = me->prev = me;
        me->arena = 0;
    }

    me->flags = 0;
    me->newarena = 0;
    me->priority = priority;
    return me;
}
/* effect_free */

void CHUNK_ReleaseChunk(chunk *me)
{
    if (me->flags & CHUNK_OWNS_STREAMER) {
        STREAMER_Free(me->data.streamer.streamer, 0);
    }

    if (me->flags & CHUNK_OWNS_OBJECTS) {
        /* The object form has a separate allocation. */

        FREE(me->data.object.objlist);
    }

    me->flags = 0;
    me->newarena = 0;
    me->next->prev = me->prev;
    me->prev->next = me->next;
    unusedchunks.next->prev = me;
    me->next = unusedchunks.next;
    unusedchunks.next = me;
    me->prev = &unusedchunks;
}

extern int CHUNK_Process(chunk *), CHUNK_ProcessSmokeDropper(chunk *);
extern void CHUNK_Draw(struct bsp_object *);
/* Medium-confidence Mac spelling, retaining the existing PC public. */
#define CHUNK_CreateFaceNormal face_normal
extern void CHUNK_CreateFaceNormal(Point3D *, Triangle *, Point3D *);

/* effect_spark */

void CHUNK_Setup(chunk *me, Point3D *Origin, float scale, byte basecol, signed char ncols)
{
    int i;
    static const Point3D tetrahedron[4] = {
        {0, 0, 0.5}, {0.5, 0, -0.5}, {-0.5, 0.5, -0.5}, {-0.5, -0.5, -0.5}
    };

    scale *= 1.0 + (rand() - 16384) / 32768.0;
    me->data.chunk.ntris = 4;
    me->data.chunk.nverts = 4;
    me->data.chunk.basecol = basecol;
    me->data.chunk.ncols = ncols;
    for (i = 0; i < 4; i++) {
        me->data.chunk.verts[i].x = (tetrahedron[i].x + (rand() - 16384) * 0.00002) * scale;
        me->data.chunk.verts[i].y = (tetrahedron[i].y + (rand() - 16384) * 0.00002) * scale;
        me->data.chunk.verts[i].z = (tetrahedron[i].z + (rand() - 16384) * 0.00002) * scale;
    }
    me->bbox.min.x = me->bbox.min.y = me->bbox.min.z = scale * -0.5;
    me->bbox.max.x = me->bbox.max.y = me->bbox.max.z = scale * 0.5;

    me->data.chunk.tris[0].t1 = 0;
    me->data.chunk.tris[0].t2 = 2;
    me->data.chunk.tris[0].t3 = 1;
    CHUNK_CreateFaceNormal(me->data.chunk.verts, &me->data.chunk.tris[0], &me->data.chunk.normals[0]);
    me->data.chunk.tris[1].t1 = 0;
    me->data.chunk.tris[1].t2 = 3;
    me->data.chunk.tris[1].t3 = 2;
    CHUNK_CreateFaceNormal(me->data.chunk.verts, &me->data.chunk.tris[1], &me->data.chunk.normals[1]);
    me->data.chunk.tris[2].t1 = 0;
    me->data.chunk.tris[2].t2 = 1;
    me->data.chunk.tris[2].t3 = 3;
    CHUNK_CreateFaceNormal(me->data.chunk.verts, &me->data.chunk.tris[2], &me->data.chunk.normals[2]);
    me->data.chunk.tris[3].t1 = 1;
    me->data.chunk.tris[3].t2 = 2;
    me->data.chunk.tris[3].t3 = 3;
    CHUNK_CreateFaceNormal(me->data.chunk.verts, &me->data.chunk.tris[3], &me->data.chunk.normals[3]);

    memset(me->mat, 0, sizeof(me->mat));
    me->mat[0] = me->mat[5] = me->mat[10] = 1;
    me->mat[3] = Origin->x + (rand() - 16384) / 16384.0;
    me->mat[7] = Origin->y + (rand() - 16384) / 16384.0;
    me->mat[11] = Origin->z + (rand() - 16384) / 32768.0;
    me->spd[0] = (rand() - 16384) / 16384.0;
    me->spd[1] = (rand() - 16384) / 16384.0;
    me->spd[2] = (rand() - 2048) / 16384.0;
    make_xform_deg((rand() - 16834) * (14.0 / 16384),
                   (rand() - 16834) * (14.0 / 16384),
                   (rand() - 16834) * (14.0 / 16384), 1, 0, 0, 0, me->dmat);
    me->life = (rand() >> 9) + 60;
    if (scale >= 1.0 && !(rand() & 3)) {
        me->smokefreq = me->defsmokefreq = (rand() & 1) + 1;
        me->runme = CHUNK_ProcessSmokeDropper;
    } else {
        me->runme = CHUNK_Process;
    }
    me->drawme = CHUNK_Draw;
}
/* Two-sided triangle whose third triangle slot carries the material table. */
chunk *CHUNK_CreateTriangle(chunk *parent, Point3D *p1, Point3D *p2, Point3D *p3,
                            int colour, Point3D *dir, float turnspd,
                            TexUV *t1, TexUV *t2, TexUV *t3, matdef **matlkup)
{
    chunk *me = CHUNK_GetNewChunk(parent, 25);
    Point3D avp;

    if (!me) return me;
    me->data.chunk.ntris = 2;
    me->data.chunk.nverts = 3;
    avp.x = (p1->x + p2->x + p3->x) * 0.333333;
    avp.y = (p1->y + p2->y + p3->y) * 0.333333;
    avp.z = (p1->z + p2->z + p3->z) * 0.333333;
    me->data.chunk.verts[0].x = p1->x - avp.x;
    me->data.chunk.verts[0].y = p1->y - avp.y;
    me->data.chunk.verts[0].z = p1->z - avp.z;
    me->data.chunk.verts[1].x = p2->x - avp.x;
    me->data.chunk.verts[1].y = p2->y - avp.y;
    me->data.chunk.verts[1].z = p2->z - avp.z;
    me->data.chunk.verts[2].x = p3->x - avp.x;
    me->data.chunk.verts[2].y = p3->y - avp.y;
    me->data.chunk.verts[2].z = p3->z - avp.z;

    me->bbox.min.x = me->bbox.min.y = me->bbox.min.z =
        me->bbox.max.x = me->bbox.max.y = me->bbox.max.z = 0;
    me->data.chunk.tris[0].t1 = 0;
    me->data.chunk.tris[0].t2 = 1;
    me->data.chunk.tris[0].t3 = 2;
    me->data.chunk.tris[0].matindx = colour;
    me->data.chunk.tris[1].t1 = 0;
    me->data.chunk.tris[1].t2 = 2;
    me->data.chunk.tris[1].t3 = 1;
    me->data.chunk.tris[1].matindx = colour;
    me->data.chunk.tris[0].tx1 = me->data.chunk.tris[1].tx1 = *t1;
    me->data.chunk.tris[0].tx2 = me->data.chunk.tris[1].tx2 = *t2;
    me->data.chunk.tris[0].tx3 = me->data.chunk.tris[1].tx3 = *t3;
    /* CHUNK_Draw reads this slot for two-sided triangles. */
    me->data.chunk.tris[2].extra.matlkup = matlkup;

    memset(me->mat, 0, sizeof(me->mat));
    me->mat[0] = me->mat[5] = me->mat[10] = 1;
    me->mat[3] = avp.x;
    me->mat[7] = avp.y;
    me->mat[11] = avp.z;
    me->spd[0] = dir->x;
    me->spd[1] = dir->y;
    me->spd[2] = dir->z;
    make_xform_deg((rand() - 16834) * (14.0 / 16384) * turnspd,
                   (rand() - 16834) * (14.0 / 16384) * turnspd,
                   (rand() - 16834) * (14.0 / 16384) * turnspd, 1, 0, 0, 0, me->dmat);
    me->life = (rand() >> 9) + 40;
    me->runme = CHUNK_Process;
    me->drawme = CHUNK_Draw;
    return me;
}


extern void CHUNK_DrawDebris(struct bsp_object *);
extern void make_xform_deg_xz(float angx, float angz, float tx, float ty, float tz, float *mat);

void CHUNK_SetupDebris(chunk *me, alien_data *src, Object *obj, matdef **matlkup)
{
    me->data.object.nobjs = 1;
    me->data.object.objlist = obj;
    me->data.object.matlkup = matlkup;
    me->bbox.min.x = me->bbox.min.y = me->bbox.min.z = -0.5;
    me->bbox.max.x = me->bbox.max.y = me->bbox.max.z = 0.5;
    make_xform_deg_xz(src->tilt, src->vpn,
                      src->pos.x, src->pos.y, src->pos.z, me->mat);
    me->mat[11] += 2;
    if (strstr(obj->oname, "body")) {
        me->flags = 1;
        me->spd[0] = src->moved.x;
        me->spd[1] = src->moved.y;
        me->spd[2] = src->moved.z;
        make_xform_deg((rand()-16834)*(4.0/16384),
                       (rand()-16834)*(4.0/16384),
                       (rand()-16834)*(4.0/16384), 1, 0, 0, 0, me->dmat);
    } else {
        me->flags = 0;
        me->spd[0] = src->moved.x + (rand()-16384)/16384.0;
        me->spd[1] = src->moved.y + (rand()-16384)/16384.0;
        me->spd[2] = src->moved.z + (rand()-2048)/16384.0;
        make_xform_deg((rand()-16834)*(14.0/16384),
                       (rand()-16834)*(14.0/16384),
                       (rand()-16834)*(14.0/16384), 1, 0, 0, 0, me->dmat);
    }
    me->life = (rand() >> 9) + 60;
    if (!(rand() & 3) || (me->flags & 1)) {
        me->smokefreq = me->defsmokefreq = (rand() & 1) + 1;
        me->runme = CHUNK_ProcessSmokeDropper;
    } else {
        me->runme = CHUNK_Process;
    }
    me->drawme = CHUNK_DrawDebris;
}

void CHUNK_SetupTempDebris(chunk *me, alien_data *src, Object *obj, Point3D *off)
{
    Point3D off2;
    float l;
    double len;
    me->data.object.nobjs = 1;
    me->data.object.objlist = obj;
    me->data.object.matlkup = src->model->matlkup;
    me->flags = 2;
    me->bbox.min.x = me->bbox.min.y = me->bbox.min.z = -0.5;
    me->bbox.max.x = me->bbox.max.y = me->bbox.max.z = 0.5;
    make_xform_deg_xz(src->tilt, src->vpn,
                      src->pos.x, src->pos.y, src->pos.z, me->mat);
    off2.x = me->mat[0]*off->x + me->mat[1]*off->y + me->mat[2]*off->z;
    off2.y = me->mat[4]*off->x + me->mat[5]*off->y + me->mat[6]*off->z;
    off2.z = me->mat[8]*off->x + me->mat[9]*off->y + me->mat[10]*off->z;
    me->mat[3] += off2.x;
    me->mat[7] += off2.y;
    me->mat[11] += off2.z;
    len = off->x*off->x + off->y*off->y + off->z*off->z;
    if (len) l = 1.0 / sqrt(len);
    else l = 1;
    me->spd[0] = src->moved.x + off2.x*l + (rand()-16384)/16384.0;
    me->spd[1] = src->moved.y + off2.y*l + (rand()-16384)/16384.0;
    me->spd[2] = src->moved.z + off2.z*l + (rand()-16384)/16384.0;
    make_xform_deg((rand()-16834)*(14.0/16384),
                   (rand()-16834)*(14.0/16384),
                   (rand()-16834)*(14.0/16384), 1, 0, 0, 0, me->dmat);
    me->life = (rand() >> 9) + 60;
    if (!(rand() & 3)) {
        me->smokefreq = me->defsmokefreq = (rand() & 1) + 1;
        me->runme = CHUNK_ProcessSmokeDropper;
    } else {
        me->runme = CHUNK_Process;
    }
    me->drawme = CHUNK_DrawDebris;
}

void CHUNK_CreateFaceNormal(Point3D *verts, Triangle *tri, Point3D *n)
{
    Point3D a, b;
    Point3D *p1 = &verts[tri->t1];
    Point3D *p2 = &verts[tri->t2];
    Point3D *p3 = &verts[tri->t3];
    a.x = p2->x - p1->x;
    a.y = p2->y - p1->y;
    a.z = p2->z - p1->z;
    b.x = p2->x - p3->x;
    b.y = p2->y - p3->y;
    b.z = p2->z - p3->z;
    n->x = a.y*b.z - b.y*a.z;
    n->y = b.x*a.z - a.x*b.z;
    n->z = a.x*b.y - b.x*a.y;
    /* Reuse the first edge once the cross product is complete. */
    a.x = 1.0 / sqrt(n->x*n->x + n->y*n->y + n->z*n->z);
    n->x *= a.x;
    n->y *= a.x;
    n->z *= a.x;
}

extern Damp damp_loc;
/* Sort by priority, then remaining life. Both arguments can be evaluated more than once. */
#define BEFORE(a,b) ((a)->priority < (b)->priority || \
    ((a)->priority == (b)->priority && (a)->life < (b)->life))

void CHUNK_ProcessChunkList(arena_struct *arena)
{
    chunk *me, *next, *prev;
    me = arena->chunk.next;
    while (me != (chunk *)&arena->chunk) {
        processing_chunk = me;
        if (me->runme(me)) {
release:
            next = me->next;
            CHUNK_ReleaseChunk(me);
            me = next;
        } else if (me->newarena) {
            if (me->newarena == damp_loc.arena || me->newarena == damp_loc.arenashow) {
                next = me->next;
                me->next->prev = me->prev;
                me->prev->next = me->next;
                me->next = me->newarena->chunk.next;
                me->prev = me->newarena->chunk.next->prev;
                me->newarena->chunk.next->prev = me;
                me->newarena->chunk.next = me;
                me->arena = me->newarena;
                me->newarena = 0;
                me = next;
            } else {
                goto release;
            }
        } else {
            me = me->next;
        }
    }
    processing_chunk = 0;
    me = arena->chunk.next;
    if (me == (chunk *)&arena->chunk) return;
    while ((next = me->next) != (chunk *)&arena->chunk) {
        if (BEFORE(next, me)) {
            prev = me->prev;
            me->next = next->next;
            next->next->prev = next->prev;
            while (prev != (chunk *)&arena->chunk && BEFORE(next, prev))
                prev = prev->prev;
            next->next = prev->next;
            next->prev = prev;
            next->next->prev = next;
            prev->next = next;
        } else {
            me = me->next;
        }
    }
}


extern chunk *CHUNK_CreateSmoke(chunk *parent, Point3D *pos, float scale);

int CHUNK_ProcessSmokeDropper(chunk *me)
{
    Point3D pos;
    me->smokefreq -= g_timing.ticks;
    if (me->smokefreq <= 0) {
        me->smokefreq = me->defsmokefreq;
        pos.x = me->mat[3];
        pos.y = me->mat[7];
        pos.z = me->mat[11];
        CHUNK_CreateSmoke(me, &pos, 4);
    }
    return CHUNK_Process(me);
}

/* Blit member of the PC chunk data union. */
#pragma pack(1)
typedef struct {
    matdef *mat;
    int width, height, area, frames;
    float size, rate;
    alien_data *alien;
    int ref1, ref2, state;
    Point3D dir;
    int age;
} ChunkBlit;
#pragma pack()
#define BLIT(me) ((ChunkBlit *)&(me)->data)
extern void CHUNK_DrawBlit(struct bsp_object *);
extern int CHUNK_ProcessBubble(chunk *), CHUNK_ProcessWound(chunk *);

chunk *CHUNK_CreateSmoke(chunk *parent, Point3D *pos, float scale)
{
    chunk *me = CHUNK_GetNewChunk(parent, 10);
    if (me) {
        /* The PC build uses a fixed size of four even with the scale argument. */
        memset(me->mat, 0, sizeof(me->mat));
        me->mat[0] = me->mat[5] = me->mat[10] = 1;
        memcpy(me->dmat, me->mat, sizeof(me->mat));
        me->mat[3] = pos->x;
        me->mat[7] = pos->y;
        me->mat[11] = pos->z;
        me->bbox.min.x = me->bbox.min.y = me->bbox.min.z = -0.5;
        me->bbox.max.x = me->bbox.max.y = me->bbox.max.z = 0.5;
        me->runme = CHUNK_Process;
        me->drawme = CHUNK_DrawBlit;
        me->spd[0] = me->spd[1] = me->spd[2] = 0;
        BLIT(me)->size = 4;
        BLIT(me)->width = traildim[0];
        BLIT(me)->height = traildim[1];
        BLIT(me)->area = traildim[0]*traildim[1];
        BLIT(me)->mat = &trailmat;
        BLIT(me)->rate = 1;
        BLIT(me)->frames = traildim[2];
        me->life = 11;
    }
    return me;
}

#include "bsp.h"
#include "draw_tri.h"
#include "camera.h"


extern void CHUNK_DestroyDebris(chunk *me);
static BspNode *CHUNK_CheckMoveAndChangeArenas(chunk *me, Point3D *start, Point3D *end, Point3D *inter);
#include "fan.h"
extern void make_explosion(arena_struct *arena, Point3D *pos, float scale);

int CHUNK_Process(chunk *me)
{
    float tmat[12], normal_impulse;
    Point3D start, inter, pos, end;
    BspNode *hit;
    matmult(me->mat, me->dmat, tmat);
    memcpy(me->mat, tmat, sizeof(tmat));
    end.x = (double)(me->spd[0] * g_timing.dt_ticks) + (start.x = me->mat[3]);
    end.y = me->spd[1] * (double)g_timing.dt_ticks + (start.y = me->mat[7]);
    end.z = me->spd[2] * (double)g_timing.dt_ticks + (start.z = me->mat[11]);
    hit = CHUNK_CheckMoveAndChangeArenas(me, &start, &end, &inter);
    if (hit) {
        if (me->drawme == CHUNK_DrawDebris && (me->flags & 1))
            CHUNK_DestroyDebris(me);
        me->life -= CHUNK_IMPACT_TICKS;
        normal_impulse = -1.4 * (hit->pln.A*me->spd[0] + hit->pln.B*me->spd[1] + hit->pln.C*me->spd[2]);
        me->spd[0] += normal_impulse * hit->pln.A;
        me->spd[1] += normal_impulse * hit->pln.B;
        me->spd[2] += normal_impulse * hit->pln.C;
        me->mat[3] = inter.x;
        me->mat[7] = inter.y;
        me->mat[11] = inter.z;
        end = inter;
    } else {
        me->mat[3] = end.x;
        me->mat[7] = end.y;
        me->mat[11] = end.z;
        me->spd[2] -= g_timing.dt_ticks * (256.0/900) * 0.25;
    }
    me->life -= g_timing.ticks;
    if (me->life <= 0) {
        if (me->flags & 8) {
            pos.x = me->mat[3];
            pos.y = me->mat[7];
            pos.z = me->mat[11];
            make_explosion(me->arena, &pos, me->bbox.max.z - me->bbox.min.z);
        }
        return 1;
    }
    start.x = me->spd[0] * 30; /* Convert per-tick velocity to per-second units for the fan. */
    start.y = me->spd[1] * 30;
    start.z = me->spd[2] * 30;
    if (FAN_Check(me->arena, &end, &start, 8)) {
        me->spd[0] = start.x * (1.0f/30);
        me->spd[1] = start.y * (1.0f/30);
        me->spd[2] = start.z * (1.0f/30);
    }
    return 0;
}

chunk *CHUNK_CreateBubble(Point3D *pos, arena_struct *arena)
{
    chunk *me = CHUNK_GetNewChunk((chunk *)&arena->chunk, 5);
    if (!me) return me;
    BLIT(me)->state = 0;
    BLIT(me)->mat = bubmats;
    BLIT(me)->width = bubdim[0][0];
    BLIT(me)->height = bubdim[0][1];
    BLIT(me)->area = bubdim[0][0]*bubdim[0][1];
    BLIT(me)->frames = bubdim[0][2];
    BLIT(me)->size = 10.0 + (rand()-16384)*0.0002;
    BLIT(me)->rate = 0.5;
    me->life = 64;
    memset(me->mat, 0, sizeof(me->mat));
    /* PC writes +0x38 here, unlike the usual +0x3c. */
    me->mat[0] = me->mat[5] = me->mat[9] = 1;
    memset(me->dmat, 0, sizeof(me->dmat));
    me->mat[3] = pos->x;
    me->mat[7] = pos->y;
    me->mat[11] = pos->z;
    me->spd[0] = me->spd[1] = me->spd[2] = 0;
    me->bbox.min.x = me->bbox.min.y = me->bbox.min.z = -0.5;
    me->bbox.max.x = me->bbox.max.y = me->bbox.max.z = 0.5;
    me->runme = CHUNK_ProcessBubble;
    me->drawme = CHUNK_DrawBlit;
    return me;
}


int CHUNK_ProcessBubble(chunk *me)
{
    Point3D end, start, inter;
    if (!BLIT(me)->state) {
        me->spd[2] += g_timing.g_frame_dt * 0.5;
        me->spd[0] += (rand()-16384) * 0.0001 * g_timing.g_frame_dt;
        me->spd[1] += (rand()-16384) * 0.0001 * g_timing.g_frame_dt;
        BLIT(me)->size += g_timing.g_frame_dt * 4;
    }
    if (me->spd[0] != 0.0 || me->spd[1] != 0.0 || me->spd[2] != 0.0) {
        end.x = (double)(me->spd[0] * g_timing.dt_ticks) + (start.x = me->mat[3]);
        end.y = me->spd[1] * (double)g_timing.dt_ticks + (start.y = me->mat[7]);
        end.z = me->spd[2] * (double)g_timing.dt_ticks + (start.z = me->mat[11]);
        if (CHUNK_CheckMoveAndChangeArenas(me, &start, &end, &inter)) {
            me->life = 0;
            me->mat[3] = inter.x;
            me->mat[7] = inter.y;
            me->mat[11] = inter.z;
            me->spd[0] = me->spd[1] = me->spd[2] = 0;
        } else {
            me->mat[3] = end.x;
            me->mat[7] = end.y;
            me->mat[11] = end.z;
        }
    }
    me->life -= g_timing.ticks;
    if (me->life <= 0) {
        if (BLIT(me)->state) return 1;
        BLIT(me)->state = 1;
        BLIT(me)->width = bubdim[1][0];
        BLIT(me)->height = bubdim[1][1];
        BLIT(me)->area = bubdim[1][0]*bubdim[1][1];
        BLIT(me)->mat = &bubmats[1];
        BLIT(me)->frames = bubdim[1][2];
        me->life = 2*BLIT(me)->frames - 1;
    }
    return 0;
}

chunk *CHUNK_CreateWound(alien_data *al, Point3D *pos, int ref1, int ref2)
{
    chunk *me = CHUNK_GetNewChunk((chunk *)&al->arena->chunk, 50);
    if (!me) return me;
    BLIT(me)->mat = slimemat;
    BLIT(me)->width = slimedim[0][0];
    BLIT(me)->height = slimedim[0][1];
    BLIT(me)->area = slimedim[0][0]*slimedim[0][1];
    BLIT(me)->frames = slimedim[0][2];
    BLIT(me)->size = 10;
    BLIT(me)->rate = 0.5;
    BLIT(me)->alien = al;
    BLIT(me)->ref1 = ref1;
    BLIT(me)->ref2 = ref2;
    BLIT(me)->state = 32767;
    BLIT(me)->age = 0;
    me->life = 2*BLIT(me)->frames - 1;
    memcpy(me->mat, al->rmat, sizeof(me->mat));
    memset(me->dmat, 0, sizeof(me->dmat));
    me->mat[3] = pos->x;
    me->mat[7] = pos->y;
    me->mat[11] = pos->z;
    me->bbox.min.x = me->bbox.min.y = me->bbox.min.z = -0.5;
    me->bbox.max.x = me->bbox.max.y = me->bbox.max.z = 0.5;
    me->runme = CHUNK_ProcessWound;
    me->drawme = CHUNK_DrawBlit;
    return me;
}

chunk *CHUNK_CreateSlime(float *srcmat, Point3D *dir, chunk *parent, float size);

int CHUNK_ProcessWound(chunk *me)
{
    alien_data *alien = BLIT(me)->alien;
    Point3D r1, r2;
    float l;
    me->life -= g_timing.ticks;
    if (me->life < 0) {
        me->life = 2*BLIT(me)->frames - 1;
        BLIT(me)->state -= (rand() & 127) + 128;
        if (BLIT(me)->state < 0) BLIT(me)->state = 0;
    }
    r1 = alien->refs[BLIT(me)->ref1];
    me->mat[3] = r1.x;
    me->mat[7] = r1.y;
    me->mat[11] = r1.z;
    if (BLIT(me)->age <= 0 && rand() < BLIT(me)->state) {
        BLIT(me)->age = 30;
        BLIT(me)->dir.x = (rand()-16384)/65536.0;
        BLIT(me)->dir.y = (rand()-16384)/65536.0;
        BLIT(me)->dir.z = (rand()-16384)/65536.0;
    }
    if (BLIT(me)->age > 0) {
        r2 = alien->refs[BLIT(me)->ref2];
        r2.x -= r1.x;
        r2.y -= r1.y;
        r2.z -= r1.z;
        l = r2.x*r2.x + r2.y*r2.y + r2.z*r2.z; /* Coincident positions reach the reciprocal at zero length. */
        l = 1.0/sqrt(l);
        r2.x *= l;
        r2.y *= l;
        r2.z *= l;
        r2.x += BLIT(me)->dir.x;
        r2.y += BLIT(me)->dir.y;
        r2.z += BLIT(me)->dir.z;
        r2.x *= 0.5;
        r2.y *= 0.5;
        r2.z *= 0.5;
        CHUNK_CreateSlime(me->mat, &r2, me, 4);
        BLIT(me)->age -= g_timing.ticks;
        if (BLIT(me)->age < 0) BLIT(me)->age = 0;
    }
    return 0;
}

chunk *CHUNK_CreateSlime(float *srcmat, Point3D *dir, chunk *parent, float size)
{
    chunk *me = CHUNK_GetNewChunk(parent, 5);
    int i;
    if (me) {
        memcpy(me->mat, srcmat, sizeof(me->mat));
        memset(me->dmat, 0, sizeof(me->dmat));
        me->dmat[0] = 1;
        me->dmat[5] = 1;
        me->dmat[10] = 1;
        me->bbox.min.x = me->bbox.min.y = me->bbox.min.z = -0.5;
        me->bbox.max.x = me->bbox.max.y = me->bbox.max.z = 0.5;
        me->runme = CHUNK_Process;
        me->drawme = CHUNK_DrawBlit;
        me->spd[0] = dir->x;
        me->spd[1] = dir->y;
        me->spd[2] = dir->z;
        i = (rand() & 1) + 1;
        BLIT(me)->size = size;
        BLIT(me)->width = slimedim[i][0];
        BLIT(me)->height = slimedim[i][1];
        BLIT(me)->area = slimedim[i][0]*slimedim[i][1];
        BLIT(me)->mat = &slimemat[i];
        BLIT(me)->rate = 0.25;
        BLIT(me)->frames = slimedim[i][2];
        me->life = BLIT(me)->frames / BLIT(me)->rate - 1;
    }
    return me;
}

void CHUNK_DestroyDebris(chunk *me)
{
    chunk *child;
    int i;
    Point3D pos;
    pos.x = me->mat[3];
    pos.y = me->mat[7];
    pos.z = me->mat[11];
    me->life -= 300;
    child = CHUNK_GetNewChunk(me, 10);
    if (child) {
        child->data.chunk.ntris = 0;
        memcpy(child->mat, me->mat, sizeof(me->mat));
        memcpy(child->dmat, me->dmat, sizeof(me->dmat));
        child->bbox = me->bbox;
        child->runme = CHUNK_Process;
        child->drawme = CHUNK_DrawBlit;
        child->spd[0] = child->spd[1] = child->spd[2] = 0;
        BLIT(child)->size = 16;
        BLIT(child)->width = BLIT(child)->height = 64;
        BLIT(child)->area = 4096;
        BLIT(child)->mat = &trailmat;
        BLIT(child)->rate = 1;
        BLIT(child)->frames = 12;
        child->life = 11;
    }
    for (i = 0; i < 8; ++i) {
        child = CHUNK_GetNewChunk(me, 0);
        if (!child) break;
        CHUNK_Setup(child, &pos, 1, 48, 16);
    }
}

#include "bsp_object.h"
#include "state.h"
extern void DRAW_CreatePolyList(Object *, int, float *, matdef **, int);


extern Point3D2D *DRAW_GetVertexSpace(int count);
extern void DRAW_ReleaseVertexSpace(Point3D2D *base, int count);
extern void draw_tri(Point3D2D *, Point3D2D *, Point3D2D *,
                                TexUV *, TexUV *, TexUV *, int);

void CHUNK_Draw(struct bsp_object *obj)
{
    chunk *me = obj->owner.debris;
    float mat[12], light;
    int i, j;
    matdef **save;
    Point3D2D *verts, *out, *p, *q, *r;
    Triangle *tri;
    Point3D *normal;
    int colour;
    FIELD(tri_is_floor) = 0;
    verts = out = DRAW_GetVertexSpace(me->data.chunk.nverts);
    if (!verts) return;
    matmult(VIEW.orth_mat[0], me->mat, mat);
    for (i = 0; i < me->data.chunk.nverts; i++, out++)
        project_point(mat, &me->data.chunk.verts[i], out);
    tri = me->data.chunk.tris;
    normal = me->data.chunk.normals;
    for (j = 0; j < me->data.chunk.ntris; tri++, normal++, j++) {
        p = verts + tri->t1;
        q = verts + tri->t2;
        r = verts + tri->t3;
        if ((q->sx-p->sx)*(r->sy-p->sy) - (q->sy-p->sy)*(r->sx-p->sx) >= 0) {
            if (me->data.chunk.ntris != 2) {
                light = mat[8]*normal->x + mat[9]*normal->y + mat[10]*normal->z;
                if (light > 0.0) light = 0;
                colour = -((signed char)me->data.chunk.basecol - me->data.chunk.ncols * light);
                draw_tri(p, q, r, &tri->tx1, &tri->tx2, &tri->tx3, colour);
            } else {
                save = materials.matdefindx;
                materials.matdefindx = me->data.chunk.tris[2].extra.matlkup;
                colour = tri->matindx;
                draw_tri(p, q, r, &tri->tx1, &tri->tx2, &tri->tx3, colour);
                materials.matdefindx = save;
            }
        }
    }
    DRAW_ReleaseVertexSpace(verts, me->data.chunk.nverts);
}



void CHUNK_DrawBlit(struct bsp_object *obj)
{
    chunk *me = obj->owner.debris;
    Point3D pos;
    Point3D2D center, p[4];
    TexUV uv[4], *origin;
    int scale, w, h, frame;
    matdef **save, *mat;
    int height;
    pos.x = me->mat[3];
    pos.y = me->mat[7];
    pos.z = me->mat[11];
    project_point(VIEW.orth_mat[0], &pos, &center);
    if (center.z < 0.05) return;
    scale = VIEW.size[0] * BLIT(me)->size / (center.z * FIELD(zoom));
    w = (BLIT(me)->width * scale) >> 9;
    height = BLIT(me)->height;
    p[0].sx = center.sx - w;
    h = (height * scale) >> 9;
    p[0].sy = center.sy - h;
    p[1].sx = center.sx + w;
    p[2].sy = center.sy + h;
    if (p[0].sx >= 600 || p[1].sx <= 0 || p[0].sy >= 360 || p[2].sy <= 0)
        return;
    frame = BLIT(me)->frames - 1 - (int)(me->life * BLIT(me)->rate) % BLIT(me)->frames;
    origin = &BLIT(me)->mat->mmask.uv[frame];
    uv[0] = *origin;
    uv[1].u = origin->u + BLIT(me)->width;
    uv[1].v = origin->v;
    uv[2].u = origin->u;
    uv[2].v = origin->v + BLIT(me)->height;
    uv[3].u = origin->u + BLIT(me)->width;
    uv[3].v = origin->v + BLIT(me)->height;
    p[0].z = p[1].z = p[2].z = p[3].z = center.z;
    if (p[0].sx < 0) {
        uv[2].u = uv[0].u -= p[0].sx * 256 / scale;
        p[0].sx = p[2].sx = 0;
    } else {
        p[2].sx = p[0].sx;
    }
    if (p[1].sx > 600) {
        uv[3].u = uv[1].u -= (p[1].sx - 600) * 256 / scale;
        p[1].sx = p[3].sx = 600;
    } else {
        p[3].sx = p[1].sx;
    }
    if (p[0].sy < 0) {
        uv[1].v = uv[0].v -= p[0].sy * 256 / scale;
        p[0].sy = p[1].sy = 0;
    } else {
        p[1].sy = p[0].sy;
    }
    if (p[2].sy > 360) {
        uv[3].v = uv[2].v -= (p[2].sy - 360) * 256 / scale;
        p[2].sy = p[3].sy = 360;
    } else {
        p[3].sy = p[2].sy;
    }
    mat = BLIT(me)->mat;
    save = materials.matdefindx;
    materials.matdefindx = &mat;
    d3d_submit_triangle(0, 0, p, p+1, p+2, uv, uv+1, uv+2, 0);
    d3d_submit_triangle(0, 0, p+1, p+3, p+2, uv+1, uv+3, uv+2, 0);
    materials.matdefindx = save;
}

void CHUNK_DrawDebris(struct bsp_object *obj)
{
    matdef **save;
    float mat[12];
    chunk *me = obj->owner.debris;
    matmult(VIEW.orth_mat[0], me->mat, mat);
    if (GAME_STATE.interobject_polysort) {
        DRAW_CreatePolyList(me->data.object.objlist, me->data.object.nobjs, mat,
                            me->data.object.matlkup, 0);
    } else {
        save = materials.matdefindx;
        materials.matdefindx = me->data.object.matlkup;
        DRAW_objects(me->data.object.objlist, me->data.object.nobjs, mat, 0);
        materials.matdefindx = save;
    }
}

#include "stream.h"
#pragma pack(1)
typedef struct {
    STREAMER *stream;
    alien_data *target;
    Object obj;
} ChunkStreamer;
#pragma pack()
#define STR(me) ((ChunkStreamer *)&(me)->data)
extern STREAMER *STREAMER_GetStreamer(STREAMER *);
extern void STREAMER_InitRaw(STREAMER *, Object *, float *, int);
extern void STREAMER_AddSection(STREAMER *, char *, int);
extern void STREAMER_Update(STREAMER *);
static int CHUNK_RunStreamerStart(chunk *), CHUNK_RunStreamer(chunk *);
extern void CHUNK_DrawStreamer(struct bsp_object *);

chunk *CHUNK_CreateStreamer(arena_struct *arena, Point3D *pos)
{
    chunk *me = CHUNK_GetNewChunk((chunk *)&arena->chunk, 100);
    if (!me) return 0;
    me->flags = 0;
    STR(me)->stream = STREAMER_GetStreamer(0);
    if (!STR(me)->stream) {
        CHUNK_ReleaseChunk(me);
        return 0;
    }
    me->flags = 4;
    STR(me)->target = 0;
    STR(me)->obj.nverts = 2;
    STR(me)->obj.verts = &STR(me)->obj.bbox.min;
    STR(me)->obj.bbox.min.x = STR(me)->obj.bbox.min.y =
        STR(me)->obj.bbox.max.x = STR(me)->obj.bbox.max.y = 0;
    STR(me)->obj.bbox.min.z = -1;
    STR(me)->obj.bbox.max.z = 1;
    STREAMER_InitRaw(STR(me)->stream, &STR(me)->obj, me->mat, 5);
    STREAMER_AddSection(STR(me)->stream, 0, 2);
    me->runme = CHUNK_RunStreamerStart;
    me->drawme = CHUNK_DrawStreamer;
    memset(me->dmat, 0, sizeof(me->dmat));
    memset(me->mat, 0, sizeof(me->mat));
    me->mat[0] = me->mat[5] = me->mat[10] = 1;
    me->dmat[0] = me->mat[3] = pos->x;
    me->dmat[1] = me->mat[7] = pos->y;
    me->dmat[2] = me->mat[11] = pos->z;
    me->spd[0] = me->spd[1] = me->spd[2] = 0;
    me->life = 150;
    me->smokefreq = me->defsmokefreq = 0;
    me->bbox.min.x = me->bbox.min.y = me->bbox.min.z = -0.5;
    me->bbox.max.x = me->bbox.max.y = me->bbox.max.z = 0.5;
    return me;
}

/* 004075e4 */
static chunk *CHUNK_SpawnStreamer(chunk *him)
{
    int life;
    STREAMER *stream;
    chunk *me = CHUNK_GetNewChunk((chunk *)&him->arena->chunk, 100);

    if (!me) return me;
    me->flags = 0;
    STR(me)->stream = STREAMER_GetStreamer(0);
    if (!STR(me)->stream) {
        CHUNK_ReleaseChunk(me);
        return 0;
    }

    me->runme = him->runme;
    me->drawme = him->drawme;
    memcpy(me->dmat, him->dmat, sizeof(me->dmat));
    memcpy(me->mat, him->mat, sizeof(me->mat));
    memcpy(me->spd, him->spd, sizeof(me->spd));
    life = him->life;
    me->life = life;
    me->flags = him->flags;
    me->bbox = him->bbox;

    STR(me)->target = 0;
    STR(me)->obj.nverts = 2;
    STR(me)->obj.verts = &STR(me)->obj.bbox.min;
    STR(me)->obj.bbox.min.x = STR(me)->obj.bbox.min.y =
        STR(me)->obj.bbox.max.x = STR(me)->obj.bbox.max.y = 0;
    STR(me)->obj.bbox.min.z = -1;
    STR(me)->obj.bbox.max.z = 1;
    STREAMER_InitRaw(STR(me)->stream, &STR(me)->obj, me->mat, 5);
    stream = STR(me)->stream;
    STREAMER_AddSection(stream, 0, 2);

#ifndef MDK_NATIVE /* The PC copies this buffer onto itself. The native build omits the copy. */
    {
        Point3D (*vertices)[4] = STR(me)->stream->vertices;
        memcpy(vertices, vertices, sizeof(STR(me)->stream->vertices));
    }
#endif
    return me;
}

extern void stats_registeralienkill(alien_data *me);
extern void destroy_alien(alien_data *alien, Point3D *pos, float yaw);
extern float atand2pos(float y, float x);

static int CHUNK_RunStreamerStart(chunk *me)
{
    Point3D inter, start, end;
    BspNode *hit;
    float bf, frac, sind, cosd;
    chunk *newstr;
    alien_data *al;
    int pass, ntarg;
    damp_loc.activepowerup = 1;
    me->dmat[3] += g_timing.g_frame_dt * STREAMER_DEG_PER_SEC;
    frac = me->dmat[3] * (1.0/STREAMER_SPIRAL_DEG);
    sincosd(me->dmat[3] + me->dmat[4], &sind, &cosd);
    start.x = me->mat[3];
    start.y = me->mat[7];
    start.z = me->mat[11];
    end.z = me->dmat[2] + frac * 15.0;
    end.x = me->dmat[0] + sind * 15.0 * frac;
    end.y = me->dmat[1] + cosd * 15.0 * frac;
    hit = CHUNK_CheckMoveAndChangeArenas(me, &start, &end, &inter);
    if (hit) {
        bf = hit->pln.A*(end.x-start.x) + hit->pln.B*(end.y-start.y) +
             hit->pln.C*(end.z-start.z);
        if (bf > 0) {
            end.x = inter.x - hit->pln.A * 0.1;
            end.y = inter.y - hit->pln.B * 0.1;
            end.z = inter.z - hit->pln.C * 0.1;
        } else {
            end.x = inter.x + hit->pln.A * 0.1;
            end.y = inter.y + hit->pln.B * 0.1;
            end.z = inter.z + hit->pln.C * 0.1;
        }
    }
    me->mat[3] = end.x;
    me->mat[7] = end.y;
    me->mat[11] = end.z;
    STREAMER_Update(STR(me)->stream);
    me->spd[0] = cosd * 200.0;
    me->spd[1] = -sind * 200.0;
    me->spd[2] = 0;
    if (me->dmat[3] > 1440.0) {
        me->life = 150;
        me->runme = CHUNK_RunStreamer;
        ntarg = 0;
        for (pass = 0; pass < 2; ++pass) {
            if (!pass) al = me->arena->alive_alien;
            else if (me->arena != damp_loc.arena) al = damp_loc.arena->alive_alien;
            else if (damp_loc.arenashow && !damp_loc.mat_loading) al = damp_loc.arenashow->alive_alien;
            else break;
            for (; al; al = al->next) {
                if (!al->alive || (al->flags & 0x30)) continue;
                newstr = ++ntarg == 1 ? me : CHUNK_SpawnStreamer(me);
                if (!newstr) break;
                STR(newstr)->target = al;
            }
        }
        return 0;
    }
    return 0;
}

static int CHUNK_RunStreamer(chunk *me)
{
    Point3D end, start, alpos, inter;
    BspNode *hit;
    alien_data *alien, *next;
    float normal_impulse, xdif, ydif, avpn;
    damp_loc.activepowerup = 1;
    end.x = me->spd[0] * g_timing.g_frame_dt + (start.x = me->mat[3]);
    end.y = me->spd[1] * g_timing.g_frame_dt + (start.y = me->mat[7]);
    end.z = me->spd[2] * (double)g_timing.g_frame_dt + (start.z = me->mat[11]);
    hit = CHUNK_CheckMoveAndChangeArenas(me, &start, &end, &inter);
    if (hit) {
        normal_impulse = -2.0 * (hit->pln.A*me->spd[0] + hit->pln.B*me->spd[1] + hit->pln.C*me->spd[2]);
        me->spd[0] += normal_impulse * hit->pln.A;
        me->spd[1] += normal_impulse * hit->pln.B;
        me->spd[2] += normal_impulse * hit->pln.C;
        if (normal_impulse < 0) {
            end.x = inter.x - hit->pln.A * 0.1;
            end.y = inter.y - hit->pln.B * 0.1;
            end.z = inter.z - hit->pln.C * 0.1;
        } else {
            end.x = inter.x + hit->pln.A * 0.1;
            end.y = inter.y + hit->pln.B * 0.1;
            end.z = inter.z + hit->pln.C * 0.1;
        }
    }
    me->mat[3] = end.x;
    me->mat[7] = end.y;
    me->mat[11] = end.z;
    for (alien = me->arena->alive_alien; alien; alien = next) {
        next = alien->next;
        if (!alien->alive || !alien->hitpts || (alien->flags & 16) ||
            (alien->flags & 32)) continue;
        if (end.x < alien->bbox.min.x || end.x > alien->bbox.max.x) continue;
        if (end.y < alien->bbox.min.y || end.y > alien->bbox.max.y) continue;
        if (end.z < alien->bbox.min.z || end.z > alien->bbox.max.z) continue;
        alpos.x = (alien->bbox.min.x + alien->bbox.max.x) * 0.5;
        alpos.y = (alien->bbox.min.y + alien->bbox.max.y) * 0.5;
        alpos.z = (alien->bbox.min.z + alien->bbox.max.z) * 0.5;
        xdif = alpos.x - damp_loc.pos.x;
        ydif = alpos.y - damp_loc.pos.y;
        avpn = atand2pos(ydif, xdif);
        if (alien->hitpts < 65000) alien->hitpts -= g_timing.ticks * 2;
        alien->hitPart = -1;
        alien->hitAngle = avpn;
        alien->hitPitch = 0;
        if (alien->hitpts <= 0) {
            stats_registeralienkill(alien);
            destroy_alien(alien, &alpos, avpn + 180);
        }
        me->life -= g_timing.ticks; /* Charge per eligible intersection and again after the loop. */
    }
    me->life -= g_timing.ticks;
    if (me->life <= 0) return 1;
    STREAMER_Update(STR(me)->stream);
    start.x = me->spd[0] * 30;
    start.y = me->spd[1] * 30;
    start.z = me->spd[2] * 30;
    if (FAN_Check(me->arena, &end, &start, 8)) {
        me->spd[0] = start.x * (1.0f/30);
        me->spd[1] = start.y * (1.0f/30);
        me->spd[2] = start.z * (1.0f/30);
    }
    if (STR(me)->target && STR(me)->target->hitpts > 0) {
        float len;
        alien = STR(me)->target;
        alpos.x = (alien->bbox.min.x + alien->bbox.max.x) * 0.5;
        alpos.y = (alien->bbox.min.y + alien->bbox.max.y) * 0.5;
        alpos.z = (alien->bbox.min.z + alien->bbox.max.z) * 0.5;
        start.x = alpos.x - end.x;
        start.y = alpos.y - end.y;
        start.z = alpos.z - end.z;
        len = start.x*start.x + start.y*start.y + start.z*start.z;
        if (len > 0 && len != 1.0) {
            len = 1.0 / sqrt(len);
            start.x *= len;
            start.y *= len;
            start.z *= len;
        }
        me->spd[0] = me->spd[0]*0.9 + start.x*200.0*0.1;
        me->spd[1] = me->spd[1]*0.9 + start.y*200.0*0.1;
        me->spd[2] = me->spd[2]*0.9 + start.z*200.0*0.1;
    } else {
        STR(me)->target = 0;
    }
    return 0;
}

extern void STREAMER_Draw3(struct streamer *, float *);

void CHUNK_DrawStreamer(struct bsp_object *obj)
{
    STREAMER_Draw3(obj->owner.debris->data.streamer.streamer, VIEW.orth_mat[0]);
}

extern struct BspNode *intersect_bsp(Point3D *, Point3D *, struct BspNode *,
                                     Triangle *, Point3D *, Point3D *);
extern arena_struct *check_connect(arena_struct *, Point3D *, Point3D *);
/* Follows the object from arena to arena. */
static struct BspNode *CHUNK_CheckMoveAndChangeArenas(chunk *me, Point3D *start,
                                              Point3D *end, Point3D *inter)
{
    arena_struct *arena = me->arena;
    struct BspNode *hit; /* Test the owner, then the active alternatives. */
    hit = intersect_bsp(start, end, arena->nodes, arena->tris, arena->verts, inter);
    if (!hit && me->arena != damp_loc.arena) {
        arena = damp_loc.arena;
        hit = intersect_bsp(start, end, arena->nodes, arena->tris, arena->verts, inter);
    }
    if (!hit && damp_loc.arenashow && !damp_loc.mat_loading && me->arena != damp_loc.arenashow) {
        arena = damp_loc.arenashow;
        hit = intersect_bsp(start, end, arena->nodes, arena->tris, arena->verts, inter);
    }
    if (hit) {
        if (arena != me->arena)
            me->newarena = arena;
        return hit;
    }
    me->newarena = check_connect(me->arena, start, end); /* No arena reported a BSP hit. */
    return 0;
}
