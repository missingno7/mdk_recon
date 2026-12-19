#ifndef MDK_LEVEL_DATA_H
#define MDK_LEVEL_DATA_H

#include "traverse.h"

/* The level's tables, defined by traverse.c (src/include/level_data.h has the matching build's view of them).
 * The shared sources that read the scope bitmap, the palette or the DTI through their own symbols write
 * FIELD(scope_main), FIELD(g_base_palette), FIELD(g_dti); port/include/fields.h maps those here. */
extern arena_struct *arena_list;
extern byte *scope_main_bitmap, *map_palette, *level_dti;
extern int cmi_bytes;
#define ARENAS arena_list

#endif
