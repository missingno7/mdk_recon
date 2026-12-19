#ifndef MDK_PALETTE_H
#define MDK_PALETTE_H

#include "menu.h"

/* The palette writers below update conversion tables, a device palette or the texture palette. */
void draw_scan_pixels(const byte *, unsigned short *, int, unsigned short *);
void draw_palette_span(unsigned short *, int, int);
void store_palette(int, int, byte *);
void wait_palette(void);
void set_palette_effect(int, int);
void flush_palette(void);
void strike_fade_out(int, byte *);
void strike_fade_in(int, byte *);

#endif
