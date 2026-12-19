/* Options performance test and adapter diagnostics. */
#include <stdio.h>
#include "menu.h"
#include "mdkmem.h"
static int test_done;
#include "materials.h"
#include "mdkstate.h"
#include "keys.h"
#include "control_data.h"
#include "ddraw_pc.h"

#include "win_types.h"
static matdef test_texture;
extern DrawCaps dd_hardware_caps;
#include "fields.h"

static unsigned char *test_pixels;
static float time_total, elapsed;
#ifndef MDK_MOUSE_H
extern int pointer_x; /* mouse.h declares the whole mouse record under this name. */
#endif
static int total_frames, paused;
void set_palette(unsigned char *, int);









/* Preserve the source line number of the diagnostic below. */

































































/* 0042a8e0 */
void optperf_init(void)
{
    int x, y;
    unsigned char *p;
    FIELD(menu_mode) = 6;
    options_stop_sound();
    test_done = 0;
    test_pixels = MemAllocMsg(65536, "wibble", "..\\mdksrc\\" __FILE__, __LINE__);
    p = test_pixels;
    for (y = 0; y < 256; ++y)
        for (x = 0; x < 256; ++x)
            *p++ = y * 3 + x * 7;

    test_texture.pow2 = 8;
    test_texture.xsize = 256;
    test_texture.ysize = 256;
    test_texture.opts = 0;
    test_texture.bitmap = test_pixels;
    test_texture.distance.signature = 0x5a0e1bca;
    test_texture.lookup.xmask = 255;
    test_texture.ymask = 0xffffff00;
    test_texture.mmask2.ymask = 0xff00;
    set_palette(menu_palette, 3);
    create_texture(&test_texture);
    time_total = 0;
    total_frames = 0;
    elapsed = 0;
    paused = 0;
}

/* Preserve the source line number of the diagnostic below. */






















/* 0042a9ec */
void optperf_finit(void)
{
    release_texture(&test_texture);
    FIELD(menu_mode) = 11;
    if (!FIELD(game_state))
        options_start_sound();
    mem_free(test_pixels, "..\\mdksrc\\" __FILE__, __LINE__);
}

/* Begin one batch with the synthetic texture. Vertex and UV layouts are
 * provisional and cover only the fields used here. */
#include "drawtri.h"





int show_raw = 0;
float angle = 0;






void d3d_submit_triangle(int, int, struct Vertex *, struct Vertex *, struct Vertex *,
                         TexUV *, TexUV *, TexUV *, int);

void gf_text(int clr, int x, int y, char *text);

void optperf_diagnostics(void);
void draw_diagnostic_lines(char *, int *, int *);


extern char game_version[];
int __stdcall primary_adapter(DrawGUID *, char *, char *, void *);

#define CLIP(v,lo,hi) if ((v) < (lo)) (v) = (lo); else if ((v) > (hi)) (v) = (hi)

