#ifndef MDK_GFX_RLE_H
#define MDK_GFX_RLE_H

#include "mdk.h"
/* These declarations also appear in video.h, which serves a different group of compilation units. */
extern unsigned short palette_remap[256];

enum { SCREEN_WIDTH = 600, SCREEN_HEIGHT = 360 };

#pragma pack(1)
enum { RUN_REPEAT = 0x80, RUN_LINE_END = 0xfe, RUN_END = 0xff };

typedef struct {
    unsigned short width, height;
    short hotspot_x, hotspot_y;
    byte runs[1];
} RleSprite;

typedef struct {
    int width, height;
} RleSize;
#pragma pack()

extern byte *screen;
void lockFrame(unsigned short **pixels, int *pitch);
void unlockFrame(void);
void rle_blit(int x, int y, const RleSize *size, const byte *runs);
void rle_blit_indexed(int x, int y, const RleSize *size, const byte *runs);
void rle_blit_flipped(int x, int y, const RleSize *size, const byte *runs);
void rle_blit_indexed_flipped(int x, int y, const RleSize *size, const byte *runs);
#endif
