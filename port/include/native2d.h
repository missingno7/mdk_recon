#ifndef MDK_NATIVE2D_H
#define MDK_NATIVE2D_H

#include "blit.h"

/* A true result consumes the primitive. Coordinates are relative to the video view. */
int native2d_rle(int x, int y, int width, int height, const byte *runs, int flip_x, int flip_y);
int native2d_hud(const byte *src, const int *size, const int *pos, const int *destsize, byte key);
int native2d_scaled(const BLIT *blit);
int native2d_picture(int x, int y, int width, int height, const byte *picture);
int native2d_scan(const byte *scan);
int native2d_intro(const byte *src);
int native2d_char(const byte *font, byte ch, int color, int x, int y);
int native2d_text(const byte *font, int space, int left, int y, const char *text, float scale, int *end);
int native2d_rect(int color, int left, int top, int right, int bottom, int fill);
int native2d_disabled(const byte *luts, int x, int y, int width, int height);
int native2d_line(int shade1, int shade2, int x1, int y1, int x2, int y2);
int native2d_thumbnail(unsigned short *pixels);

#endif
