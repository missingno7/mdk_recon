/* Inferred path: d3d/palette.c. */
#include "config.h"
#include <string.h>
#include "palette.h"
#include "video.h"
#include "palette_win32.h"
#include "fields.h"
extern LPDIRECTDRAW direct_draw;
extern LPDIRECTDRAWSURFACE primary_surface, back_surface;
extern LPDIRECTDRAWPALETTE direct_draw_palette;

RGBQUAD palette_rgb[256];
unsigned short palette_remap[256];
RGBQUAD palette_effect = {0};
/* These two fields are read and reset together. Their grouping is inferred. */
static struct { int count, start; } dirty;
unsigned short (*pack_color)(byte, byte, byte);

unsigned short pack_rgb565(byte red, byte green, byte blue)
{
    return ((red & 0xf8) << 8) | ((green & 0xfc) << 3) | (blue >> 3);
}

unsigned short pack_rgb555(byte red, byte green, byte blue)
{
    return ((red & 0xf8) << 7) | ((green & 0xf8) << 2) | (blue >> 3);
}

int init_direct_draw_palette(void)
{
    PALETTEENTRY entries[256];
    HDC dc = GetDC(NULL);

    if (GetDeviceCaps(dc, RASTERCAPS) & RC_PALETTE) {
        memset(entries, 0, sizeof entries);
        if (direct_draw->lpVtbl->CreatePalette(direct_draw,
                DDPCAPS_8BIT | DDPCAPS_ALLOW256, entries, &direct_draw_palette,
                NULL) == DD_OK) {
            primary_surface->lpVtbl->SetPalette(primary_surface, direct_draw_palette);
            if (back_surface)
                back_surface->lpVtbl->SetPalette(back_surface, direct_draw_palette);
        }
    }
    ReleaseDC(NULL, dc);
    return 1;
}

