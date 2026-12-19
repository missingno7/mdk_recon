/* Inferred path main/bni.c from the TU map. No retail source path in this range. */
#include "archive.h"
#include "mdkmem.h"

#define BNI_PREFIX_BYTES 4

#ifdef MDK_NATIVE
#include <string.h>
/* An output slot may be a packed pointer in a caller's record. */
static void store_image(byte **out, byte *image)
{
    memcpy(out, &image, sizeof image);
}
#else
#define store_image(out, image) (*(out) = (image))
#endif

#pragma pack(1)
typedef struct {
    char name[12];
    unsigned offset;
} BniEntry;
#pragma pack()

/* Entry pointers borrow this archive allocation. Opening another archive switches the base, and level
 * reset reclaims the old storage. */
static byte *archive;

void open_archive(char *name)
{
    readBinAlloc(name, &archive, (Allocate)memblock_level);
}

void open_local_archive(char *name)
{
    read_bin_file_hd_mem(name, &archive, (Allocate)memblock_level);
}

void binfile_init_level(char *name)
{
    read_bin_file_level_mem(name, &archive, (Allocate)memblock_level);
}

void binfile_finit(void)
{
    archive = 0;
}

byte *binfile_check(char *name)
{
    /* Archive names must terminate in their 12-byte fields. The entry offset is trusted. */
    int count = *(int *)archive;
    BniEntry *entry = (BniEntry *)(archive + 4);

    while (count-- > 0) {
        if (strmatch(name, entry->name)) {
            unsigned offset = entry->offset;
            return archive + offset;
        }
        entry++;
    }
    return 0;
}

byte *binfile_find(char *name)
{
    byte *data = binfile_check(name);
    if (data)
        return data;
    data_find_error(name);
    return 0;
}

void binfile_get_raw(char *name, byte **data)
{
    store_image(data, binfile_find(name));
}

void binfile_get_file(char *name, byte **data)
{
    store_image(data, binfile_find(name) + BNI_PREFIX_BYTES);
}

void binfile_get_abb(char *name, byte **pixels)
{
    store_image(pixels, binfile_find(name) + BNI_PREFIX_BYTES);
}

void binfile_get_bmsz(char *name, int *width, int *height, int *size, byte **pixels)
{
    unsigned short *header = (unsigned short *)binfile_find(name);

    *width = *header++;
    *height = *header++;
    store_image(pixels, (byte *)header);
    *size = *width * *height;
}
