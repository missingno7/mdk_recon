#ifndef MDK_TR_LEVEL_H
#define MDK_TR_LEVEL_H

#include "geometry.h"

#pragma pack(1)
typedef struct {
    int arena;
    Point3D pos;
    float vpn;
    int top, bottom, horizon, offset, width, height, top2, bottom2;
    int colours[4][4];
} LevelStart;
typedef struct { char name[8]; int hot_offset; float pitch; } ArenaRecord;
#pragma pack()

#endif
