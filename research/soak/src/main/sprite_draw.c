/* Inferred path main/sprite_draw.c from the PC function group. */
#include <string.h>
#include "gfx_rle.h"
#include "materials.h"
#include "drawtri.h"

enum { RUN_REPEAT = 0x80, RUN_LINE_END = 0xfe, RUN_END = 0xff };

#pragma pack(1)
typedef struct {
    int left, top, right, bottom;
} SpriteBounds;

#pragma pack()
#include "render_texture.h"

#define OPT_KURT_TEXTURE 0x10000
#define SPRITE_MIN_TEXTURE_SIZE 128

static matdef sprite_material;
#define SPRITE_TEXTURE ((TextureSlot *)sprite_material.texture)
static byte sprite_pixels[SCREEN_WIDTH * SCREEN_HEIGHT];
static matdef *sprite_materials[] = { &sprite_material };

extern int renderer_options;
float sprite_depth;

void suspend_scene(void);
void resume_scene(void);
void evict_texture(TextureSlot *texture);
int load_texture_surface(TextureSlot *texture);
void d3d_submit_triangle(int, int, struct Vertex *, struct Vertex *, struct Vertex *,
                         TexUV *, TexUV *, TexUV *, int);

void draw_anim(int x, int y, const RleSprite *sprite);
void damp_sprite_draw_d3d(int x, int y, const RleSprite *sprite,
                         const RleSprite *shadow, int dx, int dy);
void rle_blit_to_texture(int x, int y, const RleSize *size, const byte *runs,
                         byte *pixels, int pitch);

/* The first pair starts at the nominal bottom-right corner. Opaque runs
 * tighten it to the content and the final clip clamps it to the viewport. */
int rle_bounds(int x, int y, SpriteBounds *bounds, const RleSize *size,
               const byte *runs)
{
    int column;
    int code, count;

    bounds->left = x + size->width;
    bounds->top = y + size->height;
    bounds->right = x;
    bounds->bottom = y;

    column = x;
    for (;;) {
        code = *runs++;
        if (code == RUN_END)
            break;
        if (code == RUN_LINE_END) {
            column = x;
            ++y;
        } else if (code < RUN_REPEAT) {
            count = code + 1;
            runs += count;
            if (column < bounds->left)
                bounds->left = column;
            column += count;
            if (column > bounds->right)
                bounds->right = column;
            if (y < bounds->top)
                bounds->top = y;
            bounds->bottom = y;
        } else {
            int colour;
            count = code - (RUN_REPEAT - 4);
            colour = *runs++;
            if (colour) {
                if (column < bounds->left)
                    bounds->left = column;
                column += count;
                if (column > bounds->right)
                    bounds->right = column;
                if (y < bounds->top)
                    bounds->top = y;
                bounds->bottom = y;
            } else {
                column += count;
            }
        }
    }

    if (bounds->right <= 0 || bounds->bottom <= 0 ||
        bounds->left >= SCREEN_WIDTH || bounds->top >= SCREEN_HEIGHT)
        return 0;
    if (bounds->left < 0)
        bounds->left = 0;
    if (bounds->top < 0)
        bounds->top = 0;
    if (bounds->right > SCREEN_WIDTH)
        bounds->right = SCREEN_WIDTH;
    if (bounds->bottom > SCREEN_HEIGHT)
        bounds->bottom = SCREEN_HEIGHT;
    return 1;
}

/* Mac name is draw_damp_anim. */
void draw_damp_anim(int x, int y, const RleSprite *sprite,
                      const RleSprite *shadow, int dx, int dy)
{
    if (!(renderer_options & OPT_KURT_TEXTURE)) {
        suspend_scene();
        if (shadow)
            draw_anim(x + dx, y + dy, shadow);
        draw_anim(x, y, sprite);
        resume_scene();
    } else {
        damp_sprite_draw_d3d(x, y, sprite, shadow, dx, dy);
    }
}

#ifdef MDK_NATIVE
#define HOTSPOT_X(sprite) ((sprite)->hotspot_x)
#define HOTSPOT_Y(sprite) ((sprite)->hotspot_y)
#else
/* The on-disk header is four packed 16-bit fields. Read the sign-bearing
 * halves as the upper halves of the overlapping words used by the PC code. */
#define HOTSPOT_X(sprite) (*(const long *)(&(sprite)->height) >> 16)
#define HOTSPOT_Y(sprite) (*(const long *)(&(sprite)->hotspot_x) >> 16)
#endif

/* Mac name is draw_anim. */
void draw_anim(int x, int y, const RleSprite *sprite)
{
    RleSize size;
    long hx, hy;

    if (!sprite)
        return;
    size.width = sprite->width;
    size.height = sprite->height;
    hx = HOTSPOT_X(sprite);
    hy = HOTSPOT_Y(sprite);
    rle_blit(x - hx, y - hy, &size, sprite->runs);
}

