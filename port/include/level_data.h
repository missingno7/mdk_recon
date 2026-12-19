#ifndef MDK_LEVEL_DATA_H
#define MDK_LEVEL_DATA_H

#include "traverse.h"

/* Native storage of the level data: one record. The shared sources name the arena table `arena_list` (a pointer,
 * as in the original) and the rest LEVEL_DATA.member; src/include/level_data.h has the original layout. */
struct LevelData {
    arena_struct *g_arenas;
    byte *scope_main, *g_base_palette, *g_dti;
    int command_size;
};
extern struct LevelData level_record;
#define LEVEL_DATA level_record
#define arena_list (level_record.g_arenas)
#define ARENAS arena_list

#endif
