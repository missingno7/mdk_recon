#include <math.h>
#include <stdio.h>

#include "geometry.h"
#include "menu.h"
#include "mdkmem.h"

#include "drawtri.h"
#include "mdkstate.h"

static matdef perf_texture;
static int perf_frames;
static unsigned char *perf_pixels;
static float perf_elapsed, perf_time;
static float perf_angle = 0;

#define CLIP(v,lo,hi) do { if ((v) < (lo)) (v) = (lo); else if ((v) > (hi)) (v) = (hi); } while (0)

/* Startup speed test for 486-class CPUs. The D3D build sorts triangles without submitting them. */
/* Declaration order affects stack offsets for these equal-sized locals. */
static void speed_grid(void)
{
    int x, y;
    float by, ax, cx, cy, ay, bx;
    float s[3], co[3];
    struct Vertex c, a, b, swap;

    sincosd(perf_angle, &s[0], &co[0]);
    sincosd(perf_angle + 120.0, &s[1], &co[1]);
    sincosd(perf_angle + 240.0, &s[2], &co[2]);
    perf_angle += 3.0;
    ax = s[0] * 80;
    ay = co[0] * 50;
    bx = s[1] * 80;
    by = co[1] * 50;
    cx = s[2] * 80;
    cy = co[2] * 50;
    c.z = b.z = a.z = 0;
    a.position[2] = 100;
    b.position[2] = 75;
    c.position[2] = 50;
    GAME_STATE.tri_is_floor = 0;
    for (y = 0; y < 8; ++y) {
        for (x = 0; x < 12; ++x) {
            /* Centre each rotated triangle in its grid cell. */
            a.x = ax + x * (580.0f / 12) + (10 + 580.0f/24);
            a.y = ay + y * (146.0f / 8) + (210 + 146.0f/16);
            b.x = bx + x * (580.0f / 12) + (10 + 580.0f/24);
            b.y = by + y * (146.0f / 8) + (210 + 146.0f/16);
            c.x = cx + x * (580.0f / 12) + (10 + 580.0f/24);
            c.y = cy + y * (146.0f / 8) + (210 + 146.0f/16);
            CLIP(a.x, 10, 590);
            CLIP(b.x, 10, 590);
            CLIP(c.x, 10, 590);
            CLIP(a.y, 210, 356);
            CLIP(b.y, 210, 356);
            CLIP(c.y, 210, 356);

            if (a.y > b.y) {
                swap = b;
                b = a;
                a = swap;
            }
            if (a.y > c.y) {
                swap = c;
                c = a;
                a = swap;
            }
            if (b.y > c.y) {
                swap = c;
                c = b;
                b = swap;
            }
        }
    }
}

/* Keep the allocation at line 142 and release at line 211 for the original diagnostics. */





















































float measure_speed(void)
{
    int x;
    float average;
    int minutes, saved;
    char text[100], *message;
    unsigned char *p;
    int y;
    float interval, previous, speed;

    perf_pixels = MemAllocMsg(65536, "wibble", SOURCE, __LINE__);
    p = perf_pixels;
    for (y = 0; y < 256; ++y)
        for (x = 0; x < 256; ++x)
            *p++ = ((x * 7 + y * 3) & 15) + 240;

    /* The 256-square bitmap uses the last 16 palette entries. */
    perf_texture.pow2 = 8;
    perf_texture.xsize = 256;
    perf_texture.ysize = 256;
    perf_texture.opts = 0;
    perf_texture.bitmap = perf_pixels;
    perf_texture.distance.MinNonPerspDist = 1.0e16f;
    perf_texture.mmask.xmask = 255;
    perf_texture.ymask = 0xffffff00;
    perf_texture.mmask2.ymask = 0xff00;

    perf_time = 0;
    perf_frames = 0;
    perf_elapsed = 0;
    interval = 0;
    previous = 100;
    message = gf_text_find("FAILWAIT");

    while (perf_elapsed < 10) {
        start_frame();
        speed_grid();
        gf_text_bigcen(0, 200, message);

        perf_elapsed += g_timing.g_frame_dt;
        interval += g_timing.g_frame_dt;
        ++perf_frames;
        perf_time += g_timing.raw_ticks;
        average = perf_time / perf_frames;
        if (average <= SPEED_MIN_AVERAGE) average = SPEED_MIN_AVERAGE;
        speed = SPEED_INDEX_SCALE / average;
        sprintf(text, "%d", (int)(speed + 0.5));
        gf_text_smallleft(0, 300, 300, text);
        minutes = perf_elapsed * (1.0 / 60);
        sprintf(text, "%d:%.1f", minutes, perf_elapsed - minutes * 60);
        gf_text_smallleft(0, 300, 330, text);
        end_frame();

        saved = GAME_STATE.timer_mode;
        GAME_STATE.timer_mode = 0;
        timer_frame();
        GAME_STATE.timer_mode = saved;

        if (interval > 1.0) {
            if (perf_elapsed > 3 && fabs(speed - previous) / speed < 0.05)
                break;
            interval = 0;
            previous = speed;
        }
    }














    mem_free(perf_pixels, SOURCE, __LINE__);
    return speed;
}
