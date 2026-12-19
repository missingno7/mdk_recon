#ifndef MDK_BLIT_H
#define MDK_BLIT_H

#include "mdk.h"

#pragma pack(1)
/* The PC frame path also supplies the callback with a 16-bit palette. */
typedef struct {
    const byte *source;
    void *dest;
    /* size holds pixels per row and row count. The assembly adds the fractional steps to the high 16
     * bits with carry. */
    int dest_skip, source_width, size[2];
    int x_step, x_step_frac, x_start_frac;
    int y_step, y_step_frac, y_start_frac;
    const void *colour_map;
    unsigned short palette[256];
} BLITPASS;

typedef struct {
    int x, y, scale_x, scale_y, image_width, image_height;
    byte *image;
    void (*draw)(BLITPASS *);
    const void *colour_map;
} BLIT;
#pragma pack()
void blit_skull_row(BLITPASS *);
void blit_scaled_to_frame(const BLIT *);

#endif