void optperf_draw(void)
{
    struct {                    /* one object in the original frame. Names are ours. */
        TexUV uv[4];            /* square texture, the triangle leaves corner 3 unset */
        struct Vertex v[3];
    } tri;
    matdef **saved = materials.active_textures;
    int x, y;
    float ay, ax, by, bx, cx, cy;
    float s[3], c[3];
    matdef *texture = &test_texture;

    begin_scene();
    begin_batch(&main_batch);
    materials.active_textures = &texture;
    sincosd(angle, &s[0], &c[0]);
    sincosd(angle + 120.0, &s[1], &c[1]);
    sincosd(angle + 240.0, &s[2], &c[2]);
    angle += 3.0;
    ax = s[0] * 80;
    ay = c[0] * 50;
    bx = s[1] * 80;
    by = c[1] * 50;
    cx = s[2] * 80;
    cy = c[2] * 50;
    tri.v[2].z = tri.v[1].z = tri.v[0].z = 0;
    tri.v[0].position[2] = 100;
    tri.v[1].position[2] = 75;
    tri.v[2].position[2] = 50;
    tri.uv[0].v = tri.uv[0].u = 1;
    tri.uv[1].u = 254;
    tri.uv[1].v = 1;
    tri.uv[2].u = 1;
    tri.uv[2].v = 254;
    FIELD(tri_is_floor) = 0;
    for (y = 0; y < 8; ++y) {
        for (x = 0; x < 12; ++x) {
            tri.v[0].x = ax + x * (580.0f / 12) + (10 + 580.0f / 24);
            tri.v[0].y = ay + (y * (146.0f / 8)) + (210 + 146.0f / 16);
            tri.v[1].x = bx + x * (580.0f / 12) + (10 + 580.0f / 24);
            tri.v[1].y = by + (y * (146.0f / 8)) + (210 + 146.0f / 16);
            tri.v[2].x = cx + x * (580.0f / 12) + (10 + 580.0f / 24);
            tri.v[2].y = cy + (y * (146.0f / 8)) + (210 + 146.0f / 16);
            CLIP(tri.v[0].x, 10, 590);
            CLIP(tri.v[1].x, 10, 590);
            CLIP(tri.v[2].x, 10, 590);
            CLIP(tri.v[0].y, 210, 356);
            CLIP(tri.v[1].y, 210, 356);
            CLIP(tri.v[2].y, 210, 356);
            d3d_submit_triangle(0, 1, &tri.v[1], &tri.v[0], &tri.v[2], &tri.uv[1], &tri.uv[0], &tri.uv[2], 0);
        }
    }
    end_batch(&main_batch);
    end_scene();
    materials.active_textures = saved;
}

/* 0042ad68 */
void draw_bar(int index, float average)
{
    int left = 140, right, y;
    char text[12];
    float speed = 125.0 / average;
    right = speed * 360 / 125 + 140;
    y = 100 + index * 22;
    if (right > 500) right = 500;
    gf_fillrect(2, left, y-12, right, y);
    sprintf(text, "%d", (int)(speed + 0.5));
    gf_text_smallleft(0, 10 + right, y, text);
}

/* 0042ae18 */
void optperf_action(void)
{
    char raw[80], text[100], *format;
    float average;
    int saved, minutes;
    if (FIELD(escape_key)) {
        optperf_finit();
        return;
    }
    if (keys.pause_key) paused = !paused;
    if (keyinput.item0) {
        elapsed = 0;
        paused = 0;
    }
    if (options_click()) {
        if (test_done) {
            optperf_finit();
            return;
        }
        test_done = 1;
    }
    if (test_done == 1) {
        optperf_diagnostics();
        return;
    }
    if (paused) {
        elapsed += g_timing.g_frame_dt;
    } else {
        start_frame();
        gf_text_bigcen(0, 31, gf_text_find("PRF_TEST"));
        optperf_draw();
        elapsed += g_timing.g_frame_dt;
        ++total_frames;
        time_total += g_timing.scale;
        average = time_total / total_frames;
        if (average <= 0.1) average = 0.1;
        if (total_frames > 3600) {
            time_total = average;
            total_frames = 1;
        }
        gf_text_smallleft(0, 10, 100, gf_text_find("PRF_P90"));
        gf_text_smallleft(0, 10, 122, gf_text_find("PRF_P166"));
        gf_text_smallleft(0, 10, 144, gf_text_find("PRF_P200"));
        gf_text_smallleft(0, 10, 166, gf_text_find("PRF_THIS"));
        draw_bar(0, 2.83f);
        draw_bar(1, 1.93f);
        draw_bar(2, 1.25f);
        draw_bar(3, average);
        if (show_raw) {
            sprintf(raw, "Raw: %.4f", average);
            gf_text(4, 10, 200, raw);
        }
        format = gf_text_find("PRF_ELAP");
        minutes = elapsed * (1.0 / 60);
        sprintf(text, format, minutes, elapsed - minutes * 60);
        gf_text_smallleft(0, 2, 350, text);
        draw_pointer(pointer_x, pointer_y);
        end_frame();
    }
    saved = FIELD(timer_mode);
    FIELD(timer_mode) = 0;
    timer_frame();
    FIELD(timer_mode) = saved;
}

