/* Game-side procedures in asm/{masked_pixel,pixel_lookup,scan_words,
 * scale_words,raster_float}.asm. The fractional steps use ADD/ADC. */
#include "blit.h"
#include "gfx_rle.h"
#include "inasm.h"
#include "landscape.h"
#include "palette.h"
#include "projected.h"
#include "core/bytes.h"
#include <string.h>

static int carry(unsigned *phase, unsigned step)
{
    *phase += step;
    return *phase < step;
}

static void blit_pixels(BLITPASS *run, int words)
{
    byte *dst = run->dest;
    unsigned y = run->y_start_frac;
    while (run->size[1] > 0) {
        const byte *src = run->source;
        unsigned x = run->x_start_frac;
        for (int i = 0; i < run->size[0]; ++i) {
            byte index = *src;
            src += run->x_step + carry(&x, run->x_step_frac);
            if (index) {
                if (words)
                    memcpy(dst, &run->palette[index], 2);
                else
                    *dst = index;
            }
            dst += words ? 2 : 1;
        }
        dst += run->dest_skip;
        run->source += run->y_step;
        if (carry(&y, run->y_step_frac))
            run->source += run->source_width;
        run->y_start_frac = (int)y;
        --run->size[1];
    }
}

void blit_skull_row(BLITPASS *run) { blit_pixels(run, 1); }
void blit_transparent_pixels(BLITPASS *run) { blit_pixels(run, 0); }

void draw_scan_pixels(const byte *scan, unsigned short *pixels, int skip, unsigned short *palette)
{
    int left = 600;
    for (;;) {
        unsigned code = mdk_u16le(scan);
        scan += 2;
        if (code == 0xff00) return;
        int transparent = code >= 0x8000 && code < 0xff00;
        int count = transparent ? code & 0xfff : code < 0x8000 ? 4 * code : code & 255;
        while (count-- > 0) {
            if (!transparent)
                *pixels = palette[*scan++];
            ++pixels;
            if (--left == 0) {
                left = 600;
                pixels = (unsigned short *)((byte *)pixels + skip);
            }
        }
    }
}

void scale_words(Landscape *land)
{
    unsigned short *dst = land->frame;
    const byte *cloud = land->cloud;
    unsigned v = land->v;
    for (int row = 0; row < 360; ++row) {
        const byte *start = cloud;
        const byte *src = land->src;
        unsigned u = land->u;
        for (int run = 0; run < 3; ++run) {
            unsigned count = 4 * mdk_u32le(cloud);
            cloud += 4;
            while (count--) {
                byte pixel = *src;
                src += land->step_x + carry(&u, land->du);
                *dst++ = run == 1 ? land->palette[pixel] : land->colors[*cloud++ * 256 + pixel];
            }
        }
        dst = (unsigned short *)((byte *)dst + land->pitch);
        land->src += land->step_y;
        if (carry(&v, land->dv)) land->src += 1024;
        land->v = (int)v;
        if (!(row & 1)) cloud = start;
    }
}

/* Vertices have already been sorted and clipped by raster_triangle_clipped. */
void raster_float(int colour, const Point3D2D *a, const Point3D2D *b, const Point3D2D *c)
{
    int x[] = {inasm_fistp(a->sx), inasm_fistp(b->sx), inasm_fistp(c->sx)};
    int y[] = {inasm_fistp(a->sy), inasm_fistp(b->sy), inasm_fistp(c->sy)};
    if (y[2] <= y[0]) return;
    int edge = x[0] * 65536 + 32768;
    int step = (x[2] - x[0]) * 65536 / (y[2] - y[0]);
    for (int half = 0; half < 2; ++half) {
        int rows = y[half + 1] - y[half];
        if (rows <= 0) continue;
        int other = x[half] * 65536 + 32768;
        int delta = (x[half + 1] - x[half]) * 65536 / rows;
        for (int line = y[half]; line < y[half + 1]; ++line) {
            int left = (edge < other ? edge : other) >> 16;
            int right = (edge < other ? other : edge) >> 16;
            if (right >= SCREEN_WIDTH) right = SCREEN_WIDTH - 1;
            if (left <= right)
                memset(screen + line * SCREEN_WIDTH + left, colour, right - left + 1);
            edge += step;
            other += delta;
        }
    }
}
