#include <stdio.h>
#include <stdlib.h>
#include "mdkmem.h"










void MemBlockInit(void)
{
    int size = memblock.memsizek << 10;
    memblock.game = MemAlloc(size, SOURCE, __LINE__);
    if (!memblock.game) {
        printf("Insufficient memory available for MDK\n");
        exit(1);
    }
    memblock.memend = memblock.game + size;
    memblock.gameend = memblock.game;
    memblock.level = memblock.game;
    memblock.levelend = memblock.game;
}


/* Release the backing store as a single allocation. */

void memblock_finit(void)
{
    mem_free(memblock.game, SOURCE, __LINE__);
}

extern void FatalError(char *);

/* The callers supply the aligned size even with this generic message. */

void memblock_fatal_oom(int size)
{
    show_error(gf_text_find("OOM"));
    QuitGame(999);
}

#define ROUND_SIZE(n) (((n) + (MEMBLOCK_ALIGNMENT - 1)) & ~(MEMBLOCK_ALIGNMENT - 1))

byte *memblock_game(int size)
{
    byte *p = memblock.gameend; /* Persistent allocation resets both level cursors. */
    size = ROUND_SIZE(size);
    memblock.gameend += size;
    if (memblock.gameend > memblock.memend)
        memblock_fatal_oom(size);
    memblock.level = memblock.gameend;
    memblock.levelend = memblock.gameend;
    return p;
}

void memblock_reset_level(void)
{
    memblock.level = memblock.gameend;
    memblock.levelend = memblock.gameend;
}

void *memblock_level(int size)
{
    byte *p = memblock.levelend;
    size = ROUND_SIZE(size);
    memblock.levelend += size;
    if (memblock.levelend > memblock.memend)
        memblock_fatal_oom(size);
    return p;
}

byte *memblock_overlay(int size)
{
    memblock.mto = memblock.levelend; /* The overlay borrows the level tail without advancing its cursor. */
    size = ROUND_SIZE(size);
    memblock.sizemto = size;
    memblock.cbsp = memblock.mto + memblock.sizemto;
    if (memblock.cbsp > memblock.memend)
        memblock_fatal_oom(size);
    memblock.sizecbsp = memblock.memend - memblock.cbsp;
    memblock.cbsp1 = 0;
    memblock.cbsp2 = 0;
    return memblock.mto;
}

byte *memblock_corridor(int size)
{
    byte *p;
    size = ROUND_SIZE(size);
    if (!memblock.cbsp1) {
        memblock.cbsp1 = size;
        p = memblock.cbsp;
    } else if (!memblock.cbsp2) {
        memblock.cbsp2 = size;
        p = memblock.memend - size;
    } else {
        FatalError("3 Cooridors not allowed for arena");
    }
    if (memblock.cbsp1 + memblock.cbsp2 > memblock.sizecbsp)
        memblock_fatal_oom(size);
    return p;
}

void FreeCorridor(byte *p)
{
    if (p == memblock.cbsp) /* Any pointer other than the bottom base clears the high allocation. */
        memblock.cbsp1 = 0;
    else
        memblock.cbsp2 = 0;
}

void MemBlockStats(void)
{
    char msg[100];
    sprintf(msg, "Total memblock size %8d", (int)(memblock.memend - memblock.game));
    debug_error(msg);
    sprintf(msg, "Total game memory   %8d", (int)(memblock.gameend - memblock.game));
    debug_error(msg);
    sprintf(msg, "Total level memory  %8d", (int)(memblock.levelend - memblock.level));
    debug_error(msg);
    sprintf(msg, "Total mto           %8d", memblock.sizemto);
    debug_error(msg);
    sprintf(msg, "Used corridor       %8d", memblock.cbsp1 + memblock.cbsp2);
    debug_error(msg);
    sprintf(msg, "Avail corridor      %8d", (int)(memblock.sizecbsp - memblock.cbsp1) - memblock.cbsp2);
    debug_error(msg);
}
