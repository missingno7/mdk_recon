/* Opening of chunks.c. PS1 names with PC field sizes and packing. */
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

/* Frame origins for the built-in animations and the per-material cache. */
static TexUV slime_uvs[5][32];
static TexUV blituv[8][32];
static TexUV bubuvs[2][8];
static TexUV trail_texcoords[16];

static matdef slimemat[5];
static matdef bubmats[2];
static matdef trailmat;
static matdef blit_mat[8];
static int blit_mat_count;

matdef *CHUNK_FindBitmap(char *name, byte **ptr, int *dims)
{
    matdef *mat = find_main_material(name);

    if (mat) {
        dims[2] = mat->opts >> 16;
        dims[0] = mat->xsize;
        dims[1] = mat->ysize;
        *ptr = mat->bitmap;
    }
    return mat;
}
/* UNRESOLVED: unplaced CONST pool */
void CHUNK_Init(void)
{
    int i;

    /* Link consecutive records, then close the list at the sentinel. */
    chunks = mem_alloc(MAX_CHUNKS * sizeof(chunk));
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
/* UNRESOLVED: unplaced CONST pool */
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
    while ((ny - 1) * nx > dims[2])
        ny--;

    mat->xsize = nx * dims[0];
    mat->ysize = ny * dims[1];
    mat->opts = 1;
    mat->texture = 0;
    mat->lookup.uv = uv;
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
/* UNRESOLVED: needs CHUNK_BuildBlit_ */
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
/* UNRESOLVED: extent 196 != 200 */
matdef *CHUNK_GetBlit(char *name)
{
    matdef *mat = find_material(name);
    int dims[3];

    matdef *blit = mat->lookup.blit;

    /* Cache the generated material on the source texture. */
    if (!blit && mat->bitmap) {
        dims[0] = mat->xsize;
        dims[1] = mat->ysize;
        dims[2] = mat->opts >> 16;

        CHUNK_BuildBlit(&blit_mat[blit_mat_count], blituv[blit_mat_count],
                        mat->bitmap, dims);

        blit_mat[blit_mat_count].mmask2.uv = blituv[blit_mat_count];
        blit = mat->lookup.blit = &blit_mat[blit_mat_count++];
    }

    return blit;
}
/* Release each device texture before freeing its source bitmap. */
/* UNRESOLVED: unplaced CONST pool */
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
/* UNRESOLVED: needs CHUNK_ReleaseChunk_ */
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
/* UNRESOLVED: unplaced CONST pool */
void CHUNK_ReleaseChunk(chunk *me)
{
    if (me->flags & 4) {
        STREAMER_Free(me->data.streamer.streamer, 0);
    }

    if (me->flags & 2) {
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
extern void face_normal(Point3D *, Triangle *, Point3D *);

/* effect_spark */
/* UNRESOLVED: unplaced CONST pool */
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
    face_normal(me->data.chunk.verts, &me->data.chunk.tris[0], &me->data.chunk.normals[0]);
    me->data.chunk.tris[1].t1 = 0;
    me->data.chunk.tris[1].t2 = 3;
    me->data.chunk.tris[1].t3 = 2;
    face_normal(me->data.chunk.verts, &me->data.chunk.tris[1], &me->data.chunk.normals[1]);
    me->data.chunk.tris[2].t1 = 0;
    me->data.chunk.tris[2].t2 = 1;
    me->data.chunk.tris[2].t3 = 3;
    face_normal(me->data.chunk.verts, &me->data.chunk.tris[2], &me->data.chunk.normals[2]);
    me->data.chunk.tris[3].t1 = 1;
    me->data.chunk.tris[3].t2 = 2;
    me->data.chunk.tris[3].t3 = 3;
    face_normal(me->data.chunk.verts, &me->data.chunk.tris[3], &me->data.chunk.normals[3]);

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
/* Following neighbor, included for TU context. */
/* UNRESOLVED: extent 689 != 692 */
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
    me->data.chunk.tris[1].t1 = 0;
    me->data.chunk.tris[1].t2 = 2;
    me->data.chunk.tris[1].t3 = 1;
    me->data.chunk.tris[0].matindx = colour;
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
