#include <stdio.h>
#include <stdlib.h>
#include "mdkmem.h"









/* UNRESOLVED: unplaced CONST pool */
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
/* UNRESOLVED: unplaced CONST pool */
void MemBlockDone(void)
{
    mem_free(memblock.game, SOURCE, __LINE__);
}

extern void FatalError(char *);

/* The callers supply the aligned size even with this generic message. */
/* UNRESOLVED: unplaced CONST pool */
void MemBlockOverflow(int size)
{
    ShowError(resource_find("OOM"));
    QuitGame(999);
}

#define ROUND_SIZE(n) (((n) + 7) & ~7)
/* UNRESOLVED: needs MemBlockOverflow_ */
byte *AllocGame(int size)
{
    byte *p = memblock.gameend;
    size = ROUND_SIZE(size);
    memblock.gameend += size;
    if (memblock.gameend > memblock.memend)
        MemBlockOverflow(size);
    memblock.level = memblock.gameend;
    memblock.levelend = memblock.gameend;
    return p;
}

void ResetLevel(void)
{
    memblock.level = memblock.gameend;
    memblock.levelend = memblock.gameend;
}
/* UNRESOLVED: needs MemBlockOverflow_ */
void *mem_alloc(int size)
{
    byte *p = memblock.levelend;
    size = ROUND_SIZE(size);
    memblock.levelend += size;
    if (memblock.levelend > memblock.memend)
        MemBlockOverflow(size);
    return p;
}
/* UNRESOLVED: needs MemBlockOverflow_ */
byte *AllocMto(int size)
{
    memblock.mto = memblock.levelend;
    size = ROUND_SIZE(size);
    memblock.sizemto = size;
    memblock.cbsp = memblock.mto + memblock.sizemto;
    if (memblock.cbsp > memblock.memend)
        MemBlockOverflow(size);
    memblock.sizecbsp = memblock.memend - memblock.cbsp;
    memblock.cbsp1 = 0;
    memblock.cbsp2 = 0;
    return memblock.mto;
}
/* UNRESOLVED: unplaced CONST pool */
byte *AllocCorridor(int size)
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
        MemBlockOverflow(size);
    return p;
}

void FreeCorridor(byte *p)
{
    if (p == memblock.cbsp)
        memblock.cbsp1 = 0;
    else
        memblock.cbsp2 = 0;
}
/* UNRESOLVED: unplaced CONST pool */
void MemBlockStats(void)
{
    char msg[100];
    sprintf(msg, "Total memblock size %8d", memblock.memend - memblock.game);
    debug_error(msg);
    sprintf(msg, "Total game memory   %8d", memblock.gameend - memblock.game);
    debug_error(msg);
    sprintf(msg, "Total level memory  %8d", memblock.levelend - memblock.level);
    debug_error(msg);
    sprintf(msg, "Total mto           %8d", memblock.sizemto);
    debug_error(msg);
    sprintf(msg, "Used corridor       %8d", memblock.cbsp1 + memblock.cbsp2);
    debug_error(msg);
    sprintf(msg, "Avail corridor      %8d", memblock.sizecbsp - memblock.cbsp1 - memblock.cbsp2);
    debug_error(msg);
}
