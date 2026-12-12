/* PC layout inferred from the archive reader and the texture backend. */
#include <stdio.h>
#include <string.h>

#include "materials.h"
#include "mdkmem.h"
#include "mdkfile.h"














/* UNRESOLVED: unplaced CONST pool */
void texture_archive_register(byte *archive, int *count, matdef **result,
                              Allocate alloc)
{
    int n, value, shift, width, height, flags, offset, type;
    int i;
    matdef *m;
    byte *p, *data;

    p = archive + 16;
    n = *(int *)p;
    p += 4;
    if (!n) {
        *count = 0;
        *result = NULL;
        return;
    }
    if (!alloc)
    {
        m = MemAllocMsg(n * sizeof(matdef), "matdef", SOURCE, __LINE__);
    }
    else
    {
        m = alloc(n * sizeof(matdef));
    }
    memset(m, 0, n * sizeof(matdef));

    /* The disk record is 24 bytes. Its name occupies eight bytes
     * even though the in-memory name has room for a terminator. */
    for (i = 0; i < n; i++)
    {
        memcpy(m[i].name, p, 8);
        p += 8;

        flags = *(int *)p;
        p += 4;

        if (flags == -1)
        {
            value = *(int *)p;
            p += 4;
            p += 8;

            m[i].opts = -1;
            m[i].ysize = value;
        }
        else
        {
            m[i].distance.MinNonPerspDist = *(float *)p;
            p += 4;

            m[i].NonPerspectiveFactor = *(float *)p;
            p += 4;

            offset = *(int *)p;
            p += 4;
            data = archive + offset;

            /* Both extended headers carry a replacement high word.
             * The DOS reader also tests the two flags separately. */
            if (flags & 0x10000)
            {
                type = ((unsigned short *)data)[0];
                width = ((unsigned short *)data)[2];
                height = ((unsigned short *)data)[3];
                data += 8;

                flags &= 0xffff;
                flags |= type << 16;
            }
            else if (flags & 0x20000)
            {
                type = ((unsigned short *)data)[0];
                width = ((unsigned short *)data)[2];
                height = ((unsigned short *)data)[3];
                data += 8;

                flags &= 0xffff;
                flags |= type << 16;
            }
            else
            {
                width = ((unsigned short *)data)[0];
                height = ((unsigned short *)data)[1];
                data += 4;
            }

            /* Round the row stride up to a power of two. */
            for (shift = 0; shift < 12; shift++)
            {
                if (width <= (1 << shift))
                {
                    break;
                }
            }

            m[i].pow2 = shift;
            m[i].xsize = width;
            m[i].ysize = height;
            m[i].opts = flags;
            m[i].bitmap = data;

            m[i].lookup.xmask = (1 << shift) - 1;
            m[i].ymask = ~m[i].lookup.xmask;

            if (m[i].xsize == m[i].ysize)
            {
                m[i].mmask2.ymask = m[i].lookup.xmask << shift;
            }
            else if (m[i].ysize <= 16)
            {
                m[i].mmask2.ymask = 15 << shift;
            }
            else if (m[i].ysize <= 32)
            {
                m[i].mmask2.ymask = 31 << shift;
            }
            else if (m[i].ysize <= 64)
            {
                m[i].mmask2.ymask = 63 << shift;
            }
            else if (m[i].ysize <= 128)
            {
                m[i].mmask2.ymask = 127 << shift;
            }
            else if (m[i].ysize <= 256)
            {
                m[i].mmask2.ymask = 255 << shift;
            }
            else if (m[i].ysize <= 512)
            {
                m[i].mmask2.ymask = 511 << shift;
            }
            else
            {
                m[i].mmask2.ymask = 1023 << shift;
            }

            /* The backend sees both masks before they are cleared. */
            create_texture(&m[i]);
            m[i].lookup.xmask = m[i].mmask2.ymask = 0;
        }
    }

    *count = n;
    *result = m;
}
/* UNRESOLVED: needs texture_archive_register_ */
void register_materials(byte *archive, int *count, matdef **result)
{
    texture_archive_register(archive, count, result, NULL);
}

struct MaterialLists materials;
matdef *fallback_material;













