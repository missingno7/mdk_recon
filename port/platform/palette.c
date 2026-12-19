#include "gl.h"
#include "gl_api.h"
#include "config.h"

RGBQUAD palette_rgb[256];
unsigned short palette_remap[256];
RGBQUAD palette_effect = {0};
/* These two fields are read and reset together. Their grouping is inferred. */
static struct { int count, start; } dirty;

unsigned short pack_rgb565(byte red, byte green, byte blue)
{
    return ((red & 0xf8) << 8) | ((green & 0xfc) << 3) | (blue >> 3);
}

unsigned short (*pack_color)(byte, byte, byte) = pack_rgb565;

void store_palette(int start, int count, byte *source)
{
    RGBQUAD *entry;
    unsigned short *remap;
    int i;

    draw2d_palette(start, count, source, false);
    entry = palette_rgb;
    entry += start;
    remap = palette_remap;
    remap += start;

    for (i = 0; i < count; i++) {
        *remap = pack_color(source[0], source[1], source[2]);
        entry->rgbRed = *source++;
        entry->rgbGreen = *source++;
        entry->rgbBlue = *source++;
        entry++;
        remap++;
    }
}

unsigned pack_rgb888(byte red, byte green, byte blue)
{
    int level = config.brightness;
    int r, g, b, color;

    if (level == 0)
        return (red << 16) | (green << 8) | blue;

    level <<= 4;
    r = red + level;
    if (r > 255) color = 255 << 16;
    else color = r << 16;
    g = green + level;
    if (g > 255) color |= 255 << 8;
    else color |= g << 8;
    b = blue + level;
    if (b > 255) color |= 255;
    else color |= b;
    return color;
}

void write_palette(int start, int count, byte *source)
{
    store_palette(start, count, source);
    if (config.brightness) {
        draw2d_palette(start, count, source, true);
        for (int i = 0; i < count; ++i, source += 3) {
            unsigned rgb = pack_rgb888(source[0], source[1], source[2]);
            palette_remap[start + i] = pack_color((byte)(rgb >> 16), (byte)(rgb >> 8), (byte)rgb);
        }
    }
}

void flush_palette(void)
{
    /* There is no separate hardware palette. set_palette_range updated the remap. */
    dirty.count = dirty.start = 0;
}

void set_palette_range(int start, int count, byte *source)
{
    int i;
    RGBQUAD *entry = palette_rgb + start;
    unsigned short *remap = palette_remap + start;
    draw2d_palette(start, count, source, false);

    for (i = 0; i < count; i++) {
        *remap = pack_color(source[0], source[1], source[2]);
        entry->rgbRed = *source++;
        entry->rgbGreen = *source++;
        entry->rgbBlue = *source++;
        entry++;
        remap++;
    }
    if (dirty.count) {
        dirty.count = 256;
        dirty.start = 0;
    } else {
        dirty.count = count;
        dirty.start = start;
    }
}

void set_palette_effect(int base, int boost)
{
    int intensity;

    dirty.count = dirty.start = 0;
    if (boost == 0) {
        intensity = base;
        palette_effect.rgbRed = 255;
        palette_effect.rgbGreen = 255;
        palette_effect.rgbBlue = 255;
    } else {
        intensity = base + boost;
        palette_effect.rgbRed = 255;
        palette_effect.rgbBlue = palette_effect.rgbGreen = (base << 8) / intensity;
    }
    if (intensity >= 256)
        palette_effect.rgbReserved = 255;
    else
        palette_effect.rgbReserved = intensity;
}

void read_palette(byte *dest)
{
    RGBQUAD *entry = palette_rgb;
    int i;

    for (i = 0; i < 256; i++) {
        *dest++ = entry->rgbRed;
        *dest++ = (entry++)->rgbGreen;
        *dest++ = entry[-1].rgbBlue;
    }
}

void wait_palette(void)
{
}
