/* Inferred path: main/gfx_fade.c. */
#include <string.h>
#include "palette.h"

/* UNRESOLVED: extent 180 != 192 */
void gfx_setfade(float ratio, byte *source, byte red, byte green, byte blue)
{
    byte palette[256 * 3], *dest = palette;
    int weight = (int)(ratio * 256.0f);
    int inverse = 256 - weight;
    int count = 256;
    int component;

    while (--count != -1) {
        component = (source[0] * weight + red * inverse) >> 8;
        dest[0] = component;
        component = (source[1] * weight + green * inverse) >> 8;
        dest[1] = component;
        component = (source[2] * weight + blue * inverse) >> 8;
        dest[2] = component;
        source += 3;
        dest += 3;
    }
    write_palette(0, 256, palette);
}

/* UNRESOLVED: extent 152 != 172 */
void gfx_makefade(float ratio, byte *source, byte red, byte green, byte blue,
                byte *dest)
{
    int weight = (int)(ratio * 256.0f);
    int inverse = 256 - weight;
    int count = 256;
    int component;

    while (--count != -1) {
        component = (source[0] * weight + red * inverse) >> 8;
        dest[0] = component;
        component = (source[1] * weight + green * inverse) >> 8;
        dest[1] = component;
        component = (source[2] * weight + blue * inverse) >> 8;
        dest[2] = component;
        source += 3;
        dest += 3;
    }
}

/* UNRESOLVED: extent 176 != 208 */
void gfx_makecrossfade(float ratio, byte *first, byte *second, byte *dest)
{
    int weight = (int)(ratio * 256.0f);
    int inverse = 256 - weight;
    int count = 256;
    int a, b;

    while (--count != -1) {
        a = first[0] * inverse;
        b = second[0] * weight;
        dest[0] = (a + b) >> 8;
        a = first[1] * inverse;
        b = second[1] * weight;
        dest[1] = (a + b) >> 8;
        a = first[2] * inverse;
        b = second[2] * weight;
        dest[2] = (a + b) >> 8;
        first += 3;
        second += 3;
        dest += 3;
    }
}

void strike_fade_out(int steps, byte *palette)
{
}

void strike_fade_in(int steps, byte *palette)
{
}

void gfx_fadeout(int steps)
{
    byte palette[256 * 3], original[256 * 3];
    byte *rgb;
    int step, i, changed;

    read_palette(palette);
    memcpy(original, palette, sizeof palette);
    step = 255 / steps + 1;
    do {
        rgb = palette;
        changed = 0;
        for (i = 0; i < 256 * 3; i++, rgb++) {
            if (*rgb <= step) {
                *rgb = 0;
            } else {
                *rgb -= step;
                changed = 1;
            }
        }
        write_palette(0, 256, palette);
        finish_frame();
    } while (changed);
    store_palette(0, 256, original);
}

void fade_through_white(int steps)
{
    byte palette[256 * 3], original[256 * 3];
    byte *rgb, *target;
    int step, i, changed;

    read_palette(palette);
    memcpy(original, palette, sizeof palette);
    step = 255 / steps + 1;
    do {
        rgb = palette;
        changed = 0;
        for (i = 0; i < 256 * 3; i++, rgb++) {
            if (*rgb + step > 255) {
                *rgb = 255;
            } else {
                *rgb += step;
                changed = 1;
            }
        }
        write_palette(0, 256, palette);
        finish_frame();
    } while (changed);
    do {
        rgb = palette;
        changed = 0;
        target = original;
        for (i = 0; i < 256 * 3; rgb++, i++, target++) {
            if (*rgb - step < *target) {
                *rgb = *target;
            } else {
                *rgb -= step;
                changed = 1;
            }
        }
        write_palette(0, 256, palette);
        finish_frame();
    } while (changed);
    write_palette(0, 256, original);
}

void screen_flash_white(int flashes, int duration)
{
    byte palette[256 * 3], original[256 * 3];
    int i, j;

    read_palette(original);
    for (i = 0; i < flashes; i++) {
        memset(palette, 255, sizeof palette);
        wait_palette();
        write_palette(0, 256, palette);
        for (j = 0; j < duration; j++)
            finish_frame();
        memset(palette, 0, sizeof palette);
        wait_palette();
        write_palette(0, 256, palette);
        for (j = 0; j < duration; j++)
            finish_frame();
    }
    clearVideo();
    write_palette(0, 256, original);
}
