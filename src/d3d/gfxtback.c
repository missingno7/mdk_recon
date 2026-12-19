/* Sky setup, wrapping and drawing. The PC unit path is inferred.
 * Keep the definitions between includes in place to preserve the original Watcom data order. */
#include "ddraw_types.h"

struct RenderSurface *backdrop_surfaces[3];
SurfaceDesc backdrop_desc[3];

#include "ddraw_pc.h"

int backdrop_origin_y, g_sky_horizon_row, g_sky_offset;

#include "state.h"

int g_sky_bottom_color, secondary_bottom;

#include <string.h>

int backdrop_origin_x, sky_top;

#include "mdk.h"

int secondary_top;

#include "video.h"

/* Traversal gives these the size of one sky and the second-sky flag. */
int sky_texture_offset, sky_texture_shifted;
int g_sky_top_color;

#include "camera.h"

int g_sky_height;

#include "render_texture.h"

#define DDSD_SKY_DIMENSIONS 7

int g_sky_wrap_width;

int backdrop_surface_count = 0;
extern unsigned green_mask_16;
extern RenderSurface *render_target;
extern int video_left, video_top;

void backdrop_setup(void)
{
    unsigned short colors[256];
    SurfaceDesc locked;
    int i = 0;
    int width;
    long result;
    byte *src;
    unsigned short *dest;

    if (green_mask_16 == 0x3e0)
        palette_555(colors, 0, 256, texture_palette);
    else
        palette_565(colors, 0, 256, texture_palette);
    memset(&locked, 0, sizeof(locked));
    locked.size = sizeof(locked);
    backdrop_surfaces[0] = backdrop_surfaces[1] = backdrop_surfaces[2] = NULL;
    backdrop_surface_count = 0;
    width = g_sky_wrap_width;
    while (width) { /* The sky width must fit the three available 640-pixel surface slots. */
        unsigned x, y;
        int height;
        memset(&backdrop_desc[i], 0, sizeof(backdrop_desc[i]));
        backdrop_desc[i].size = sizeof(backdrop_desc[i]);
        backdrop_desc[i].flags = DDSD_SKY_DIMENSIONS;
        if (width > 640)
            backdrop_desc[i].width = 640;
        else
            backdrop_desc[i].width = width;
        width -= backdrop_desc[i].width;
        backdrop_desc[i].caps = DDSCAPS_SYSTEMMEMORY;
        height = g_sky_height;
        backdrop_desc[i].height = height;
        result = direct_draw->methods->CreateSurface(direct_draw, &backdrop_desc[i],
            &backdrop_surfaces[i], NULL);
        if (result) {
            debug_error("Error making bg surfaces");
            goto failed;
        }
        result = backdrop_surfaces[i]->methods->Lock(backdrop_surfaces[i], NULL, &locked, DDLOCK_WAIT, NULL);
        if (result)
            goto failed;
        dest = locked.pixels;
        src = g_sky_pixels + i * 640;
        for (y = 0; y < locked.height; ++y) {
            for (x = 0; x < locked.width; ++x)
                *dest++ = colors[*src++];
            src += g_sky_wrap_width + 4 - locked.width;
            dest += (locked.pitch >> 1) - locked.width;
        }
        backdrop_surfaces[i]->methods->Unlock(backdrop_surfaces[i], locked.pixels);
        ++backdrop_surface_count;
        ++i;
    }
    return;

failed:
    debug_error(d3d_error_string(result));
}

void backdrop_release(void)
{
    int i;
    for (i = 0; i < 3; ++i) {
        if (backdrop_surfaces[i]) {
            backdrop_surfaces[i]->methods->Release(backdrop_surfaces[i]);
            backdrop_surfaces[i] = NULL;
        }
    }
}

