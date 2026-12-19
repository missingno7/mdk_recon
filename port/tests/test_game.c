/* Unit tests for native data and assembly replacements. No platform or GPU. */
#include "bsp.h"
#include "inasm.h"
#include "inasm_pc.h"
#include "level.h"
#include "flic.h"
#include "mdkfile.h"
#include "setupob.h"
#include "game/save_records.h"
#include "mdkmem.h"
#include "game/movie/mve_internal.h"
#include "game/movie/mve_player.h"
#include "core/bytes.h"
#include <stdio.h>
#include <stdlib.h>

#define CHECK(expr) do { if (!(expr)) { \
    fprintf(stderr, "%s:%d: %s\n", __FILE__, __LINE__, #expr); exit(1); \
} } while (0)

void *MemAllocMsg(unsigned long n, char *tag, char *file, unsigned short line)
{
    (void)tag;
    (void)file;
    (void)line;
    void *p = malloc(n);
    CHECK(p);
    return p;
}

static void test_math(void)
{
    Point3D a = {1, 2, 3}, b = {4, 5, 6};
    float m[12] = {2,0,0,1, 0,3,0,2, 0,0,4,3};
    inasm_MAT_cross(&a, &b, &a);
    CHECK(a.x == -3 && a.y == 6 && a.z == -3);
    inasm_MAT_vecmult34(m, &a, &a);
    CHECK(a.x == -5 && a.y == 20 && a.z == -9);
    unsigned mode = inasm_fnstcw();
    CHECK(inasm_fistp(3.75f) == 4);
    inasm_fp_truncate();
    CHECK(inasm_fistp(-3.75f) == -3);
    inasm_fldcw(mode);
    unsigned short row[4] = {0}, palette[] = {7, 42, 17};
    inasm_remap_row(row, (byte[]){2, 1, 0}, 3, palette);
    CHECK(row[0] == 17 && row[1] == 42 && row[2] == 7 && !row[3]);
}

Triangle floorFace;
Plane3D floorPlane;
int num_arenas;
arena_struct *arena_list;
int cmi_bytes;
byte *command_table;

static void test_records(void)
{
    static arena_struct arenas[2];
    static byte commands[256];
    arena_list = arenas;
    cmi_bytes = sizeof commands;
    command_table = commands;
    num_arenas = 2;
    byte buffer[814] = {0};
    SaveRecord r = {buffer, 0, 1};
    alien_data a = {0}, b = {0};
    alien_data commander = {.saveId = 123};
    a.pos.x = 2.5f;
    a.minsx = 21;
    a.rmat[11] = -3.0f;
    a.pathidx = 4.5f;
    a.lastpos.y = 7.0f;
    a.timers[4] = -2;
    a.limitbox.max.z = 17.0f;
    a.stuckcnt = 3;
    a.stuckdcnt = 11;
    a.stuckdiff.x = 0.5f;
    a.detached_parts = 0x80000001u;
    a.arena = arenas + 1;
    a.flags = 0x100000;
    a.commander = &commander;
    a.door.otherArena = arenas;
    a.door.radius = 1.5f;
    a.door.flags = 61;
    a.door.delay = 75;
    a.door.hideOpen = 17;
    a.commands[3] = (char *)commands + 243;
    record_alien(&r, &a);
    /* These offsets belong to the packed 814-byte PC record. */
    CHECK(mdk_u32le(buffer + 100) == 21 && mdk_u16le(buffer + 628) == 0xfffe);
    CHECK(buffer[672] == 3 && buffer[673] == 11 && mdk_u32le(buffer + 716) == 0x80000001u);
    CHECK(mdk_u32le(buffer + 96) == 1126 && mdk_u32le(buffer + 312) == 123);
    CHECK(mdk_u32le(buffer + 802) == 243 && mdk_u32le(buffer + 810) == 17);
    r.reading = 1;
    record_alien(&r, &b);
    CHECK(b.pos.x == 2.5f && b.minsx == 21 && b.rmat[11] == -3.0f);
    CHECK(b.pathidx == 4.5f && b.lastpos.y == 7.0f && b.timers[4] == -2);
    CHECK(b.limitbox.max.z == 17.0f && b.stuckcnt == 3 && b.stuckdcnt == 11);
    CHECK(b.stuckdiff.x == 0.5f && b.detached_parts == 0x80000001u);
    CHECK(r.valid && b.arena == arenas + 1 && b.newarena == NULL && b.commander_id == 123);
    CHECK(b.door.otherArena == arenas && b.door.radius == 1.5f && b.door.flags == 61 && b.door.delay == 75);
    CHECK(b.door.hideOpen == 17 && b.commands[3] == a.commands[3]);
    put32(buffer + 96, 1127);
    record_alien(&r, &b);
    CHECK(!r.valid);
    r.valid = 1;
    put32(buffer + 96, 1126);
    put32(buffer + 802, 256);
    record_alien(&r, &b);
    CHECK(!r.valid);
    r.valid = 1;
    r.reading = 0;
    arenas[0].alive_alien = &commander;
    a.flags = 0x40000806;
    a.cow.target = &commander.pos;
    a.cow.delay = 0.5f;
    record_alien(&r, &a);
    r.reading = 1;
    record_alien(&r, &b);
    CHECK(r.valid && b.cow.target_id == 123 && b.cow.delay == 0.5f);
    r.reading = 0;
    Damp d = {0}, e = {0};
    d.lockalien = &commander;
    d.teleport.newarena = arenas + 1;
    d.current_arena = arenas;
    d.standface = &floorFace;
    record_damp(&r, &d);
    r.reading = 1;
    record_damp(&r, &e);
    CHECK(r.valid && e.current_arena == arenas && e.lockalien_id == 123);
    CHECK(e.teleport.newarena == arenas + 1 && e.standface == &floorFace);
    command_table = NULL;
    arenas[0].alive_alien = NULL;
}

