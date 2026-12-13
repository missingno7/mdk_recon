#ifndef MDK_MDKMEM_H
#define MDK_MDKMEM_H

#include "mdk.h"

void *MemAlloc(unsigned long, char *, unsigned short);
void *MemAllocMsg(unsigned long, char *, char *, unsigned short);
void mem_free(void *, char *, unsigned short);

#pragma pack(1)
typedef struct {
    int memsizek;
    byte *game, *memend, *gameend, *level, *levelend, *mto;
    int sizemto;
    byte *cbsp;
    int sizecbsp, cbsp1, cbsp2;
} MEMBLOCK;
#pragma pack()
extern MEMBLOCK memblock;
void *memblock_level(int size);
byte *memblock_overlay(int size);
void memblock_reset_level(void);

#endif