void refresh_display(void)
{
    if (backdrop_surfaces[0]) {
        backdrop_release();
        backdrop_setup();
    }
}
void sky_draw(POINT *origin, const POINT *size)
{
    float heading;
    int remaining;
    int piece;
    long result;
    POINT dest_origin = { 0, 0 };
    BlitEffects fill;
    BlitEffects black;
    RECT source;
    RECT dest;
    RECT black_rect;

    heading = VIEW.vpn_ang;
    if (!origin)
        origin = &dest_origin;
    dest_origin.x = origin->x + video_left;
    dest_origin.y = origin->y + video_top;
    origin = &dest_origin;

    if (heading < 0.0)
        heading += 360.0;
    backdrop_origin_x = ((int)(heading * 5.0f) + g_sky_offset) % g_sky_wrap_width;
    backdrop_origin_x -= size->x >> 1;
    if (backdrop_origin_x < 0)
        backdrop_origin_x += g_sky_wrap_width;
    backdrop_origin_y = g_sky_height * VIEW.vpn_final_sin_zang;
    sky_top = backdrop_origin_y + g_sky_horizon_row - (size->y >> 1);

    if (GAME_STATE.backdraw == 0) {
        remaining = size->x;
        memset(&fill, 0, sizeof(fill));
        fill.size = sizeof(fill);
        if (sky_top < 0) {
            dest.left = origin->x;
            dest.right = origin->x + size->x;
            dest.top = origin->y;
            dest.bottom = origin->y - sky_top;
            if (origin->y + size->y <= dest.bottom) {
                dest.bottom = origin->y + size->y;
                remaining = 0;
            }
            fill.fill = palette_remap[g_sky_top_color & 255];
            render_target->methods->Blt(render_target, &dest, NULL, NULL, DDBLT_WAIT | DDBLT_COLORFILL, &fill);
            if (!remaining)
                return;
        }
        if (sky_top + size->y > g_sky_height) {
            dest.left = origin->x;
            dest.right = origin->x + size->x;
            dest.top = origin->y + g_sky_height - sky_top;
            if (dest.top <= origin->y) {
                dest.top = origin->y;
                remaining = 0;
            }
            dest.bottom = origin->y + size->y;
            fill.fill = palette_remap[g_sky_bottom_color & 255];
            render_target->methods->Blt(render_target, &dest, NULL, NULL, DDBLT_WAIT | DDBLT_COLORFILL, &fill);
            if (!remaining)
                return;
        }
        if (!backdrop_surface_count)
            return;
        piece = 0;
        dest.left = origin->x;
        if (sky_top < 0)
            dest.top = origin->y - sky_top;
        else
            dest.top = origin->y;
        source.left = backdrop_origin_x;
        if (sky_top > 0)
            source.top = sky_top;
        else
            source.top = 0;
        source.bottom = g_sky_height;
        dest.bottom = dest.top + source.bottom - source.top;
        if (origin->y + size->y < dest.bottom) {
            source.bottom -= dest.bottom - (origin->y + size->y);
            dest.bottom = origin->y + size->y;
        }
        while (remaining) {
            while (source.left >= backdrop_desc[piece].width) {
                source.left -= backdrop_desc[piece].width;
                if (++piece >= backdrop_surface_count)
                    piece = 0;
            }
            source.right = backdrop_desc[piece].width;
            remaining -= source.right - source.left;
            if (remaining < 0) {
                source.right += remaining;
                remaining = 0;
            }
            dest.right = dest.left + source.right - source.left;
            result = render_target->methods->Blt(render_target, &dest, backdrop_surfaces[piece],
                &source, DDBLT_WAIT, NULL);
            if (result) {
                debug_error("Error blitting backdrop");
                debug_error(d3d_error_string(result));
                return;
            }
            dest.left = dest.right;
            source.left = source.right;
        }
    } else if (GAME_STATE.backdraw == 1) {
        memset(&black, 0, sizeof(black));
        black.size = sizeof(black);
        black.fill = 0;
        if (origin) { /* Always points to dest_origin in this path. */
            black_rect.left = origin->x;
            black_rect.top = origin->y;
            black_rect.right = origin->x + size->x;
            black_rect.bottom = origin->y + size->y;
        } else {
            black_rect.left = black_rect.top = 0;
            black_rect.right = size->x;
            black_rect.bottom = size->y;
        }
        render_target->methods->Blt(render_target, &black_rect, NULL, NULL, DDBLT_WAIT | DDBLT_COLORFILL, &black);
    }
}
