/* Game images stay indexed. All sources are borrowed only during a call. */
#include "native2d.h"
#include "gl.h"
#include "gl_api.h"
#include "core/bytes.h"
#include <string.h>

static GLuint palette;
static Uint32 colors[256];
static bool palette_dirty;

void draw2d_palette(int start, int count, const byte *rgb, bool brighten)
{
    for (int i = start; i < start + count; ++i, rgb += 3) {
        Uint32 color = brighten ? pack_rgb888(rgb[0], rgb[1], rgb[2]) :
                       ((unsigned)rgb[0] << 16) | (rgb[1] << 8) | rgb[2];
        if (color != colors[i]) {
            colors[i] = color;
            palette_dirty = true;
        }
    }
}

static GLuint new_texture(void)
{
    GLuint id;
    gl.GenTextures(1, &id);
    gl.BindTexture(GL_TEXTURE_2D, id);
    gl.TexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
    gl.TexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
    return id;
}

static void bind_palette(void)
{
    if (palette && !palette_dirty)
        return;
    /* Earlier commands must sample the palette in effect at submission. */
    if (palette)
        gl_flush();
    gl.ActiveTexture(GL_TEXTURE1);
    if (!palette) {
        palette = new_texture();
        gl.TexImage2D(GL_TEXTURE_2D, 0, GL_RGB8, 256, 1, 0, GL_BGRA, GL_UNSIGNED_BYTE, NULL);
    }
    gl.TexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, 256, 1, GL_BGRA, GL_UNSIGNED_BYTE, colors);
    gl.ActiveTexture(GL_TEXTURE0);
    palette_dirty = false;
}

enum Format { RAW, SPRITE, INTRO, SCAN };
typedef struct {
    uintptr_t source;
    int w, h;
    enum Format format;
    byte *copy;
    size_t length;
    Uint64 last;
    GLuint texture;
} Image;

static Image cache[512];
static Uint64 serial;

/* The three stream formats have no length field. Walk the current stream to
 * find its end before comparing bytes, even on a hit. A reused allocation
 * can contain a shorter stream with the very same dimensions. */
static size_t sprite(const byte *src, int w, int h, byte *out)
{
    const byte *p = src;
    int x = 0, y = 0;
    while (y < h) {
        int code = *p++;
        if (code == 255)
            break;
        if (code == 254) {
            ++y;
            x = 0;
            continue;
        }
        int count = code < 128 ? code + 1 : code - 124;
        if (out && x < w) {
            byte *row = out + y * w + x;
            int n = SDL_min(count, w - x);
            if (code < 128)
                memcpy(row, p, n);
            else
                memset(row, *p, n);
        }
        p += code < 128 ? count : 1;
        x += count;
    }
    return (size_t)(p - src);
}

/* Intro runs cross rows. Scan skip words leave holes, while literal
 * palette zero in a scan is opaque. Store coverage below the indices. */
static size_t picture_stream(const byte *src, enum Format format, byte *out)
{
    const byte *p = src;
    int at = 0;
    while (at < 600 * 360) {
        int count;
        bool skip = false, repeat = false;
        if (format == SCAN) {
            unsigned code = mdk_u16le(p);
            p += 2;
            if (code == 0xff00)
                break;
            skip = code >= 0x8000 && code < 0xff00;
            count = skip ? code & 0xfff : code < 0x8000 ? 4 * code : code & 255;
        } else {
            int run = (signed char)*p++;
            if (!run)
                break;
            repeat = run > 0;
            count = repeat ? run : -run;
        }
        if (!skip) {
            if (out) {
                int n = SDL_min(count, 600 * 360 - at);
                if (repeat)
                    memset(out + at, *p, n);
                else
                    memcpy(out + at, p, n);
                if (format == SCAN)
                    memset(out + 600 * 360 + at, 255, n);
            }
            p += repeat ? 1 : count;
        }
        at += count;
    }
    return (size_t)(p - src);
}

