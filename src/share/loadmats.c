/* PC layout inferred from the archive reader and the texture backend. */
#include <stdio.h>
#include <string.h>

#include "materials.h"
#include "mdkmem.h"
#include "mdkfile.h"
#include "win_types.h"














void load_mat_table_mem(byte *archive, int *count, matdef **result,
                              Allocate alloc)
{
    int n, value, shift, width, height, flags, offset, option_high_word;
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

        if (flags == MAT_HEIGHT_ONLY)
        {
            value = *(int *)p;
            p += 4;
            p += 8;

            m[i].opts = MAT_HEIGHT_ONLY;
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
                option_high_word = ((unsigned short *)data)[0];
                width = ((unsigned short *)data)[2];
                height = ((unsigned short *)data)[3];
                data += 8;

                flags &= 0xffff;
                flags |= option_high_word << 16; /* The promoted signed value can overflow. */
            }
            else if (flags & 0x20000)
            {
                option_high_word = ((unsigned short *)data)[0];
                width = ((unsigned short *)data)[2];
                height = ((unsigned short *)data)[3];
                data += 8;

                flags &= 0xffff;
                flags |= option_high_word << 16;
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

            m[i].mmask.xmask = (1 << shift) - 1;
            m[i].ymask = ~m[i].mmask.xmask;

            if (m[i].xsize == m[i].ysize)
            {
                m[i].mmask2.ymask = m[i].mmask.xmask << shift;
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
            m[i].mmask.xmask = m[i].mmask2.ymask = 0;
        }
    }

    *count = n;
    *result = m;
}

void register_materials(byte *archive, int *count, matdef **result)
{
    load_mat_table_mem(archive, count, result, NULL);
}

struct MaterialLists materials;
matdef *fallback_material;













extern void data_find_error(char *);


void load_mats_level_mem(char *name, Allocate alloc)
{
    memset(&materials, 0, sizeof(materials));

    read_bin_file_level_mem(name, &materials.matdata, alloc);

    load_mat_table_mem(materials.matdata, &materials.nummatdefs,
                             &materials.matdeflist, alloc);

    fallback_material = NULL;
}

void load_mats_levelx_mem(char *path, char *name, Allocate alloc)
{
    memset(&materials, 0, sizeof(materials));

    read_bin_file_levelx_mem(path, name, &materials.matdata, alloc);

    load_mat_table_mem(materials.matdata, &materials.nummatdefs,
                             &materials.matdeflist, alloc);

    fallback_material = NULL;
}

void free_mats(void)
{
    int i;

    for (i = 0; i < materials.nummatdefs; i++)
    {
        release_texture(&materials.matdeflist[i]);
    }

    memset(&materials, 0, sizeof(materials));
}
/* The arena list has its own allocation. */

void free_omats(void)
{
    int i;

    if (materials.matdefolist)
    {
        for (i = 0; i < materials.nummatodefs; i++)
        {
            release_texture(&materials.matdefolist[i]);
        }

        /* Blank lines retain the file and line annotations of the retail build. */






























        mem_free(materials.matdefolist, SOURCE, __LINE__);
    }

    materials.nummatodefs = 0;
    materials.matdefolist = NULL;
}

matdef *get_materials(void)
{
    return materials.matdeflist;
}

matdef *mat_find_mat(char *name)
{
    matdef *m;
    int i;

    m = materials.matdeflist;
    for (i = 0; i < materials.nummatdefs; i++, m++)
        if (strmatch(name, m->name))
        {
            return m;
        }

    data_find_error(name);
    return NULL;
}

matdef *mat_find_mat_fromall(char *name)
{
    matdef *m;
    int i;
    char message[100];

    m = materials.matdeflist;
    for (i = 0; i < materials.nummatdefs; i++, m++)
        if (strmatch(name, m->name))
        {
            return m;
        }

    /* Search arena textures only after the main list. */
    m = materials.matdefolist;
    for (i = 0; i < materials.nummatodefs; i++, m++)
        if (strmatch(name, m->name))
        {
            return m;
        }

    sprintf(message, "Texture %s not in material list", name);
    debug_error(message);
    return fallback_material;
}

void fix_mat_lookup_x(int count, char *names, matdef ***result, int warn)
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
    /* The original returns before searching the arena table if the main table is empty. */
    if (!materials.nummatdefs) {
        memset(lookup, 0, count * sizeof(matdef *));
        return;
    }

    name = names;
    for (i = 0; i < count; i++) {
        m = materials.matdeflist;
        for (j = 0; j < materials.nummatdefs; j++, m++)
            if (strmatch(name, m->name))
                break;
        if (j == materials.nummatdefs) {
            m = materials.matdefolist;
            for (j = 0; j < materials.nummatodefs; j++, m++)
                if (strmatch(name, m->name))
                    break;
            if (j == materials.nummatodefs) {
                if (warn) {
                    sprintf(message, "Texture %s not in material list", name);
                    debug_error(message);
                }
                m = fallback_material;
            }
        }
        lookup[i] = m;
        name += MAT_LOOKUP_NAME_BYTES;
    }
}

void fix_mat_lookup(int count, char *names, matdef ***result)
{
    fix_mat_lookup_x(count, names, result, 0);
}

void fix_mat_lookup_err(int count, char *names, matdef ***result)
{
    fix_mat_lookup_x(count, names, result, 1);
}

void arena_register_textures(byte *archive)
{
    load_mat_table_mem(archive, &materials.nummatodefs,
                             &materials.matdefolist, NULL);
}