void rle_draw_mirrored(int x, int y, int flip_x, int flip_y, const RleSprite *sprite)
{
    RleSize size;
    int hx, hy;
    const byte *runs;

    if (!sprite)
        return;
    size.width = sprite->width;
    size.height = sprite->height;
    hx = HOTSPOT_X(sprite);
    hy = HOTSPOT_Y(sprite);
    runs = sprite->runs;

    if (flip_x) {
        if (flip_y)
            rle_blit_indexed_flipped(x - (size.width - hx), y - (size.height - hy), &size, runs);
        else
            rle_blit_indexed(x - (size.width - hx), y - hy, &size, runs);
    } else {
        if (flip_y)
            rle_blit_flipped(x - hx, y - (size.height - hy), &size, runs);
        else
            rle_blit(x - hx, y - hy, &size, runs);
    }
}

void init_sprite_texture(void)
{
    memset(&sprite_material, 0, sizeof(sprite_material));
    sprite_material.texture = 0;
    sprite_material.opts = 1;
    sprite_material.xsize = SCREEN_WIDTH;
    sprite_material.ysize = SCREEN_HEIGHT;
    sprite_material.bitmap = sprite_pixels;
    create_texture(&sprite_material);
}

void free_sprite_texture(void)
{
    release_texture(&sprite_material);
}

void damp_sprite_draw_d3d(int x, int y, const RleSprite *sprite,
                         const RleSprite *shadow, int dx, int dy)
{
    matdef **old_materials;
    int rows;
    byte *row;
    SpriteBounds bounds, shadow_bounds;
    TexUV uv[4];
    /* Local pair only. The packed file header stores x first. */
    struct { int y, x; } shadow_origin;
    RleSize size, shadow_size;
    int hy, hx;

    if (sprite == 0)
        return;
    size.width = sprite->width;
    size.height = sprite->height;
    hx = HOTSPOT_X(sprite);
    hy = HOTSPOT_Y(sprite);
    if (!rle_bounds(x - hx, y - hy, &bounds, &size, sprite->runs))
        return;

    if (shadow) {
        shadow_size.width = shadow->width;
        shadow_size.height = shadow->height;
        shadow_origin.x = HOTSPOT_X(shadow);
        shadow_origin.y = HOTSPOT_Y(shadow);
        rle_bounds(x + dx - shadow_origin.x, y + dy - shadow_origin.y,
                   &shadow_bounds, &shadow_size, shadow->runs);
        if (shadow_bounds.left < bounds.left)
            bounds.left = shadow_bounds.left;
        if (shadow_bounds.top < bounds.top)
            bounds.top = shadow_bounds.top;
        if (shadow_bounds.right > bounds.right)
            bounds.right = shadow_bounds.right;
        if (shadow_bounds.bottom > bounds.bottom)
            bounds.bottom = shadow_bounds.bottom;
    }

    /* Convert the clipped rectangle to texture dimensions and local coordinates. */
    bounds.right -= bounds.left;
    bounds.bottom -= bounds.top;
    x -= bounds.left;
    y -= bounds.top;
    row = sprite_pixels;
    rows = bounds.bottom;
    while (rows--) {
        memset(row, 0, bounds.right);
        row += SCREEN_WIDTH;
    }
    if (shadow)
        rle_blit_to_texture(x + dx - shadow_origin.x, y + dy - shadow_origin.y, &shadow_size,
                            shadow->runs, sprite_pixels, SCREEN_WIDTH);
    rle_blit_to_texture(x - hx, y - hy, &size, sprite->runs, sprite_pixels, SCREEN_WIDTH);

    /* Upload the sprite and draw its screen-aligned quad. */
    {
        struct Vertex v[4];

        if (bounds.right > SPRITE_MIN_TEXTURE_SIZE)
            SPRITE_TEXTURE->width = bounds.right;
        else
            SPRITE_TEXTURE->width = SPRITE_MIN_TEXTURE_SIZE;
        if (bounds.bottom > SPRITE_MIN_TEXTURE_SIZE)
            SPRITE_TEXTURE->height = bounds.bottom;
        else
            SPRITE_TEXTURE->height = SPRITE_MIN_TEXTURE_SIZE;
        SPRITE_TEXTURE->stride = SCREEN_WIDTH;
        SPRITE_TEXTURE->pixels = sprite_pixels;
        if (SPRITE_TEXTURE->used_in_scene)
            evict_texture(SPRITE_TEXTURE);
        load_texture_surface(SPRITE_TEXTURE);

        v[0].x = v[3].x = bounds.left;
        v[1].x = v[2].x = bounds.right + bounds.left;
        v[0].y = v[1].y = bounds.top;
        v[2].y = v[3].y = bounds.bottom + bounds.top;
        v[0].position[2] = v[1].position[2] = v[2].position[2] = v[3].position[2] = sprite_depth;
        uv[0].u = uv[3].u = uv[0].v = uv[1].v = 0.5f;
        uv[1].u = uv[2].u = bounds.right - 0.5;
        uv[2].v = uv[3].v = bounds.bottom - 0.5;

        old_materials = materials.matdefindx;
        materials.matdefindx = sprite_materials;
        d3d_submit_triangle(0, 0, &v[0], &v[1], &v[2], &uv[0], &uv[1], &uv[2], 0);
        d3d_submit_triangle(0, 0, &v[0], &v[2], &v[3], &uv[0], &uv[2], &uv[3], 0);
        materials.matdefindx = old_materials;
    }
}