static bool same_rows(const byte *copy, const byte *src, int w, int h, int stride)
{
    if (w == stride)
        return !memcmp(copy, src, (size_t)w * h);
    for (int y = 0; y < h; ++y)
        if (memcmp(copy + y * w, src + y * stride, w))
            return false;
    return true;
}

static GLuint image(const byte *src, int w, int h, int stride, enum Format format)
{
    if (!src || w < 1 || h < 1 || w > 4096 || h > 4096)
        return 0;
    size_t length = format == RAW ? (size_t)w * h :
                    format == SPRITE ? sprite(src, w, h, NULL) : picture_stream(src, format, NULL);
    Image *entry = cache;
    for (size_t i = 0; i < SDL_arraysize(cache); ++i) {
        Image *item = &cache[i];
        if (item->source == (uintptr_t)src && item->w == w && item->h == h && item->format == format) {
            if (item->length == length && (format == RAW ? same_rows(item->copy, src, w, h, stride) :
                                           !memcmp(item->copy, src, length))) {
                item->last = ++serial;
                return item->texture;
            }
            entry = item;
            break;
        }
        if (item->last < entry->last)
            entry = item;
    }

    int rows = format == SCAN ? h * 2 : h;
    byte *copy = SDL_malloc(length);
    byte *pixels = format == RAW ? copy : SDL_calloc(rows, w);
    if (!copy || !pixels) {
        SDL_free(copy);
        if (format != RAW)
            SDL_free(pixels);
        return 0;
    }
    if (format == RAW) {
        for (int y = 0; y < h; ++y)
            memcpy(copy + y * w, src + y * stride, w);
    } else {
        memcpy(copy, src, length);
        if (format == SPRITE)
            sprite(src, w, h, pixels);
        else
            picture_stream(src, format, pixels);
    }
    if (entry->texture)
        gl_release(entry->texture);
    SDL_free(entry->copy);
    *entry = (Image){(uintptr_t)src, w, h, format, copy, length, ++serial, new_texture()};
    gl.PixelStorei(GL_UNPACK_ALIGNMENT, 1);
    gl.TexImage2D(GL_TEXTURE_2D, 0, GL_R8, w, rows, 0, GL_RED, GL_UNSIGNED_BYTE, pixels);
    gl.PixelStorei(GL_UNPACK_ALIGNMENT, 4);
    if (format != RAW)
        SDL_free(pixels);
    return entry->texture;
}

static void blit(GLuint id, SDL_FRect dst, SDL_FRect src, int key)
{
    if (id) {
        bind_palette();
        gl_quad(INDEXED, id, dst, src, (SDL_FColor){0, key, 0, 1});
    }
}

int native2d_rle(int x, int y, int w, int h, const byte *runs, int flip_x, int flip_y)
{
    if (!gl_enabled)
        return 0;
    if (x < 600 && x > -w && y < 360 && y > -h) {
        SDL_FRect src = {flip_x ? w : 0, flip_y ? h : 0, flip_x ? -w : w, flip_y ? -h : h};
        blit(image(runs, w, h, 0, SPRITE), (SDL_FRect){x,y,w,h}, src, 0);
    }
    return 1;
}

int native2d_hud(const byte *src, const int *size, const int *pos, const int *destsize, byte key)
{
    if (!gl_enabled)
        return 0;
    int w = destsize[0], h = destsize[1];
    blit(image(src, w, h, size[0], RAW), (SDL_FRect){pos[0], pos[1], w, h}, (SDL_FRect){0,0,w,h}, key);
    return 1;
}

