/* Inferred path: main/draw_scan.c. */
#include "palette.h"
#include "video.h"
void draw_scan(const byte *scan)
{
#ifdef MDK_NATIVE
    if (native2d_scan(scan)) return;
#endif
    int pitch;
    unsigned short *pixels;

    lockFrame(&pixels, &pitch);
    pitch >>= 1;
    /* The raster helper receives the byte distance from the end of one view row to the start of the
     * next. */
    draw_scan_pixels(scan, pixels, pitch * 2 - 600 * 2, palette_remap);
    unlockFrame();
}
