#include "mdkfile.h"
#include "mdkmem.h"
#include "3d_snd2.h"
#include "traverse.h"

#define STREAM_SIZE 512000
#define CHUNK_SIZE(n) ((n) > 65536 ? 63336 : (n)) /* The short block size above 65536 is intentional. */

/* The in-memory directory follows a 16-byte header and a count.
 * The streamed file also has a leading size word. Its directory offsets
 * are relative to the byte after that word.
 */
#pragma pack(1)
typedef struct {
    char name[12];
    unsigned short flags, volume;
    int offset, size;
} SoundEntry;
typedef struct {
    char header[16];
    int count;
    SoundEntry entries[1];
} SoundSet;
#pragma pack()

#include "mdkio.h"
#include "level.h"
extern void LevelFree(void *, char *, unsigned short);
extern byte *memblock_corridor(int size);
extern void FreeCorridor(byte *);

extern void bsp_reset_visibility(arena_struct *arena, int allorupdate);
extern void calc_arena_bbox(arena_struct *arena);

void sound_free_base0(void);
void sound_free_overlay(void);

/* The menu bank owns a separate allocation. Traverse and level
 * sounds share the level allocator and only need their state reset.
 */
static byte *misc_data = NULL;
static byte *traverse_data = NULL;
static byte *level_data = NULL;
static SoundEntry *misc_sounds;
static SoundEntry *traverse_sound_list;
static SoundEntry *level_sound_list;
static int misc_sound_count;
static int traverse_nsounds;
static int level_sound_count;

/* Two samples share one contiguous buffer. read_ptr advances as the
 * pending byte counts decrease. The track pointers keep their bases
 * for registration when the reads finish.
 */
static byte *stream_buffer = NULL;
static FILE *stream_file = NULL;
static int index1 = -1, left1 = 0;
static int index2 = -1, left2 = 0;
static SoundEntry *stream_sound_table;
static int stream_sound_count;
static byte *track1;
static byte *track2;
static byte *read_ptr;

/* Arena records refer to samples by handle. The optional output
 * array advances once per record even if SOUND_Load fails.
 */
void sound_unload_set(int count, ssam **samples)
{
    int i;
    for (i = 0; i < count; i++, samples++)
        if (*samples)
            SOUND_UnLoad(*samples);
}

void sound_load_set(int count, byte *data, SoundEntry *entry, ssam **samples)
{
    int i;
    ssam *sample;

    for (i = 0; i < count; i++) {
        sample = SOUND_Load(entry[i].name, (Wave *)(data + entry[i].offset), entry[i].volume, entry[i].flags);
        if (samples)
            *samples++ = sample;
    }
}

/* MDKSOUND.SNI contains the sounds used by the options menu. */
void sound_load_base0_cd(char *name)
{
    int i;

    sound_free_base0();
    read_bin_file_cd(name, &misc_data);
    misc_sound_count = ((SoundSet *)misc_data)->count;
    misc_sounds = ((SoundSet *)misc_data)->entries;
    for (i = 0; i < misc_sound_count; i++) {
        SoundEntry *s = &misc_sounds[i];

        SOUND_Load(s->name, (Wave *)(misc_data + s->offset),
                 s->volume, s->flags);
    }
}

/* TRAVERSE.sni is loaded once for the traversal. */
void sound_load_base1_level(char *name)
{
    int i;

    traverse_data = NULL;
    traverse_nsounds = 0;
    read_bin_file_level_mem(name, &traverse_data, (Allocate)memblock_level);
    traverse_nsounds = ((SoundSet *)traverse_data)->count;
    traverse_sound_list = ((SoundSet *)traverse_data)->entries;
    for (i = 0; i < traverse_nsounds; i++) {
        SoundEntry *s = &traverse_sound_list[i];

        SOUND_Load(s->name, (Wave *)(traverse_data + s->offset),
                 s->volume, s->flags);
    }
}

/* The level bank can also contain non-audio records. */
void sound_load_base2_levelx(char *name, char *base)
{
    int i;

    level_data = NULL;
    level_sound_count = 0;
    read_bin_file_levelx_mem(name, base, &level_data, (Allocate)memblock_level);
    level_sound_count = ((SoundSet *)level_data)->count;
    level_sound_list = ((SoundSet *)level_data)->entries;
    for (i = 0; i < level_sound_count; i++) {
        SoundEntry *s = &level_sound_list[i];

        if (!(s->flags & SOUND_NON_AUDIO))
            SOUND_Load(s->name, (Wave *)(level_data + s->offset),
                     s->volume, s->flags);
    }
}

/* Level records with the high flag set carry other data. Skip the
 * length word before returning the payload.
 */
void sound_get_binfile_abb(char *name, byte **out)
{
    int i;

    for (i = 0; i < level_sound_count; i++) {
        if ((level_sound_list[i].flags & 0x8000) && strmatch(name, level_sound_list[i].name)) {
            *out = level_data + level_sound_list[i].offset + 4;
            return;
        }
    }
    *out = NULL;
}

/* Keep the directory resident while loading samples and corridors. */
void sound_load_ovinit(char *name, char *alias)
{
    sound_free_overlay();
    stream_file = mdk_fopen_levelo(name, alias, "rb");
    if (!stream_file)
        file_open_error(name);

    /* The leading size is discarded. The next read reuses the
     * variable for the actual number of directory entries.
     */
    if (fread(&stream_sound_count, sizeof(int), 1, stream_file) != 1)
        file_io_error(name);
    fseek(stream_file, 16, SEEK_CUR);
    if (fread(&stream_sound_count, sizeof(int), 1, stream_file) != 1)
        file_io_error(name);

    stream_sound_table = memblock_level(
        stream_sound_count * sizeof(SoundEntry));
    if (fread(stream_sound_table, sizeof(SoundEntry), stream_sound_count,
              stream_file) != stream_sound_count)
        file_io_error(name);

    stream_buffer = memblock_level(STREAM_SIZE);
}