int native2d_scaled(const BLIT *b)
{
    if (!gl_enabled)
        return 0;
    int w = (b->image_width * b->scale_x) >> 8, h = (b->image_height * b->scale_y) >> 8;
    if (w <= 0 || h <= 0)
        return 1;
    int x = b->x - w / 2, y = b->y - h / 2;
    int left = SDL_max(x, VIEW.topleft[0]), top = SDL_max(y, VIEW.topleft[1]);
    int right = SDL_min(x + w, VIEW.topleft[0] + VIEW.size[0]);
    int bottom = SDL_min(y + h, VIEW.topleft[1] + VIEW.size[1]);
    if (right <= left || bottom <= top)
        return 1;
    float u = (float)b->image_width / w, v = (float)b->image_height / h;
    SDL_FRect dst = {left, top, right - left, bottom - top};
    SDL_FRect src = {(left - x) * u, (top - y) * v, dst.w * u, dst.h * v};
    blit(image(b->image, b->image_width, b->image_height, b->image_width, RAW), dst, src, 0);
    return 1;
}

int native2d_picture(int x, int y, int w, int h, const byte *picture)
{
    if (!gl_enabled)
        return 0;
    blit(image(picture, w, h, w, RAW), (SDL_FRect){x,y,w,h}, (SDL_FRect){0,0,w,h}, -1);
    return 1;
}

int native2d_scan(const byte *scan)
{
    if (!gl_enabled)
        return 0;
    SDL_FRect view = {0,0,600,360};
    blit(image(scan, 600, 360, 0, SCAN), view, view, -2);
    return 1;
}

int native2d_intro(const byte *src)
{
    if (!gl_enabled)
        return 0;
    SDL_FRect view = {0,0,600,360};
    blit(image(src, 600, 360, 0, INTRO), view, view, -1);
    return 1;
}

/* Allocate only glyphs the game actually requests. Some fonts are loaded
 * as part of a larger archive and have no independently supplied length. */
enum { ATLAS_SIZE = 1024 };
typedef struct {
    int x, y, w, h;
    byte *copy;
} Cell;
typedef struct {
    uintptr_t font;
    GLuint texture;
    int x, y, row;
    Cell cells[256];
} Atlas;
static Atlas fixed, small_font, large_font;

static void clear_atlas(Atlas *a)
{
    for (int i = 0; i < 256; ++i)
        SDL_free(a->cells[i].copy);
    SDL_zero(*a);
}

static void glyph(Atlas *a, const byte *font, byte ch, const byte *pixels, int w, int h,
                  SDL_FRect dst, int color)
{
    if (w <= 0 || h <= 0)
        return;
    Cell *c = &a->cells[ch];
    int length = a == &fixed ? 8 : w * h;
    if (a->font != (uintptr_t)font || (c->copy && (w != c->w || h != c->h ||
                                                  memcmp(c->copy, pixels, length)))) {
        if (a->texture)
            gl_release(a->texture);
        clear_atlas(a);
    }
    if (!c->copy) {
        if (a->x + w + 2 > ATLAS_SIZE) {
            a->x = 0;
            a->y += a->row;
            a->row = 0;
        }
        if (a->y + h + 2 > ATLAS_SIZE) {
            gl_release(a->texture);
            clear_atlas(a);
        }
        if (!a->texture) {
            a->texture = new_texture();
            a->font = (uintptr_t)font;
            gl.TexImage2D(GL_TEXTURE_2D, 0, GL_R8, ATLAS_SIZE, ATLAS_SIZE, 0, GL_RED, GL_UNSIGNED_BYTE, NULL);
        }
        /* A transparent gutter isolates bilinear samples from adjacent letters. */
        byte *tile = SDL_calloc(h + 2, w + 2);
        byte *copy = SDL_malloc(length);
        if (!tile || !copy) {
            SDL_free(tile);
            SDL_free(copy);
            return;
        }
        memcpy(copy, pixels, length);
        for (int i = 0; i < h; ++i) {
            byte *row = tile + (i + 1) * (w + 2) + 1;
            if (a == &fixed) {
                for (int j = 0; j < 8; ++j)
                    row[j] = (pixels[i] >> (7 - j)) & 1;
            } else {
                memcpy(row, pixels + i * w, w);
            }
        }
        gl.BindTexture(GL_TEXTURE_2D, a->texture);
        gl.PixelStorei(GL_UNPACK_ALIGNMENT, 1);
        gl.TexSubImage2D(GL_TEXTURE_2D, 0, a->x, a->y, w + 2, h + 2, GL_RED, GL_UNSIGNED_BYTE, tile);
        gl.PixelStorei(GL_UNPACK_ALIGNMENT, 4);
        SDL_free(tile);
        *c = (Cell){a->x + 1, a->y + 1, w, h, copy};
        a->x += w + 2;
        a->row = SDL_max(a->row, h + 2);
    }
    gl_quad(a == &fixed ? MONO : INDEXED, a->texture, dst,
            (SDL_FRect){c->x, c->y, w, h}, (SDL_FColor){color, 0, 0, 1});
}

