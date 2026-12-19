#ifndef MDK_LANDSCAPE_H
#define MDK_LANDSCAPE_H
#include "mdk.h"

#pragma pack(1)
typedef struct {
    int u, v, du, dv, step_x, step_y;
    byte *src, *end, *cloud, *lut;
    int pitch;
    unsigned short *frame, *palette;
    unsigned short colors[9 * 256];
} Landscape;
#pragma pack()
void scale_words(Landscape *);

#endif
