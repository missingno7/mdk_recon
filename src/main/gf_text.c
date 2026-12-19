#include <string.h>
#include <stdio.h>
#include <ctype.h>

/* Watcom places the two early declarations after fontsml. */
unsigned char *fontbig, *font8;

#include "gf_text.h"
#include "video.h"
#include "mdkstate.h"
#include "archive.h"

#define SMALL_GLYPH_ASCENT 14
#define BIG_GLYPH_ASCENT 26
#define SMALL_GLYPH_SPACE 4
#define BIG_GLYPH_SPACE 6

#pragma pack(1)
/* Each variable-width font starts with a table of byte offsets. */
typedef struct {
    signed char above, below;
    unsigned char width;
    unsigned char pixels[1];
} Glyph;
#pragma pack()

unsigned char *fontsml;
extern int stereo_offset;

int fonts_ready = 0;
int highlight_time = 0;

/* The two entry points scan the same resource table. The first reports a missing key. */
char *gf_text_find(const char *indx)
{
    /* Resource keys must fit the 12-byte local, including the terminator. The PC compares the first two
     * packed words. */
    int name[3], ntext, offset;
    unsigned char *fptr;
    if (!gameInitialized) {
        printf("Font table not initialized!\n");
        return NULL;
    }
    name[0] = name[1] = name[2] = 0;
    strcpy((char *)name, indx);
    fptr = gameInitialized;
    ntext = *(int *)fptr;
    fptr += 4;
    while (ntext-- > 0) {
        if (*(int *)fptr == name[0] && *(int *)(fptr + 4) == name[1]) {
            offset = *(int *)(fptr + 8);
            fptr = gameInitialized + offset;
            return (char *)fptr;
        }
        fptr += 12;
    }
    data_find_error(indx);
    return NULL;
}

char *lookup_string(char *indx)
{
    int name[3], ntext, offset;
    unsigned char *fptr;
    if (!gameInitialized) {
        printf("Font table not initialized!\n");
        return NULL;
    }
    name[0] = name[1] = name[2] = 0;
    strcpy((char *)name, indx);
    fptr = gameInitialized;
    ntext = *(int *)fptr;
    fptr += 4;
    while (ntext-- > 0) {
        if (*(int *)fptr == name[0] && *(int *)(fptr + 4) == name[1]) {
            offset = *(int *)(fptr + 8);
            fptr = gameInitialized + offset;
            return (char *)fptr;
        }
        fptr += 12;
    }
    return NULL;
}

char *lookup_or_default(char *indx, char *fallback)
{
    char *result = lookup_string(indx);
    return result ? result : fallback;
}

void gf_font_init(void)
{
    font8 = (unsigned char *)gf_text_find("F8");
    fontsml = (unsigned char *)gf_text_find("FONTSML");
    fontbig = (unsigned char *)gf_text_find("FONTBIG");
    fonts_ready = 1;
}

void gf_char(unsigned char ch, int clr, int x, int y)
{
#ifdef MDK_NATIVE
    if (native2d_char(font8, ch, clr, x, y)) return;
#endif
    int pitch, i;
    unsigned short *dest;
    unsigned char *src;
    lockFrame(&dest, &pitch);
    pitch >>= 1;
    src = font8 + ch * 8;
    clr = palette_remap[clr]; /* The incoming palette index becomes a remapped glyph colour. */
    dest += y * pitch + x;
    for (i = 0; i < 8; i++) {
        if (*src & 0x80) *dest = clr;
        ++dest;
        if (*src & 0x40) *dest = clr;
        ++dest;
        if (*src & 0x20) *dest = clr;
        ++dest;
        if (*src & 0x10) *dest = clr;
        ++dest;
        if (*src & 0x08) *dest = clr;
        ++dest;
        if (*src & 0x04) *dest = clr;
        ++dest;
        if (*src & 0x02) *dest = clr;
        ++dest;
        if (*src & 0x01) *dest = clr;
        dest += pitch - 7;
        ++src;
    }
    unlockFrame();
}

