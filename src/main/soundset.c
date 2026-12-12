#include "mdkfile.h"
#include "mdkmem.h"
#include "3d_snd2.h"
#include "traverse.h"

#define STREAM_SIZE 512000
#define CHUNK_SIZE(n) ((n) > 65536 ? 63336 : (n))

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
extern void FreeLevel(void *, char *, unsigned short);
extern byte *AllocCorridor(int);
extern void FreeCorridor(byte *);

extern void setup_arena_bsp(arena_struct *, int);
extern void prepare_arena(arena_struct *);

void release_misc_data(void);
void close_sound_stream(void);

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
 * array advances once per record even if snd_load fails.
 */
void arena_free_sounds(int count, ssam **samples)
{
    int i;
    for (i = 0; i < count; i++, samples++)
        if (*samples)
            SOUND_Free(*samples);
}

void arena_register_sounds(int count, byte *data, SoundEntry *entry, ssam **samples)
{
    int i;
    ssam *sample;

    for (i = 0; i < count; i++) {
        sample = snd_load(entry[i].name, (Wave *)(data + entry[i].offset), entry[i].volume, entry[i].flags);
        if (samples)
            *samples++ = sample;
    }
}

/* MDKSOUND.SNI contains the sounds used by the options menu. */
void load_misc_sounds(char *name)
{
    int i;

    release_misc_data();
    readBin(name, &misc_data);
    misc_sound_count = ((SoundSet *)misc_data)->count;
    misc_sounds = ((SoundSet *)misc_data)->entries;
    for (i = 0; i < misc_sound_count; i++) {
        SoundEntry *s = &misc_sounds[i];

        snd_load(s->name, (Wave *)(misc_data + s->offset),
                 s->volume, s->flags);
    }
}

/* TRAVERSE.sni is loaded once for the traversal. */
void load_traverse_sounds(char *name)
{
    int i;

    traverse_data = NULL;
    traverse_nsounds = 0;
    readBinLevel(name, &traverse_data, (Allocate)mem_alloc);
    traverse_nsounds = ((SoundSet *)traverse_data)->count;
    traverse_sound_list = ((SoundSet *)traverse_data)->entries;
    for (i = 0; i < traverse_nsounds; i++) {
        SoundEntry *s = &traverse_sound_list[i];

        snd_load(s->name, (Wave *)(traverse_data + s->offset),
                 s->volume, s->flags);
    }
}

/* The level bank can also contain non-audio records. */
void load_level_sounds(char *name, char *base)
{
    int i;

    level_data = NULL;
    level_sound_count = 0;
    file_load_whole(name, base, &level_data, (Allocate)mem_alloc);
    level_sound_count = ((SoundSet *)level_data)->count;
    level_sound_list = ((SoundSet *)level_data)->entries;
    for (i = 0; i < level_sound_count; i++) {
        SoundEntry *s = &level_sound_list[i];

        if (!(s->flags & 0x8000))
            snd_load(s->name, (Wave *)(level_data + s->offset),
                     s->volume, s->flags);
    }
}

/* Level records with the high flag set carry other data. Skip the
 * length word before returning the payload.
 */
void find_level_data(char *name, byte **out)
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
void open_sound_stream(char *name, char *alias)
{
    close_sound_stream();
    stream_file = OpenNamedScratch(name, alias, "rb");
    if (!stream_file)
        fatal_open_error(name);

    /* The leading size is discarded. The next read reuses the
     * variable for the actual number of directory entries.
     */
    if (fread(&stream_sound_count, sizeof(int), 1, stream_file) != 1)
        fatal_read_error(name);
    fseek(stream_file, 16, SEEK_CUR);
    if (fread(&stream_sound_count, sizeof(int), 1, stream_file) != 1)
        fatal_read_error(name);

    stream_sound_table = (SoundEntry *)mem_alloc(
        stream_sound_count * sizeof(SoundEntry));
    if (fread(stream_sound_table, sizeof(SoundEntry), stream_sound_count,
              stream_file) != stream_sound_count)
        fatal_read_error(name);

    stream_buffer = mem_alloc(STREAM_SIZE);
}





