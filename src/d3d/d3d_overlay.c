/* Inferred path d3d/d3d_overlay.c from the PC function group. */
#include "gfx_rle.h"

#include "glass.h"

void draw_box_shadow(int tint, int left, int top, int right, int bottom)
{
    unsigned short *pixels, *dest;
    int red, green, blue;
    int pitch, width, height, count;
    int index = tint & 3;
    const byte *colour = glass_rgba_or_stream_alpha.glass[index];
    unsigned short pixel;

    lockFrame(&pixels, &pitch);
    pitch >>= 1;
    dest = pixels + pitch * top + left;
    height = bottom - top + 1;
    width = right - left + 1;
    while (height-- > 0) {
        count = width;
        while (count-- > 0) {
            /* The original shadow path always packs RGB565 and adds the first colour byte to red.
             * Preserve those component operations. */
            pixel = *dest;
            red = (pixel >> 8) & 0xf8;
            green = (pixel >> 3) & 0xfc;
            blue = (pixel << 3) & 0xf8;

            red += colour[0];
            green += colour[1];
            blue += colour[2];
            if (red > 255)
                red = 255;
            if (green > 255)
                green = 255;
            if (blue > 255)
                blue = 255;
            *dest++ = ((red & 0xf8) << 8) | ((green & 0xfc) << 3) | (blue >> 3);
        }
        dest += pitch - width;
    }
    unlockFrame();
}
