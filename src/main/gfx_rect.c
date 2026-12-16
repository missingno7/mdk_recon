/* Inferred path: main/gfx_rect.c. */
#include "loading.h"
#include "palette.h"
#include "video.h"
/* Mac spellings with the established PC linkage names. */
#define gf_copyrect draw_picture

void gf_rect(int color, int left, int top, int right, int bottom)
{
    int height, width, pitch;
    unsigned short *pixels, *row;

    lockFrame(&pixels, &pitch);
    pitch >>= 1;
    row = pixels + pitch * top + left;
    height = bottom - top + 1;
    width = right - left + 1;
    draw_palette_span(row, color, width);

    row += pitch;
    while (height-- > 2) {
        row[0] = palette_remap[color];
        row[width - 1] = palette_remap[color];
        row += pitch;
    }
    draw_palette_span(row, color, width);
    unlockFrame();
}

void gf_fillrect(int color, int left, int top, int right, int bottom)
{
    unsigned short *pixels, *row;
    int pitch, width, height;

    lockFrame(&pixels, &pitch);
    pitch >>= 1;
    row = pixels + pitch * top + left;
    height = bottom - top + 1;
    width = right - left + 1;
    while (height-- > 0) {
        draw_palette_span(row, color, width);
        row += pitch;
    }
    unlockFrame();
}

void draw_disabled_box(unsigned char *luts, int x, int y, int width, int height)
{
}

void gf_copyrect(int x, int y, int width, int height, byte *picture)
{
    unsigned short *pixels, *row;
    unsigned short *base;
    int pitch, count;

    lockFrame(&pixels, &pitch);
    pitch >>= 1;
    base = pixels + pitch * y;
    row = base + x;
    while (height-- > 0) {
        count = width;
        while (count-- > 0)
            *row++ = palette_remap[*picture++];
        row += pitch - width;
    }
    unlockFrame();
}