void sound_free_base0(void)
{
    if (misc_data)
        LevelFree(misc_data, SOURCE, __LINE__);
    misc_data = NULL;
    misc_sound_count = 0;
}

void sound_unload_free_base0(void)
{
    int i;
    ssam *sample;

    for (i = 0; i < misc_sound_count; i++) {
        sample = SOUND_Lookup(misc_sounds[i].name);
        if (sample)
            SOUND_UnLoad(sample);
    }
    sound_free_base0();
}

void sound_free_base1(void)
{
    traverse_data = NULL;
    traverse_nsounds = 0;
}

void reset_level_sounds(void)
{
    level_data = NULL;
    level_sound_count = 0;
}

void sound_free_overlay(void)
{
    if (stream_file) {
        fclose(stream_file);
        stream_file = NULL;
        index1 = -1;
        index2 = -1;
    }
}

void sound_loadup_overlay(void)
{
    SoundEntry *s;
    if (index1 >= 0 && !left1) {
        s = &stream_sound_table[index1];
        SOUND_Load(s->name, (Wave *)track1, s->volume, s->flags);
    }
    if (index2 >= 0 && !left2) {
        s = &stream_sound_table[index2];
        SOUND_Load(s->name, (Wave *)track2, s->volume, s->flags);
    }
}

int sound_load_getleft(void)
{
    return left1 + left2;
}

void sound_load_ovarena(char *first, char *second)
{
    char message[100];
    int offset;

    if (!first) first = "";
    if (!second) second = "";
    for (index1 = 0; index1 < stream_sound_count; index1++)
        if (match_name(first, stream_sound_table[index1].name, 12))
            break;
    if (index1 == stream_sound_count) index1 = -1;
    for (index2 = 0; index2 < stream_sound_count; index2++)
        if (match_name(second, stream_sound_table[index2].name, 12))
            break;
    if (index2 == stream_sound_count) index2 = -1;
    track1 = stream_buffer;
    if (index1 >= 0)
        left1 = stream_sound_table[index1].size;
    else
        left1 = 0;
    track2 = stream_buffer + left1; /* Assumes the first track fits before checking the combined size. */
    if (index2 >= 0)
        left2 = stream_sound_table[index2].size;
    else
        left2 = 0;
    if (left1 + left2 > STREAM_SIZE) {
        sprintf(message, "Sounds %s,%s overflow buffersize", first, second);
        FatalError(message);
    } else if (left1 > 0) {
        offset = stream_sound_table[index1].offset;
        fseek(stream_file, offset + 4, SEEK_SET);
        read_ptr = track1;
    } else if (left2 > 0) {
        offset = stream_sound_table[index2].offset;
        fseek(stream_file, offset + 4, SEEK_SET);
        read_ptr = track2;
    }
}

int sound_load_ovmore(void)
{
    int size, offset;

    if (left1 > 0) {
        size = CHUNK_SIZE(left1);
        fread(read_ptr, 1, size, stream_file); /* Advance by the requested count. */
        read_ptr += size;
        left1 -= size;
        if (left1 > 0)
            return 1;
        if (left2 > 0) {
            offset = stream_sound_table[index2].offset;
            fseek(stream_file, offset + 4, SEEK_SET);
            read_ptr = track2;
            return 1;
        }
        sound_loadup_overlay();
        return 0;
    } else if (left2 > 0) {
        size = CHUNK_SIZE(left2);
        fread(read_ptr, 1, size, stream_file);
        read_ptr += size;
        left2 -= size;
        if (left2 > 0)
            return 1;
        sound_loadup_overlay();
    }
    return 0;
}

void corridor_overlay_load(arena_struct *arena)
{
    int i, left, size, offset;
    byte *data, *ptr;

    for (i = 0; i < stream_sound_count; i++)
        if (match_name(arena->name, stream_sound_table[i].name, 12))
            break;
    if (i == stream_sound_count)
        data_find_error(arena->name);
    left = stream_sound_table[i].size;
    offset = stream_sound_table[i].offset;
    fseek(stream_file, offset + 4, SEEK_SET);
    data = memblock_corridor(left);
    ptr = data;
    while (left > 0) {
        size = CHUNK_SIZE(left);
        fread(ptr, 1, size, stream_file);
        ptr += size;
        left -= size;
    }
    arena_parse_world(data, &arena->nnodes, &arena->ntris, &arena->nverts,
                      &arena->nmats, &arena->matnames, &arena->nodes, &arena->tris,
                      &arena->verts, &arena->pvs);
    bsp_reset_visibility(arena, 1);
    calc_arena_bbox(arena);
    if (left1 > 0) { /* Resume resets both positions and keeps the remaining-byte count. */
        offset = stream_sound_table[index1].offset;
        fseek(stream_file, offset + 4, SEEK_SET);
        read_ptr = track1;
    } else if (left2 > 0) {
        offset = stream_sound_table[index2].offset;
        fseek(stream_file, offset + 4, SEEK_SET);
        read_ptr = track2;
    }
}

void corridor_overlay_free(arena_struct *arena)
{
#ifdef MDK_NATIVE  /* The expanded BSP is separate from the overlay. */
    mem_free(arena->nodes, SOURCE, __LINE__);
    arena->nodes = NULL;
#endif
    FreeCorridor((byte *)arena->matnames - 4);
    arena->verts = NULL;
}
