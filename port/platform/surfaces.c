/* The tunnel background is a 600 by 360 RGB565 surface. The shared
 * renderer splits its scrolling wrap into up to four rectangle copies. */
#include "stream_render.h"
#include <stdlib.h>
#include <string.h>

unsigned short *screen_pixels(void);

typedef struct {
    StreamSurface base;
    SurfaceDesc desc;
} Background;

static unsigned long WINAPI release(StreamSurface *surface)
{
    free(((Background *)surface)->desc.pixels);
    free(surface);
    return 0;
}

static long WINAPI lock(StreamSurface *surface, RECT *rect, SurfaceDesc *out, DWORD flags, void *event)
{
    (void)flags;
    (void)event;
    if (rect)
        return -1;
    *out = ((Background *)surface)->desc;
    return 0;
}

static long WINAPI unlock(StreamSurface *surface, void *pixels)
{
    (void)surface;
    (void)pixels;
    return 0;
}

static long WINAPI create(StreamDirectDraw *draw, SurfaceDesc *desc, StreamSurface **out, void *owner)
{
    static StreamSurfaceVtable ops = {.release = release, .lock = lock, .unlock = unlock};
    (void)draw;
    (void)owner;
    if (desc->width != 600 || desc->height != 360)
        return -1;
    Background *bg = calloc(1, sizeof *bg);
    if (!bg)
        return -1;
    bg->base.vtbl = &ops;
    bg->desc = *desc;
    bg->desc.pitch = desc->width * 2;
    bg->desc.pixels = calloc(desc->height, bg->desc.pitch);
    if (!bg->desc.pixels) {
        free(bg);
        return -1;
    }
    *out = &bg->base;
    return 0;
}

static long WINAPI blit(StreamSurface *target, RECT *dst, StreamSurface *source, RECT *src,
                        DWORD flags, void *effects)
{
    (void)target;
    (void)flags;
    (void)effects;
    const SurfaceDesc *desc = &((Background *)source)->desc;
    int w = src->right - src->left, h = src->bottom - src->top;
    if (w < 0 || h < 0 || src->left < 0 || src->top < 0 || src->right > (long)desc->width ||
        src->bottom > (long)desc->height || dst->left < 0 || dst->top < 0 ||
        dst->left + w > 640 || dst->top + h > 480)
        return -1;
    const unsigned short *in = desc->pixels;
    unsigned short *out = screen_pixels();
    for (int y = 0; y < h; ++y)
        memcpy(out + (dst->top + y) * 640 + dst->left,
               in + (src->top + y) * desc->width + src->left, w * sizeof *in);
    return 0;
}

static StreamDirectDrawVtable draw_ops = {.create_surface = create};
static StreamDirectDraw draw = {&draw_ops};
static StreamSurfaceVtable target_ops = {.blt = blit};
static StreamSurface screen = {&target_ops};
StreamDirectDraw *direct_draw = &draw;
StreamSurface *render_target = &screen;

const char *d3d_error_string(long result)
{
    return result ? "Cannot create or lock the tunnel background" : "OK";
}