int native2d_char(const byte *font, byte ch, int color, int x, int y)
{
    if (!gl_enabled)
        return 0;
    bind_palette();
    glyph(&fixed, font, ch, font + ch * 8, 8, 8, (SDL_FRect){x,y,8,8}, color);
    return 1;
}

int native2d_text(const byte *font, int space, int left, int y, const char *text, float scale, int *end)
{
    if (!gl_enabled)
        return 0;
    bind_palette();
    Atlas *a = space == 4 ? &small_font : &large_font;
    int x = left;
    while (*text) {
        byte ch = (byte)*text++;
        unsigned offset = mdk_u32le(font + 4 * ch);
        if (offset == 0) {
            x += space * scale;
            continue;
        }
        const byte *g = font + offset;
        int above = (signed char)g[0], h = above + (signed char)g[1] + 1, w = g[2];
        SDL_FRect dst = {x, y - above * scale, w * scale, h * scale};
        glyph(a, font, ch, g + 3, w, h, dst, 0);
        x += w * scale;
    }
    *end = x;
    return 1;
}

static void fill(int index, int x, int y, int w, int h)
{
    if (w > 0 && h > 0)
        gl_quad(PALETTE_COLOR, 0, (SDL_FRect){x,y,w,h}, (SDL_FRect){0}, (SDL_FColor){index,0,0,1});
}

int native2d_rect(int color, int left, int top, int right, int bottom, int solid)
{
    if (!gl_enabled)
        return 0;
    bind_palette();
    int w = right - left + 1, h = bottom - top + 1;
    if (solid || w <= 2 || h <= 2) {
        fill(color, left, top, w, h);
    } else {
        fill(color, left, top, w, 1);
        fill(color, left, bottom, w, 1);
        fill(color, left, top + 1, 1, h - 2);
        fill(color, right, top + 1, 1, h - 2);
    }
    return 1;
}

int native2d_line(int shade1, int shade2, int x1, int y1, int x2, int y2)
{
    if (!gl_enabled)
        return 0;
    bind_palette();
    gl_fade_line(shade1, shade2, x1, y1, x2, y2);
    return 1;
}

int native2d_disabled(const byte *luts, int x, int y, int w, int h)
{
    if (!gl_enabled)
        return 0;
    /* The demo passes the first glass LUT. Use its generating mix before
     * the colour tree's nearest-palette approximation. */
    if (luts) {
        const byte *c = glass_rgba_or_stream_alpha.glass[0];
        float a = c[3] / 256.0f;
        SDL_FColor tint = {c[2] * a / 255, c[1] * a / 255, c[0] * a / 255, a};
        gl_quad(TINT, 0, (SDL_FRect){x,y,w,h}, (SDL_FRect){0}, tint);
    }
    return 1;
}

/* The context owns all GL names. Never carry them across a window restart. */
void draw2d_reset(void)
{
    for (size_t i = 0; i < SDL_arraysize(cache); ++i)
        SDL_free(cache[i].copy);
    SDL_zeroa(cache);
    clear_atlas(&fixed);
    clear_atlas(&small_font);
    clear_atlas(&large_font);
    palette = 0;
}