/* This is the texture-target copy of the indexed RLE decoder. Clipping assumes a 600 by 360 extent. */
void rle_blit_to_texture(int x, int y, const RleSize *size, const byte *runs,
                         byte *pixels, int pitch)
{
    byte *row, *dest;
    int code, count, colour, column, room;

    if (x >= SCREEN_WIDTH || y >= SCREEN_HEIGHT || x <= -size->width || y <= -size->height)
        return;

    row = pixels + y * pitch + x;
    if (y < 0) {
        for (;;) {
            code = *runs++;
            if (code == RUN_END)
                return;
            if (code == RUN_LINE_END) {
                row += pitch;
                if (++y >= 0)
                    break;
            } else if (code < RUN_REPEAT) {
                count = code + 1;
                runs += count;
            } else {
                ++runs;
            }
        }
    }

    dest = row;
    if (x < 0) {
        column = x;
        for (;;) {
            code = *runs++;
            if (code == RUN_END)
                return;
            if (code == RUN_LINE_END) {
                column = x;
                row += pitch;
                dest = row;
                if (++y >= SCREEN_HEIGHT)
                    return;
            } else if (code < RUN_REPEAT) {
                count = code + 1;
                if (column < 0) {
                    if (column + count > 0) {
                        runs += -column;
                        dest += -column;
                        count += column;
                        column = 0;
                    } else {
                        runs += count;
                        dest += count;
                        column += count;
                        count = 0;
                    }
                }
                while (count-- > 0) {
                    code = *runs++;
                    if (code)
                        *dest = code;
                    ++dest;
                }
            } else {
                count = code - (RUN_REPEAT - 4);
                colour = *runs++;
                if (column < 0) {
                    if (column + count > 0) {
                        count += column;
                        dest += -column;
                        column = 0;
                    } else {
                        dest += count;
                        column += count;
                        count = 0;
                    }
                }
                if (colour) {
                    while (count-- > 0)
                        *dest++ = colour;
                } else {
                    dest += count;
                }
            }
        }
    }
    if (x + size->width >= SCREEN_WIDTH) {
        room = SCREEN_WIDTH - x;
        for (;;) {
            code = *runs++;
            if (code == RUN_END)
                return;
            if (code == RUN_LINE_END) {
                room = SCREEN_WIDTH - x;
                row += pitch;
                dest = row;
                if (++y >= SCREEN_HEIGHT)
                    return;
            } else if (code < RUN_REPEAT) {
                count = code + 1;
                while (room > 0 && count > 0) {
                    --count;
                    code = *runs++;
                    if (code)
                        *dest = code;
                    --room;
                    ++dest;
                }
                runs += count;
            } else {
                count = code - (RUN_REPEAT - 4);
                colour = *runs++;
                if (room <= 0 || !colour) {
                    dest += count;
                    room -= count;
                } else if (room < count) {
                    while (room > 0) {
                        *dest++ = colour;
                        --count;
                        --room;
                    }
                    dest += count;
                } else {
                    room -= count;
                    while (count-- > 0)
                        *dest++ = colour;
                }
            }
        }
    }
    for (;;) {
        code = *runs++;
        if (code == RUN_END)
            return;
        if (code == RUN_LINE_END) {
            row += pitch;
            dest = row;
            if (++y >= SCREEN_HEIGHT)
                return;
        } else if (code < RUN_REPEAT) {
            count = code + 1;
            while (count-- > 0) {
                code = *runs++;
                if (code)
                    *dest = code;
                ++dest;
            }
        } else {
            count = code - (RUN_REPEAT - 4);
            colour = *runs++;
            if (colour) {
                while (count-- > 0)
                    *dest++ = colour;
            } else {
                dest += count;
            }
        }
    }
}