void gf_text(int clr, int x, int y, char *text)
{
    int i, n;
    if (!fonts_ready)
        gf_font_init();
    n = strlen(text);
    for (i = 0; i < n; i++) {
        gf_char(text[i], clr, x, y);
        x += 8;
    }
}

void gf_text_highlight(int left, int top, int right, int bottom)
{
    int inner, outer;
    if (left < 2) left = 2;
    if (right > 597) right = 597;
    if (top < 0) top = 0;
    if (bottom > 357) bottom = 357;
    highlight_time += g_timing.dt_ticks;
    if (highlight_time & 8) {
        inner = 1;
        outer = 2;
    } else {
        inner = 2;
        outer = 1;
    }
    gf_rect(inner, left - 1, top + 1, right + 1, bottom + 1);
    gf_rect(outer, left - 2, top, right + 2, bottom + 2);
}

int gf_text_bigwidth(char *s)
{
    int offset;
    int w = 0;
    int *table;
    while (*s) {
        table = (int *)fontbig;
        offset = table[(unsigned char)*s++];
        if (!offset)
            w += BIG_GLYPH_SPACE;
        else {
            Glyph *g = (Glyph *)(fontbig + offset);
            w += g->width;
        }
    }
    return w;
}

void gf_text_bigleft(int highlight, int left, int y, char *text)
{
    int i, j, k, row, x, pitch, offset, h, w, above, below;
    unsigned short *frame, *dest;
    unsigned char *src;
    Glyph *g;
    if (!fonts_ready)
        gf_font_init();
#ifdef MDK_NATIVE
    if (!native2d_text(fontbig, BIG_GLYPH_SPACE, left, y, text, 1, &x))
#endif
    {
        lockFrame(&frame, &pitch);
        pitch >>= 1;
        x = left;
        while (*text) {
            k = *text++;
            offset = *(int *)(fontbig + k * 4);
            if (!offset)
                x += BIG_GLYPH_SPACE;
            else {
                g = (Glyph *)(fontbig + offset);
                above = g->above;
                below = g->below;
                h = above + below + 1;
                w = g->width;
                row = y - above;
                dest = frame + row * pitch;
                dest += x;
                src = g->pixels;
                for (i = 0; i < h; i++) {
                    for (j = 0; j < w; j++) {
                        if (*src)
                            *dest = palette_remap[*src];
                        ++src;
                        ++dest;
                    }
                    dest += pitch - w;
                }
                x += w;
            }
        }
        unlockFrame();
    }
    if (highlight)
        gf_text_highlight(left, y - BIG_GLYPH_ASCENT, x, y + 5);
}

void gf_text_bigcen(int highlight, int y, char *text)
{
    int k;
    if (!fonts_ready)
        gf_font_init();
    k = gf_text_bigwidth(text);
    if (k >= 600)
        gf_text_smallcen(highlight, y, text);
    else
        gf_text_bigleft(highlight, (600 - k) / 2, y, text);
}

int gf_text_smallwidth(char *s)
{
    int offset;
    int w = 0;
    int *table;
    while (*s) {
        table = (int *)fontsml;
        offset = table[(unsigned char)*s++];
        if (!offset)
            w += SMALL_GLYPH_SPACE;
        else {
            Glyph *g = (Glyph *)(fontsml + offset);
            w += g->width;
        }
    }
    return w;
}