extern void fatal_find_error(char *);

/* UNRESOLVED: needs texture_archive_register_ */
void load_material_file(char *name, Allocate alloc)
{
    memset(&materials, 0, sizeof(materials));

    readBinLevel(name, &materials.archive, alloc);

    texture_archive_register(materials.archive, &materials.main_count,
                             &materials.main, alloc);

    fallback_material = NULL;
}
/* UNRESOLVED: needs texture_archive_register_ */
void mti_load(char *path, char *name, Allocate alloc)
{
    memset(&materials, 0, sizeof(materials));

    file_load_whole(path, name, &materials.archive, alloc);

    texture_archive_register(materials.archive, &materials.main_count,
                             &materials.main, alloc);

    fallback_material = NULL;
}

void release_materials(void)
{
    int i;

    for (i = 0; i < materials.main_count; i++)
    {
        release_texture(&materials.main[i]);
    }

    memset(&materials, 0, sizeof(materials));
}
/* The arena list has its own allocation. */
/* UNRESOLVED: unplaced CONST pool */
void release_arena_materials(void)
{
    int i;

    if (materials.arena)
    {
        for (i = 0; i < materials.arena_count; i++)
        {
            release_texture(&materials.arena[i]);
        }

        /* Blank lines retain the file and line annotations of the retail build. */






























        mem_free(materials.arena, SOURCE, __LINE__);
    }

    materials.arena_count = 0;
    materials.arena = NULL;
}

matdef *get_materials(void)
{
    return materials.main;
}

matdef *find_main_material(char *name)
{
    matdef *m;
    int i;

    m = materials.main;
    for (i = 0; i < materials.main_count; i++, m++)
        if (strmatch(name, m->name))
        {
            return m;
        }

    fatal_find_error(name);
    return NULL;
}
/* UNRESOLVED: unplaced CONST pool */
matdef *find_material(char *name)
{
    matdef *m;
    int i;
    char message[100];

    m = materials.main;
    for (i = 0; i < materials.main_count; i++, m++)
        if (strmatch(name, m->name))
        {
            return m;
        }

    /* Search arena textures only after the main list. */
    m = materials.arena;
    for (i = 0; i < materials.arena_count; i++, m++)
        if (strmatch(name, m->name))
        {
            return m;
        }

    sprintf(message, "Texture %s not in material list", name);
    debug_error(message);
    return fallback_material;
}
/* UNRESOLVED: unplaced CONST pool */
void build_material_lookup(int count, char *names, matdef ***result, int warn)
{
    char *name;
    int i, j;
    matdef **lookup, *m;
    char message[100];

    if (!count)
    {
        *result = NULL;
        return;
    }

    lookup = *result;
    if (!lookup)
    {

        /* Blank lines retain the file and line annotations of the retail build. */















        lookup = MemAllocMsg(count * sizeof(matdef *), "matlkup", SOURCE, __LINE__);
        *result = lookup;
    }

    if (!materials.main_count) {
        memset(lookup, 0, count * sizeof(matdef *));
        return;
    }

    name = names;
    for (i = 0; i < count; i++) {
        m = materials.main;
        for (j = 0; j < materials.main_count; j++, m++)
            if (strmatch(name, m->name))
                break;
        if (j == materials.main_count) {
            m = materials.arena;
            for (j = 0; j < materials.arena_count; j++, m++)
                if (strmatch(name, m->name))
                    break;
            if (j == materials.arena_count) {
                if (warn) {
                    sprintf(message, "Texture %s not in material list", name);
                    debug_error(message);
                }
                m = fallback_material;
            }
        }
        lookup[i] = m;
        name += 10;
    }
}
/* UNRESOLVED: needs build_material_lookup_ */
void lookup_materials(int count, char *names, matdef ***result)
{
    build_material_lookup(count, names, result, 0);
}
/* UNRESOLVED: needs build_material_lookup_ */
void require_materials(int count, char *names, matdef ***result)
{
    build_material_lookup(count, names, result, 1);
}
/* UNRESOLVED: needs texture_archive_register_ */
void arena_register_textures(byte *archive)
{
    texture_archive_register(archive, &materials.arena_count,
                             &materials.arena, NULL);
}
