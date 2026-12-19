#include "render.h"
#include <string.h>

int backdrop_origin_y, g_sky_horizon_row, g_sky_offset;
int g_sky_bottom_color, secondary_bottom;
int backdrop_origin_x, sky_top, secondary_top;
int sky_texture_offset, sky_texture_shifted;
int g_sky_top_color, g_sky_height, g_sky_wrap_width;
byte *g_sky_pixels;
static unsigned short *backdrop;

void backdrop_setup(void)
{
    unsigned short colors[256];
    backdrop_release();
    if (!g_sky_pixels || g_sky_wrap_width <= 0 || g_sky_height <= 0)
        return;
    backdrop = SDL_calloc((size_t)g_sky_wrap_width * g_sky_height, sizeof(*backdrop));
    if (!backdrop)
        return;
    for (int i = 0; i < 256; ++i) {
        byte *p = texture_palette + 3 * i;
        unsigned rgb = pack_rgb888(p[0], p[1], p[2]);
        colors[i] = pack_color((byte)(rgb >> 16), (byte)(rgb >> 8), (byte)rgb);
    }
    for (int y = 0; y < g_sky_height; ++y) {
        byte *src = g_sky_pixels + (size_t)y * (g_sky_wrap_width + 4);
        for (int x = 0; x < g_sky_wrap_width; ++x)
            backdrop[(size_t)y * g_sky_wrap_width + x] = colors[src[x]];
    }
}

void backdrop_release(void)
{
    SDL_free(backdrop);
    backdrop = NULL;
}

void refresh_display(void)
{
    if (backdrop)
        backdrop_setup();
}

void sky_draw(POINT *origin, const POINT *size)
{
    float heading = VIEW.vpn_ang;
    int left = origin ? (int)origin->x : 0;
    int top = origin ? (int)origin->y : 0;
    int width = (int)size->x, height = (int)size->y;
    if (g_sky_wrap_width <= 0)
        return;
    if (heading < 0.0)
        heading += 360.0;
    backdrop_origin_x = ((int)(heading * 5.0f) + g_sky_offset) % g_sky_wrap_width;
    backdrop_origin_x -= width >> 1;
    while (backdrop_origin_x < 0)
        backdrop_origin_x += g_sky_wrap_width;
    backdrop_origin_y = (int)(g_sky_height * VIEW.vpn_final_sin_zang);
    sky_top = backdrop_origin_y + g_sky_horizon_row - (height >> 1);

    unsigned short *frame = screen_pixels();
    for (int y = SDL_max(-top, 0); y < SDL_min(height, 360 - top); ++y) {
        int x = SDL_max(-left, 0);
        int remaining = SDL_min(width, 600 - left) - x;
        if (remaining <= 0)
            continue;
        unsigned short *dest = frame + (video_top + top + y) * 640 + video_left + left + x;
        int row = sky_top + y;
        if (GAME_STATE.backdraw == 1) {
            memset(dest, 0, (size_t)remaining * sizeof(*dest));
        } else if (GAME_STATE.backdraw == 0) {
            if (row < 0 || row >= g_sky_height) {
                int color = row < 0 ? g_sky_top_color : g_sky_bottom_color;
                draw_palette_span(dest, color & 255, remaining);
            } else if (backdrop) {
                int start = (backdrop_origin_x + x) % g_sky_wrap_width;
                while (remaining) {
                    int piece = SDL_min(remaining, g_sky_wrap_width - start);
                    memcpy(dest, backdrop + (size_t)row * g_sky_wrap_width + start,
                           (size_t)piece * sizeof(*dest));
                    remaining -= piece;
                    dest += piece;
                    start = 0;
                }
            }
        }
    }
}
