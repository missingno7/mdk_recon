/* Inferred path: main/draw_scan.c. */
#include "palette.h"
#include "video.h"
void draw_scan(const byte *scan)
{
    int pitch;
    unsigned short *pixels;

    lockFrame(&pixels, &pitch);
    pitch >>= 1;
    draw_scan_pixels(scan, pixels, pitch * 2 - 600 * 2, palette_remap);
    unlockFrame();
}
