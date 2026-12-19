/* Inferred path main/loadmto.c from the TU map. No retail source path in this range. */
#include "namedfile.h"
#include "mdkmem.h"

#include "overlay.h"

#define MTO_COUNT_OFFSET 20
#define MTO_READ_BYTES 32768

static int mto_size;
static int overlay_bytes_remaining;
DirectoryEntry *g_mto_directory;
FILE *g_mto_file;
static byte *g_mto_buffer_cursor;
byte *g_arena_buffer;
int g_mto_arena_count;

/* No caller in the image: the boundary is reviewed (D51), the name is ours. */
FILE *mto_file(void)
{
    return g_mto_file;
}

void load_overlay_init(char *name, char *alias)
{
    g_mto_file = mdk_fopen_levelo(name, alias, "rb");
    if (!g_mto_file)
        file_open_error(name);
    fseek(g_mto_file, MTO_COUNT_OFFSET, SEEK_CUR);
    if (fread(&g_mto_arena_count, sizeof(int), 1, g_mto_file) != 1)
        file_io_error(name);
    g_mto_directory = (DirectoryEntry *)memblock_level(g_mto_arena_count * sizeof(DirectoryEntry));
    if (fread(g_mto_directory, sizeof(DirectoryEntry), g_mto_arena_count, g_mto_file)
            != g_mto_arena_count)
        file_io_error(name);
    g_arena_buffer = NULL;
    mto_size = 0;
    overlay_bytes_remaining = 0;
}

void load_overlay_alloc(void)
{
    int i, largest = 0;

    for (i = 0; i < g_mto_arena_count; i++) {
        fseek(g_mto_file, g_mto_directory[i].offset, SEEK_SET);
        if (fread(&mto_size, sizeof(int), 1, g_mto_file) != 1)
            file_io_error("overlay");
        if (mto_size > largest)
            largest = mto_size;
    }
    g_arena_buffer = memblock_overlay(largest);
    mto_size = 0;
    overlay_bytes_remaining = 0;
}

void mto_close(void)
{
    fclose(g_mto_file);
    g_arena_buffer = NULL;
    mto_size = 0;
    overlay_bytes_remaining = 0;
}

void load_overlay(char *name)
{
    int i;
    char message[80];

    for (i = 0; i < g_mto_arena_count; i++) {
        if (match_name(name, g_mto_directory[i].name, 8))
            break;
    }
    /* The original formats the full diagnostic and passes only the arena name. */
    if (i == g_mto_arena_count) {
        sprintf(message, "No overlay data for %s", name);
        debug_error(name);  /* Retail passes the name despite formatting message. */
        mto_size = 0;
        overlay_bytes_remaining = 0;
        return;
    }
    fseek(g_mto_file, g_mto_directory[i].offset, SEEK_SET);
    if (fread(&mto_size, sizeof(int), 1, g_mto_file) != 1)
        file_io_error(name);
    g_mto_buffer_cursor = g_arena_buffer;
    overlay_bytes_remaining = mto_size;
}

int overlay_load_getleft(void)
{
    return overlay_bytes_remaining;
}

int mto_load_arena_chunk(void)
{
    int count;

    if (overlay_bytes_remaining <= 0)
        return 0;
    count = overlay_bytes_remaining > MTO_READ_BYTES ? MTO_READ_BYTES : overlay_bytes_remaining;
    /* The original updates both counters by the requested count even on a short read. Preserve the
     * accounting. */
    fread(g_mto_buffer_cursor, 1, count, g_mto_file);
    g_mto_buffer_cursor += count;
    overlay_bytes_remaining -= count;
    if (overlay_bytes_remaining > 0)
        return 1;
    return 0;
}

byte *mto_arena_buffer(void)
{
    return g_arena_buffer;
}