void store_palette(int start, int count, byte *source)
{
    RGBQUAD *entry;
    unsigned short *remap;
    int i;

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

void convert_palette_rgb32(PALETTEENTRY *dest, int unused, int count, byte *source)
{
    int i, component;
    int level;

    if (FIELD(brightness) == 0) {
        for (i = 0; i < count; i++) {
            dest[i].peRed = *source++;
            dest[i].peGreen = *source++;
            dest[i].peBlue = *source++;
        }
    } else {
        int j;
        /* Each brightness step adds 16 to a component before clamping. The converters retain separate
         * copies of the loop. */
        level = FIELD(brightness) << 4;
        for (j = 0; j < count; j++) {
            component = *source++ + level;
            if (component > 255) component = 255;
            dest[j].peRed = component;
            component = *source++ + level;
            if (component > 255) component = 255;
            dest[j].peGreen = component;
            component = *source++ + level;
            if (component > 255) component = 255;
            dest[j].peBlue = component;
        }
    }
}

void palette_565(unsigned short *dest, int unused, int count, byte *source)
{
    int level, component, i;

    if (FIELD(brightness) == 0) {
        for (i = 0; i < count; i++, source += 3)
            *dest++ = ((source[1] & 0xfc) << 3) | ((source[0] & 0xf8) << 8)
                | (source[2] >> 3);
    } else {
        int channel, j;

        level = FIELD(brightness) << 4;
        for (j = 0; j < count; j++, dest++) {
            channel = *source++;
            component = channel + level;
            if (component > 255) component = 255;
            *dest = ((unsigned short)(byte)component & 0xf8) << 8;
            channel = *source++;
            component = channel + level;
            if (component > 255) component = 255;
            *dest |= ((unsigned short)(byte)component & 0xfc) << 3;
            channel = *source++;
            component = channel + level;
            if (component > 255) component = 255;
            *dest |= component >> 3;
        }
    }
}

void palette_555(unsigned short *dest, int unused, int count, byte *source)
{
    int i;

    if (FIELD(brightness) == 0) {
        for (i = 0; i < count; i++, source += 3) {
            int rg = ((source[1] & 0xf8) << 2) | ((source[0] & 0xf8) << 7);
            *dest++ = (source[2] >> 3) | rg;
        }
    } else {
        int j, channel, level;

        level = FIELD(brightness) << 4;
        for (j = 0; j < count; j++, dest++) {
            channel = *source++;
            channel += level;
            if (channel > 255) channel = 255;
            *dest = ((unsigned short)(byte)channel & 0xf8) << 7;
            channel = *source++;
            channel += level;
            if (channel > 255) channel = 255;
            *dest |= ((unsigned short)(byte)channel & 0xf8) << 2;
            channel = *source++;
            channel += level;
            if (channel > 255) channel = 255;
            *dest |= channel >> 3;
        }
    }
}

void palette_444(unsigned short *dest, int unused, int count, byte *source)
{
    int i, component;
    int level = config.brightness;

    if (level == 0) {
        for (i = 0; i < count; i++, source += 3)
            *dest++ = (source[2] >> 4) | (((source[0] & 0xf0) << 4) | (source[1] & 0xf0));
    } else {
        unsigned short red, green;

        level <<= 4;
        for (i = 0; i < count; i++, dest++) {
            component = *source++ + level;
            if (component > 255) component = 255;
            red = ((unsigned short)(byte)component & 0xf0) << 4;
            *dest = red;
            component = *source++ + level;
            if (component > 255) component = 255;
            green = (unsigned short)(byte)component & 0xf0;
            *dest |= green;
            component = *source++ + level;
            if (component > 255) component = 255;
            *dest |= component >> 4;
        }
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

/* The PC code widens the input bytes to 16 bits before adjusting brightness. */
void write_palette(int start, int count, byte *source)
{
    PALETTEENTRY entries[256];
    RGBQUAD *entry = palette_rgb + start;
    unsigned short *remap = palette_remap + start;
    unsigned short red, green, blue, channel;
    int i, adjusted;

    if (FIELD(brightness) == 0) {
        for (i = 0; i < count; i++) {
            *remap++ = pack_color(source[0], source[1], source[2]);
            red = *source++;
            entries[i].peRed = entry->rgbRed = red;
            green = *source++;
            entries[i].peGreen = entry->rgbGreen = green;
            blue = *source++;
            entries[i].peBlue = entry->rgbBlue = blue;
            entry++;
        }
    } else {
        int level = FIELD(brightness) << 4;

        for (i = 0; i < count; i++) {
            channel = entry->rgbRed = *source++;
            adjusted = channel + level;
            if (adjusted > 255) adjusted = 255;
            channel = adjusted;
            entries[i].peRed = channel;

            channel = entry->rgbGreen = *source++;
            adjusted = channel + level;
            if (adjusted > 255) adjusted = 255;
            channel = adjusted;
            entries[i].peGreen = channel;

            channel = entry->rgbBlue = *source++;
            adjusted = channel + level;
            if (adjusted > 255) adjusted = 255;
            channel = adjusted;
            entries[i].peBlue = channel;

            entry++;
            *remap++ = pack_color(entries[i].peRed, entries[i].peGreen,
                                  entries[i].peBlue);
        }
    }

    if (direct_draw_palette)
        direct_draw_palette->lpVtbl->SetEntries(direct_draw_palette, 0, start,
                                                count, entries);
}

void flush_palette(void)
{
    PALETTEENTRY entries[256];
    RGBQUAD *entry;
    int i, level, component;

    if (dirty.count == 0)
        return;
    entry = palette_rgb + dirty.start;
    if (config.brightness == 0) {
        for (i = 0; i < dirty.count; i++, entry++) {
            entries[i].peRed = entry->rgbRed;
            entries[i].peGreen = entry->rgbGreen;
            entries[i].peBlue = entry->rgbBlue;
        }
    } else {
        level = config.brightness << 4;
        for (i = 0; i < dirty.count; i++, entry++) {
            component = entry->rgbRed + level;
            if (component > 255) component = 255;
            entries[i].peRed = component;
            component = entry->rgbGreen + level;
            if (component > 255) component = 255;
            entries[i].peGreen = component;
            component = entry->rgbBlue + level;
            if (component > 255) component = 255;
            entries[i].peBlue = component;
        }
    }
    if (direct_draw_palette)
        direct_draw_palette->lpVtbl->SetEntries(direct_draw_palette, 0,
            dirty.start, dirty.count, entries);
    dirty.count = dirty.start = 0;
}

void set_palette_range(int start, int count, byte *source)
{
    int i;
    RGBQUAD *entry = palette_rgb + start;
    unsigned short *remap = palette_remap + start;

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

void set_palette_effect(int white, int red)
{
    int intensity;

    dirty.count = dirty.start = 0;
    if (red == 0) {
        intensity = white;
        palette_effect.rgbRed = 255;
        palette_effect.rgbGreen = 255;
        palette_effect.rgbBlue = 255;
    } else {
        intensity = white + red;
        palette_effect.rgbRed = 255;
        palette_effect.rgbBlue = palette_effect.rgbGreen = (white << 8) / intensity;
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
        *dest++ = entry->rgbGreen;
        *dest++ = entry->rgbBlue;
        entry++;
    }
}

void wait_palette(void)
{
}
