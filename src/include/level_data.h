#ifndef MDK_LEVEL_DATA_H
#define MDK_LEVEL_DATA_H

#include "traverse.h"

/* The arena table of the level (PS1: struct arena_struct *arena_list), and the four words that follow it in the
 * PC image, for which no PS1 variable is identified. The CMI size that validates saved games is command_size,
 * at arena_list + 16. */
struct LevelData {
    arena_struct *g_arenas;
    byte *scope_main, *g_base_palette, *g_dti;
    int command_size;
};
#ifdef LEVEL_DATA_AS_RECORD
/* savegame.c. Watcom keeps a scalar global in a register through a loop and writes it back on the way out; the
 * original findAlien reloads the table pointer in every round, which this compiler does for a structure member. */
extern struct LevelData arena_list;
#define LEVEL_DATA arena_list
#define ARENAS arena_list.g_arenas
#else
extern arena_struct *arena_list;
#define LEVEL_DATA (*(struct LevelData *)&arena_list)
#define ARENAS arena_list
#endif

#endif