static void test_world(const char *root)
{
    char path[1024];
    byte header[36];
    snprintf(path, sizeof path, "%s/TRAVERSE/LEVEL7/LEVEL7O.MTO", root);
    FILE *f = fopen(path, "rb");
    CHECK(f && fread(header, 1, sizeof header, f) == sizeof header);
    CHECK(!fseek(f, mdk_u32le(header + 32), SEEK_SET));
    CHECK(fread(header, 1, 4, f) == 4);
    unsigned size = mdk_u32le(header);
    byte *data = malloc(size);
    CHECK(data && fread(data, 1, size, f) == size);
    fclose(f);
    int nn, nt, nv, nm;
    char *names;
    BspNode *nodes;
    Triangle *tris;
    Point3D *verts;
    byte *pvs;
    arena_parse_world(data + mdk_u32le(data + 8), &nn, &nt, &nv, &nm, &names,
                      &nodes, &tris, &verts, &pvs);
    CHECK(nn > 0 && nt > 0 && nv > 0 && nm > 0 && names);
    CHECK(pvs < data + size);
    for (int i = 0; i < nn; ++i) {
        CHECK(nodes[i].pospvs >= pvs && nodes[i].pospvs < data + size);
        CHECK(nodes[i].negpvs >= pvs && nodes[i].negpvs < data + size);
    }
    for (int i = 0; i < nt; ++i)
        CHECK(tris[i].t1 < nv && tris[i].t2 < nv && tris[i].t3 < nv);
    free(nodes);
    free(data);
}

/* Verify the geometry before any render allocations or material binding. */
char diagnostic_buffer[256];
void debug_error(const char *msg) { fprintf(stderr, "%s\n", msg); exit(1); }
void alloc_enemy(badguy *enemy) { CHECK(enemy->objlist); }
void fix_mat_lookup_err(int count, char *names, matdef ***result)
{
    CHECK(count >= 0 && names && result);
}
void MakeBBox(BoundBox *box, Point3D *verts, int count)
{
    CHECK(box && verts && count >= 0);
}

static void test_models(const char *root)
{
    char path[1024];
    byte header[4];
    snprintf(path, sizeof path, "%s/TRAVERSE/LEVEL7/LEVEL7.CMI", root);
    FILE *f = fopen(path, "rb");
    CHECK(f && fread(header, 1, 4, f) == 4);
    unsigned size = mdk_u32le(header);
    byte *data = malloc(size);
    CHECK(data && fread(data, 1, size, f) == size);
    fclose(f);
    byte *table = data + 20;
    for (unsigned i = 0; i < mdk_u32le(data + 16); ++i)
        table += 1 + *table + 4;
    badguy models[80] = {0};
    unsigned count = mdk_u32le(table);
    CHECK(count && count <= 80);
    setup_all_ob(data, table, 80, models);
    int decoded = 0;
    for (unsigned i = 0; i < count; ++i) {
        if (models[i].overlaid) continue;
        CHECK(models[i].numobjs > 0);
        for (int j = 0; j < models[i].numobjs; ++j) {
            Object *obj = &models[i].objlist[j];
            for (int k = 0; k < obj->ntris; ++k) {
                Triangle t = obj->tris[k];
                CHECK(t.t1 < obj->nverts && t.t2 < obj->nverts && t.t3 < obj->nverts);
                ++decoded;
            }
        }
        free(models[i].objlist);
    }
    CHECK(decoded > 0);
    free(data);
}

