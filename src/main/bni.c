/* Inferred path main/bni.c from the TU map. No retail source path in this range. */
#include "archive.h"
#include "mdkmem.h"

#pragma pack(1)
typedef struct {
    char name[12];
    unsigned offset;
} BniEntry;
#pragma pack()


static byte *archive;

void open_archive(char *name)
{
    readBinAlloc(name, &archive, (Allocate)mem_alloc);
}

void open_local_archive(char *name)
{
    readBinLocal(name, &archive, (Allocate)mem_alloc);
}

void bni_load(char *name)
{
    readBinLevel(name, &archive, (Allocate)mem_alloc);
}

void close_archive(void)
{
    archive = 0;
}

byte *resource_exists(char *name)
{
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

byte *require_resource(char *name)
{
    byte *data = resource_exists(name);
    if (data)
        return data;
    fatal_find_error(name);
    return 0;
}

void get_resource(char *name, byte **data)
{
    *data = require_resource(name);
}

void get_resource_data(char *name, byte **data)
{
    *data = require_resource(name) + 4;
}

void get_resource_pixels(char *name, byte **pixels)
{
    *pixels = require_resource(name) + 4;
}

void get_resource_image(char *name, int *width, int *height, int *size, byte **pixels)
{
    unsigned short *header = (unsigned short *)require_resource(name);

    *width = *header++;
    *height = *header++;
    *pixels = (byte *)header;
    *size = *width * *height;
}
