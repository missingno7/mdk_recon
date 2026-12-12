#ifndef MDK_OVERLAY_H
#define MDK_OVERLAY_H

#include "mdkfile.h"

#pragma pack(1)
typedef struct {
    char name[8];
    int offset;
} DirectoryEntry;
#pragma pack()

byte *mto_arena_buffer(void);

#endif