void release_misc_data(void)
{
    if (misc_data)
        FreeLevel(misc_data, SOURCE, __LINE__);
    misc_data = NULL;
    misc_sound_count = 0;
}

void free_misc_sounds(void)
{
    int i;
    ssam *sample;

    for (i = 0; i < misc_sound_count; i++) {
        sample = sound_find(misc_sounds[i].name);
        if (sample)
            SOUND_Free(sample);
    }
    release_misc_data();
}

void reset_traverse_sounds(void)
{
    traverse_data = NULL;
    traverse_nsounds = 0;
}

void reset_level_sounds(void)
{
    level_data = NULL;
    level_sound_count = 0;
}

void close_sound_stream(void)
{
    if (stream_file) {
        fclose(stream_file);
        stream_file = NULL;
        index1 = -1;
        index2 = -1;
    }
}

void register_stream_sounds(void)
{
    SoundEntry *s;
    if (index1 >= 0 && !left1) {
        s = &stream_sound_table[index1];
        snd_load(s->name, (Wave *)track1, s->volume, s->flags);
    }
    if (index2 >= 0 && !left2) {
        s = &stream_sound_table[index2];
        snd_load(s->name, (Wave *)track2, s->volume, s->flags);
    }
}

int sound_bytes_left(void)
{
    return left1 + left2;
}

void start_sound_stream(char *first, char *second)
{
    char message[100];
    int offset;

    if (!first)
        first = "";
    if (!second)
        second = "";
    for (index1 = 0; index1 < stream_sound_count; index1++)
        if (match_name(first, stream_sound_table[index1].name, 12))
            break;
    if (index1 == stream_sound_count)
        index1 = -1;
    for (index2 = 0; index2 < stream_sound_count; index2++)
        if (match_name(second, stream_sound_table[index2].name, 12))
            break;
    if (index2 == stream_sound_count)
        index2 = -1;
    track1 = stream_buffer;
    if (index1 >= 0)
        left1 = stream_sound_table[index1].size;
    else
        left1 = 0;
    track2 = stream_buffer + left1;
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

int read_sound_stream(void)
{
    int size, offset;

    if (left1 > 0) {
        size = CHUNK_SIZE(left1);
        fread(read_ptr, 1, size, stream_file);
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
        register_stream_sounds();
        return 0;
    } else if (left2 > 0) {
        size = CHUNK_SIZE(left2);
        fread(read_ptr, 1, size, stream_file);
        read_ptr += size;
        left2 -= size;
        if (left2 > 0)
            return 1;
        register_stream_sounds();
    }
    return 0;
}

void load_corridor(arena_struct *arena)
{
    int i, left, size, offset;
    byte *data, *ptr;

    for (i = 0; i < stream_sound_count; i++)
        if (match_name(arena->name, stream_sound_table[i].name, 12))
            break;
    if (i == stream_sound_count)
        fatal_find_error(arena->name);
    left = stream_sound_table[i].size;
    offset = stream_sound_table[i].offset;
    fseek(stream_file, offset + 4, SEEK_SET);
    data = AllocCorridor(left);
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
    setup_arena_bsp(arena, 1);
    prepare_arena(arena);
    if (left1 > 0) {
        offset = stream_sound_table[index1].offset;
        fseek(stream_file, offset + 4, SEEK_SET);
        read_ptr = track1;
    } else if (left2 > 0) {
        offset = stream_sound_table[index2].offset;
        fseek(stream_file, offset + 4, SEEK_SET);
        read_ptr = track2;
    }
}

void free_corridor(arena_struct *arena)
{
    FreeCorridor((byte *)arena->matnames - 4);
    arena->verts = NULL;
}