void *memblock_level(int size) { return malloc(size); }
byte *memblock_overlay(int size) { return memblock_level(size); }
FILE *mdk_fopen_cd(const char *path, char *mode) { return fopen(path, mode); }
void write_palette(int first, int count, byte *rgb)
{
    CHECK(first >= 0 && first + count <= 256 && rgb);
}

static void test_flic(const char *root)
{
    char path[1024];
    snprintf(path, sizeof path, "%s/MISC/FLIC/MDKEND.FLC", root);
    /* finish.c plays this file from memory. Frames 218-231 exceed the
     * streaming decoder's 128 KiB scratch buffer. */
    FILE *stream = mdk_fopen_cd(path, "rb");
    CHECK(stream && !fseek(stream, 0, SEEK_END));
    long length = ftell(stream);
    CHECK(length > 0 && !fseek(stream, 0, SEEK_SET));
    byte *data = memblock_level(length);
    CHECK(data && fread(data, length, 1, stream) == 1);
    fclose(stream);
    FLIC f = {0};
    CHECK(FLIC_OpenMem(data, &f, 0) == 0);
    CHECK(f.nframes == 316 && f.width == 600 && f.height == 360);
    f.pixels = calloc(f.height, f.width);
    f.pitch = f.width;
    CHECK(f.pixels);
    while (!FLIC_IsDone(&f))
        CHECK(FLIC_NextFrame(&f) == 0);
    printf("FLC ended after %u frames\n", f.curframe);
    FLIC_Close(&f);
    FLIC_FreeTempMemory();
    free(f.pixels);
    free(data);
}

/* Minimal in-memory surfaces implement the original movie callbacks. */
typedef struct {
    IDirectDrawSurface surface;
    byte pixels[];
} TestSurface;

static DWORD release(IDirectDrawSurface *surface)
{
    free(surface);
    return 0;
}

static HRESULT lock(IDirectDrawSurface *surface, MovieRect *rect, DDSURFACEDESC *desc,
                    DWORD flags, void *event)
{
    (void)rect;
    (void)flags;
    (void)event;
    desc->lpSurface = ((TestSurface *)surface)->pixels;
    return DD_OK;
}

static HRESULT unlock(IDirectDrawSurface *surface, void *pixels)
{
    (void)surface;
    (void)pixels;
    return DD_OK;
}

static HRESULT create(IDirectDraw *draw, DDSURFACEDESC *desc,
                      IDirectDrawSurface **out, void *unused)
{
    static const MovieSurfaceVtable ops = {.Release = release, .Lock = lock, .Unlock = unlock};
    (void)draw;
    (void)unused;
    TestSurface *t = calloc(1, sizeof *t + desc->width * desc->height);
    CHECK(t);
    t->surface.lpVtbl = &ops;
    *out = &t->surface;
    return DD_OK;
}

unsigned time_ms(void)
{
    static unsigned now;
    return ++now;
}

static void *allocate(unsigned size) { return malloc(size); }
static int read_movie_data(void *stream, void *data, unsigned size)
{
    return fread(data, 1, size, stream) == size;
}

static void test_movie(const char *root)
{
    static const MovieDrawVtable ops = {.CreateSurface = create};
    IDirectDraw draw = {&ops};
    char path[1024];
    snprintf(path, sizeof path, "%s/MISC/FLIC/MDKBZK.MVE", root);
    FILE *f = fopen(path, "rb");
    CHECK(f);
    movie_memory(allocate, free);
    movie_video(&draw);
    movie_io(read_movie_data);
    movie_mode(640, 480, 640, 0, 0, 0, 0, NULL, NULL);
    CHECK(rmprepmovie(f, -1, -1, 0) == 0);
    int result;
    do result = rmstepmovie(); while (!result);
    printf("Movie ended with %d after %u frames\n", result, movie_frames_shown);
    CHECK(result == -1 && movie_frames_shown == 3128);
    rmendmovie();
    fclose(f);
}

int main(int argc, char **argv)
{
    test_math();
    test_records();
    if (argc > 1) {
        test_world(argv[1]);
        test_models(argv[1]);
        test_flic(argv[1]);
        test_movie(argv[1]);
    }
    return 0;
}
