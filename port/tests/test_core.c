/* mdk-core tests. With a data folder as argument, also reads the real MISC\OPTIONS.BNI.
 *
 *   test_core [DATA_DIR] */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "core/bni.h"
#include "core/bytes.h"
#include "core/files.h"
#include "core/picture.h"

static int failures;

#define CHECK(c) do { if (!(c)) { printf("FAIL %s:%d: %s\n", __FILE__, __LINE__, #c); failures++; } } while (0)

static void put32(uint8_t *p, uint32_t v)
{
    p[0] = (uint8_t)v; p[1] = (uint8_t)(v >> 8); p[2] = (uint8_t)(v >> 16); p[3] = (uint8_t)(v >> 24);
}

/* A two-entry archive: "A" (3 bytes) and "LONGNAME1234" (a 12-character name without NUL, 2 bytes). */
static void test_synthetic_archive(void)
{
    enum { TABLE = 4 + 2 * 16, ARCHIVE = TABLE + 5 };
    uint8_t *file = calloc(1, 4 + ARCHIVE);
    MdkArchive a;
    size_t size = 0;
    const uint8_t *e;
    put32(file, ARCHIVE);
    put32(file + 4, 2);
    memcpy(file + 8, "A", 1);
    put32(file + 8 + 12, TABLE);
    memcpy(file + 24, "LONGNAME1234", 12);
    put32(file + 24 + 12, TABLE + 3);
    memcpy(file + 4 + TABLE, "xyzpq", 5);

    CHECK(mdk_bni_parse(&a, file, 4 + ARCHIVE));
    CHECK(a.count == 2);
    e = mdk_bni_find(&a, "A", &size);
    CHECK(e && size == 3 && memcmp(e, "xyz", 3) == 0);
    e = mdk_bni_find(&a, "LONGNAME1234", &size);
    CHECK(e && size == 2 && memcmp(e, "pq", 2) == 0);
    CHECK(!mdk_bni_find(&a, "a", NULL));             /* exact, like strmatch */
    CHECK(!mdk_bni_find(&a, "LONGNAME12345", NULL)); /* longer than a name */

    put32(file, ARCHIVE + 1);                         /* size word disagrees with the file */
    CHECK(!mdk_bni_parse(&a, file, 4 + ARCHIVE));
    put32(file, ARCHIVE);
    put32(file + 24 + 12, ARCHIVE + 1);               /* offset past the end */
    CHECK(!mdk_bni_parse(&a, file, 4 + ARCHIVE));
    put32(file + 24 + 12, TABLE - 1);                 /* offsets out of order */
    CHECK(!mdk_bni_parse(&a, file, 4 + ARCHIVE));
    free(file);
}

static void test_picture(void)
{
    uint8_t data[772 + 6] = { 0 };
    MdkPicture p;
    data[768] = 3; data[770] = 2;
    CHECK(mdk_picture_parse(&p, data, sizeof data) && p.width == 3 && p.height == 2 && p.pixels == data + 772);
    CHECK(!mdk_picture_parse(&p, data, sizeof data - 1));
    CHECK(!mdk_picture_parse(&p, NULL, 0));
}

static void test_bytes(void)
{
    const uint8_t b[4] = { 0x78, 0x56, 0x34, 0x12 };
    CHECK(mdk_u16le(b) == 0x5678);
    CHECK(mdk_u32le(b) == 0x12345678u);
}

/* The GOG copy: OPTIONS.BNI holds MDKOPT, INTRO1A and MAINSONG; MDKOPT is the 600x360 menu background. */
static void test_game_data(const char *dir)
{
    char err[512];
    MdkArchive a;
    MdkPicture p;
    size_t size = 0;
    const uint8_t *e;
    CHECK(mdk_files_set_root(dir, err, sizeof err));
    CHECK(mdk_bni_load(&a, "misc/options.bni")); /* any separator and case */
    mdk_bni_free(&a);
    CHECK(mdk_bni_load(&a, "MISC\\OPTIONS.BNI"));
    CHECK(a.count == 3);
    e = mdk_bni_find(&a, "MDKOPT", &size);
    CHECK(mdk_picture_parse(&p, e, size));
    CHECK(p.width == 600 && p.height == 360 && size == 772 + 600 * 360);
    CHECK(mdk_bni_find(&a, "INTRO1A", NULL) && mdk_bni_find(&a, "MAINSONG", NULL));
    mdk_bni_free(&a);
}

int main(int argc, char **argv)
{
    test_bytes();
    test_synthetic_archive();
    test_picture();
    if (argc > 1)
        test_game_data(argv[1]);
    printf("%s\n", failures ? "FAILED" : "OK");
    return failures != 0;
}
