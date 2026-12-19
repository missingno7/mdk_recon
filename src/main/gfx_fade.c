/* Inferred path: main/gfx_fade.c. */
#include <string.h>
#include "palette.h"
#include "video.h"
void gfx_setfade(float ratio, byte *source_base, byte red, byte green, byte blue)
{
    byte palette[256 * 3];
    byte *dest = palette;
    byte *source = source_base;
    int weight = (int)(ratio * 256.0f);
    int count = 256;
    int inverse = 256 - weight;

    while (--count != -1) {
        dest[0] = (red * inverse + source[0] * weight) >> 8;
        dest[1] = (green * inverse + source[1] * weight) >> 8;
        dest[2] = (blue * inverse + source[2] * weight) >> 8;
        dest += 3;
        source += 3;
    }
    write_palette(0, 256, palette);
}

void gfx_makefade(float ratio, byte *source_base, byte red, byte green, byte blue,
                  byte *dest_base)
{
    byte *dest = dest_base;
    byte *source = source_base;
    int weight = (int)(ratio * 256.0f);
    int count = 256;
    int inverse = 256 - weight;

    while (--count != -1) {
        dest[0] = (red * inverse + source[0] * weight) >> 8;
        dest[1] = (green * inverse + source[1] * weight) >> 8;
        dest[2] = (blue * inverse + source[2] * weight) >> 8;
        dest += 3;
        source += 3;
    }
}

void gfx_makecrossfade(float ratio, byte *first_base, byte *second_base, byte *dest_base)
{
    byte *dest = dest_base;
    byte *first = first_base;
    byte *second = second_base;
    int weight = (int)(ratio * 256.0f);
    int count = 256;
    int inverse = 256 - weight;

    while (--count != -1) {
        dest[0] = (first[0] * inverse + second[0] * weight) >> 8;
        dest[1] = (first[1] * inverse + second[1] * weight) >> 8;
        dest[2] = (first[2] * inverse + second[2] * weight) >> 8;
        dest += 3;
        first += 3;
        second += 3;
    }
}

void strike_fade_out(int steps, byte *palette)
{
}

void strike_fade_in(int steps, byte *palette)
{
}

/* These original palette fades still wait each frame in 16-bit mode, where displayed pixels are already
 * packed. */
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