void gf_text_smallleft(int highlight, int left, int y, char *s)
{
    int i, j, row, k, x, pitch, offset, h, w, above, below;
    unsigned short *frame, *dest;
    unsigned char *src;
    Glyph *g;
    char *text;
    if (!fonts_ready)
        gf_font_init();
    x = left;
#ifdef MDK_NATIVE
    if (!native2d_text(fontsml, SMALL_GLYPH_SPACE, left, y, s, 1, &x))
#endif
    {
        lockFrame(&frame, &pitch);
        pitch >>= 1;
        text = s;
        while (*text) {
            k = *text++;
            k *= 4;
            offset = *(int *)(fontsml + k);
            if (!offset)
                x += SMALL_GLYPH_SPACE;
            else {
                g = (Glyph *)(fontsml + offset);
                above = g->above;
                below = g->below;
                h = above + below + 1;
                w = g->width;
                row = y - above;
                row *= pitch;
                dest = frame + row + x;
                src = g->pixels;
                for (i = 0; i < h; i++) {
                    for (j = 0; j < w; j++) {
                        if (*src)
                            *dest = palette_remap[*src];
                        ++src;
                        ++dest;
                    }
                    dest += pitch - w;
                }
                x += w;
            }
        }
        unlockFrame();
    }
    if (highlight) {
        above = SMALL_GLYPH_ASCENT;
        below = 2;
        if (s[1] == 0 && !isalnum(*s)) {
            int ch = *s;
            offset = *(int *)(fontsml + ch * 4);
            if (offset) {
                g = (Glyph *)(fontsml + offset);
                above = g->above;
                below = g->below;
                x = left + g->width;
            }
        }
        gf_text_highlight(left, y - above, x, y + below);
    }
}

void gf_text_smallcen(int highlight, int y, char *text)
{
    if (!fonts_ready)
        gf_font_init();
    gf_text_smallleft(highlight, (600 - gf_text_smallwidth(text)) / 2, y, text);
}

void gf_text_bigleft_zoom(int highlight, int left, int y, char *text, float zoom)
{
    unsigned char *src, *row, pixel;
    Glyph *g;
    int x, offset, above, below, w, h, top, dx, dy, pitch, start, u, v;
    unsigned short *frame, *line, *dest;
    if (!fonts_ready)
        gf_font_init();
    if (zoom <= 0.05)
        return;
    if (zoom == 1.0) {
        gf_text_bigleft(highlight, left, y, text);
        return;
    }
    x = left;
#ifdef MDK_NATIVE
    if (!native2d_text(fontbig, BIG_GLYPH_SPACE, left, y, text, zoom, &x))
#endif
    {
        lockFrame(&frame, &pitch);
        pitch >>= 1;
        while (*text) {
            offset = ((int *)fontbig)[(unsigned char)*text++];
            if (!offset)
                x += BIG_GLYPH_SPACE * zoom;
            else {
                g = (Glyph *)(fontbig + offset);
                above = g->above;
                below = g->below;
                w = g->width;
                h = above + below + 1;
                top = y - g->above * zoom;
                dx = dy = 65536.0f / zoom;
                start = (above << 16) - (y - top) * dy;
                line = frame + top * pitch + x;
                src = g->pixels;
                for (v = start; v < (h << 16); v += dy) {
                    dest = line;
                    if (v > 0) {
                        offset = v >> 16;
                        offset *= g->width;
                        row = src + offset;
                    } else
                        row = src;
                    for (u = 0; u < (w << 16); u += dx) {
                        pixel = row[u >> 16];
                        if (pixel)
                            *dest = palette_remap[pixel];
                        ++dest;
                    }
                    line += pitch;
                }
                x += w * zoom;
            }
        }
        unlockFrame();
    }
    if (highlight)
        gf_text_highlight(left, y - BIG_GLYPH_ASCENT * zoom, (float)x, y + 5 * zoom);
}

void gf_text_bigcen_zoom(int highlight, int y, char *text, float zoom)
{
    int x;
    if (!fonts_ready)
        gf_font_init();
    if (zoom <= 0.0)
        return;
    x = (600 - gf_text_bigwidth(text) * zoom) / 2;
    if (GAME_STATE.stereo)
        x -= (zoom - 0.5) * stereo_offset * 0.5;
    if (zoom == 1.0)
        gf_text_bigleft(highlight, x, y, text);
    else
        gf_text_bigleft_zoom(highlight, x, y, text, zoom);
}
