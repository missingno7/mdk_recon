#ifndef MDK_LEVEL_DATA_H
#define MDK_LEVEL_DATA_H

#include "traverse.h"

/* PC layout. The CMI size used to validate saved games is at arena_list + 16. */
struct LevelData {
    arena_struct *g_arenas;
    byte *scope_main, *g_base_palette, *g_dti;
    int command_size;
};
extern struct LevelData arena_list;

#endif
