#ifndef MDK_WORLD_H
#define MDK_WORLD_H

#include "traverse.h"

extern struct { arena_struct *g_arenas; int levelData[3]; int fileVersion; } arena_list;
extern Damp damp_loc;

#endif
