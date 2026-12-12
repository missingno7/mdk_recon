/* Inferred path main/loadmto.c from the TU map. No retail source path in this range. */
#include "namedfile.h"
#include "mdkmem.h"

#include "overlay.h"

static int mto_size;
static int overlay_bytes_remaining;
DirectoryEntry *g_mto_directory;
FILE *g_mto_file;
static byte *g_mto_buffer_cursor;
byte *g_arena_buffer;
int g_mto_arena_count;

/* UNRESOLVED: boundary needs review */
FILE *mto_file(void)
{
    return g_mto_file;
}

void mto_open(char *name, char *alias)
{
    g_mto_file = OpenNamedScratch(name, alias, "rb");
    if (!g_mto_file)
        fatal_open_error(name);
    fseek(g_mto_file, 20, SEEK_CUR);
    if (fread(&g_mto_arena_count, sizeof(int), 1, g_mto_file) != 1)
        fatal_read_error(name);
    g_mto_directory = (DirectoryEntry *)mem_alloc(g_mto_arena_count * sizeof(DirectoryEntry));
    if (fread(g_mto_directory, sizeof(DirectoryEntry), g_mto_arena_count, g_mto_file)
            != g_mto_arena_count)
        fatal_read_error(name);
    g_arena_buffer = NULL;
    mto_size = 0;
    overlay_bytes_remaining = 0;
}

void mto_alloc_arena_buffer(void)
{
    int i, largest = 0;

    for (i = 0; i < g_mto_arena_count; i++) {
        fseek(g_mto_file, g_mto_directory[i].offset, SEEK_SET);
        if (fread(&mto_size, sizeof(int), 1, g_mto_file) != 1)
            fatal_read_error("overlay");
        if (mto_size > largest)
            largest = mto_size;
    }
    g_arena_buffer = AllocMto(largest);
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

void mto_begin_arena(char *name)
{
    int i;
    char message[80];

    for (i = 0; i < g_mto_arena_count; i++) {
        if (match_name(name, g_mto_directory[i].name, 8))
            break;
    }
    if (i == g_mto_arena_count) {
        sprintf(message, "No overlay data for %s", name);
        debug_error(name);  /* Retail passes the name despite formatting message. */
        mto_size = 0;
        overlay_bytes_remaining = 0;
        return;
    }
    fseek(g_mto_file, g_mto_directory[i].offset, SEEK_SET);
    if (fread(&mto_size, sizeof(int), 1, g_mto_file) != 1)
        fatal_read_error(name);
    g_mto_buffer_cursor = g_arena_buffer;
    overlay_bytes_remaining = mto_size;
}

int mto_remaining(void)
{
    return overlay_bytes_remaining;
}

int mto_load_arena_chunk(void)
{
    int count;

    if (overlay_bytes_remaining <= 0)
        return 0;
    count = overlay_bytes_remaining > 32768 ? 32768 : overlay_bytes_remaining;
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