/* 0042b0d8 */
void optperf_diagnostics(void)
{
    char text[80], *adapter[2], *label;
    int group = 0, line = 0;
    int family;
    start_frame();
    gf_text_smallcen(0, 16, gf_text_find("DIAG95A"));
    gf_text_smallcen(0, 32, gf_text_find("DIAG95B"));
    gf_text_smallleft(0, 80, 64, gf_text_find("DG_VERS"));
    label = gf_text_find("DG_VW95");
    sprintf(text, "%s v%s", label, game_version);
    gf_text_smallleft(0, 256, 64, text);
    gf_text_smallleft(0, 80, 87, gf_text_find("DG_PROC"));
    family = GAME_STATE.cpu_type & 15;
    switch (GAME_STATE.cpu_type >> 16) {
    case 0:
        if (family == 5) label = gf_text_find("DG_PIP");
        else if (family >= 6) label = gf_text_find("DG_PIPP");
        else label = gf_text_find("DG_P486");
        break;
    case 1:
        if (family == 5) label = gf_text_find("DG_PC5");
        else if (family >= 6) label = gf_text_find("DG_PC6");
        else label = gf_text_find("DG_P486");
        break;
    case 2:
        if (family == 5) label = gf_text_find("DG_PAMD5");
        else if (family >= 6) label = gf_text_find("DG_PAMD6");
        else label = gf_text_find("DG_P486");
        break;
    default:
        family = GAME_STATE.cpu_type & 15;
        if (family == 5) label = gf_text_find("DG_P5");
        else if (family >= 6) label = gf_text_find("DG_P6");
        else label = gf_text_find("DG_P486");
        break;
    }
    gf_text_smallleft(0, 256, 87, label);
    gf_text_smallleft(0, 100, 105, gf_text_find("DG_MMX"));
    gf_text_smallleft(0, 256, 105, gf_text_find(GAME_STATE.cpu_type & 256 ? "DG_MMXY" : "DG_MMXN"));
    gf_text_smallleft(0, 80, 128, gf_text_find("DG_VID"));
    DirectDrawEnumerateA_thunk(primary_adapter, adapter);
    gf_text_smallleft(0, 256, 128, adapter[0]);
    gf_text_smallleft(0, 100, 146, gf_text_find("DG_VMEM"));
    sprintf(text, "%d.%dMb", (int)(dd_hardware_caps.dwVidMemTotal >> 20),
            (int)(((dd_hardware_caps.dwVidMemTotal >> 10) & 1023)*10 >> 10));
    gf_text_smallleft(0, 256, 146, text);
    gf_text_smallleft(0, 100, 164, gf_text_find("DG_VDRIV"));
    gf_text_smallleft(0, 256, 164, gf_text_find("DG_VDX"));
    gf_text_smallleft(0, 100, 182, gf_text_find("DG_VTYPE"));
    if (!(dd_hardware_caps.dwCaps & 0x08000000))
        label = gf_text_find("DG_LFB");
    else {
        label = gf_text_find("DG_BANK");
        draw_diagnostic_lines("DGW_BANK", &group, &line);
    }
    gf_text_smallleft(0, 256, 182, label);
    if (!group)
        gf_text_bigcen(0, 240, gf_text_find("DG_OPT"));
    else
        gf_text_bigcen(0, 240, gf_text_find("DG_WARN"));
    draw_pointer(pointer_x, pointer_y);
    end_frame();
    timer_frame();
}

/* 0042b440 */
int __stdcall primary_adapter(DrawGUID *guid, char *description, char *driver, void *context)
{
    char **result = context;
    if (guid)
        return 1;
    result[0] = description;
    result[1] = driver;
    return 0;
}

/* Draws the lines of one text, split at each backslash. */
void draw_diagnostic_lines(char *key, int *group, int *line)
{
    char *p = gf_text_find(key);
    char *out, c, text[80];
    int y;

    if (!p)
        return;
    do {
        out = text;
        while ((*out++ = c = *p++) && c != '\\')
            ;
        out[-1] = 0;
        y = 270 + *line * 18 + *group * 5;
        gf_text_smallcen(0, y, text);
        ++p;
        ++*line;
    } while (c);
    ++*group;
}
