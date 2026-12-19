/* Inferred path d3d/d3d_overlay.c from the PC function group. */
#include "gl.h"
#include "gl_api.h"

void draw_box_shadow(int tint, int left, int top, int right, int bottom)
{
    unsigned short *pixels, *dest;
    int red, green, blue;
    int pitch, width, height, count;
    int index = tint & 3;
    const byte *colour = glass_rgba_or_stream_alpha.glass[index];
    unsigned short pixel;

    if (gl_enabled) {
        /* Zero source alpha keeps all of the destination in the premultiplied
         * blend. Quantize the increment as in the saturating RGB565 loop. */
        SDL_FColor add = {(colour[0] & 248) / 255.0f, (colour[1] & 252) / 255.0f,
                          (colour[2] & 248) / 255.0f, 0};
        SDL_FRect box = {left, top, right - left + 1, bottom - top + 1};
        gl_quad(TINT, 0, box, (SDL_FRect){0}, add);
        return;
    }
    lockFrame(&pixels, &pitch);
    pitch >>= 1;
    dest = pixels + pitch * top + left;
    height = bottom - top + 1;
    width = right - left + 1;
    while (height-- > 0) {
        count = width;
        while (count-- > 0) {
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
