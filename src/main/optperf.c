/* Options performance test and adapter diagnostics. */
#include <stdio.h>
#include "menu.h"
#include "mdkmem.h"
#include "materials.h"
#include "mdkstate.h"
#include "keys.h"
#include "control_data.h"
#include "ddraw_pc.h"

extern matdef test_texture;
extern DrawCaps dd_hardware_caps;




extern unsigned char *test_pixels;
extern float time_total, elapsed;
extern int frame_total, paused, test_done;
void set_palette(unsigned char *, int);






/* Mac spellings with the established PC linkage names. */
#define optperf_init open_performance
#define optperf_finit close_performance
#define draw_bar performance_bar
#define optperf_action performance_menu
#define optperf_diagnostics show_diagnostics
/* Preserve the source line number of the diagnostic below. */

































































/* 0042a8e0 */
void optperf_init(void)
{
    int x, y;
    unsigned char *p;
    menu_mode = 6;
    stop_song();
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
    frame_total = 0;
    elapsed = 0;
    paused = 0;
}

/* Preserve the source line number of the diagnostic below. */






















/* 0042a9ec */
void optperf_finit(void)
{
    release_texture(&test_texture);
    menu_mode = 11;
    if (!game_state)
        start_song();
    mem_free(test_pixels, "..\\mdksrc\\" __FILE__, __LINE__);
}

/* Begin one batch with the synthetic texture. Vertex and UV layouts are
 * provisional and cover only the fields used here. */
#include "drawtri.h"





extern float angle;






void d3d_submit_triangle(int, int, struct Vertex *, struct Vertex *, struct Vertex *,
                         TexUV *, TexUV *, TexUV *, int);

void gf_text(int, int, int, char *);

void optperf_diagnostics(void);
void draw_diagnostic_lines(char *, int *, int *);
extern int show_raw;

extern int cpu_type;
extern char game_version[];
int __stdcall primary_adapter(DrawGUID *, char *, char *, void *);

#define CLIP(v,lo,hi) if ((v) < (lo)) (v) = (lo); else if ((v) > (hi)) (v) = (hi)

/* UNRESOLVED: extent 844 != 824 */
void performance_grid(void)
{
    TexUV uv2, uv1, uv3;
    struct Vertex v[3];
    matdef **saved = materials.active_textures;
    int x, y;
    float s1, c1, s2, c2, s3, c3;
    float ax, ay, bx, by, cx, cy;
    matdef *texture = &test_texture;

    begin_scene();
    begin_batch(&main_batch);
    materials.active_textures = &texture;
    sincos_deg(angle, &s1, &c1);
    sincos_deg(angle + 120.0, &s2, &c2);
    sincos_deg(angle + 240.0, &s3, &c3);
    angle += 3.0;
    ax = s1 * 80;
    ay = c1 * 50;
    bx = s2 * 80;
    by = c2 * 50;
    cx = s3 * 80;
    cy = c3 * 50;
    v[0].z = v[1].z = v[2].z = 0;
    v[0].position[2] = 100;
    v[1].position[2] = 75;
    v[2].position[2] = 50;
    uv1.u = uv3.v = 254;
    uv2.u = uv2.v = uv1.v = uv3.u = 1;
    tri_is_floor = 0;
    for (y = 0; y < 8; ++y) {
        for (x = 0; x < 12; ++x) {
            float dx = x * (580.0f / 12);
            float dy = y * (146.0f / 8);
            v[0].x = ax + dx + (10 + 580.0f/24);
            v[0].y = ay + dy + (210 + 146.0f/16);
            v[1].x = bx + dx + (10 + 580.0f/24);
            v[1].y = by + dy + (210 + 146.0f/16);
            v[2].x = cx + dx + (10 + 580.0f/24);
            v[2].y = cy + dy + (210 + 146.0f/16);
            CLIP(v[0].x, 10, 590);
            CLIP(v[1].x, 10, 590);
            CLIP(v[2].x, 10, 590);
            CLIP(v[0].y, 210, 356);
            CLIP(v[1].y, 210, 356);
            CLIP(v[2].y, 210, 356);
            d3d_submit_triangle(0, 1, &v[0], &v[1], &v[2], &uv1, &uv2, &uv3, 0);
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
    fill_box(2, left, y-12, right, y);
    sprintf(text, "%d", (int)(speed + 0.5));
    draw_text(0, 10 + right, y, text);
}

/* 0042ae18 */
void optperf_action(void)
{
    char raw[80], text[100], *format;
    float average;
    int saved, minutes;
    if (escape_key) {
        optperf_finit();
        return;
    }
    if (keys.pause_key) paused = !paused;
    if (keyinput.item0) {
        elapsed = 0;
        paused = 0;
    }
    if (accept_pressed()) {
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
        gf_text_bigcen(0, 31, resource_find("PRF_TEST"));
        performance_grid();
        elapsed += g_timing.g_frame_dt;
        ++frame_total;
        time_total += g_timing.scale;
        average = time_total / frame_total;
        if (average <= 0.1) average = 0.1;
        if (frame_total > 3600) {
            time_total = average;
            frame_total = 1;
        }
        draw_text(0, 10, 100, resource_find("PRF_P90"));
        draw_text(0, 10, 122, resource_find("PRF_P166"));
        draw_text(0, 10, 144, resource_find("PRF_P200"));
        draw_text(0, 10, 166, resource_find("PRF_THIS"));
        draw_bar(0, 2.83f);
        draw_bar(1, 1.93f);
        draw_bar(2, 1.25f);
        draw_bar(3, average);
        if (show_raw) {
            sprintf(raw, "Raw: %.4f", average);
            gf_text(4, 10, 200, raw);
        }
        format = resource_find("PRF_ELAP");
        minutes = elapsed * (1.0 / 60);
        sprintf(text, format, minutes, elapsed - minutes * 60);
        draw_text(0, 2, 350, text);
        draw_pointer(pointer_x, pointer_y);
        end_frame();
    }
    saved = timer_mode;
    timer_mode = 0;
    timer_frame();
    timer_mode = saved;
}

/* 0042b0d8 */
void optperf_diagnostics(void)
{
    char text[80], *adapter[2], *label;
    int group = 0, line = 0;
    int family;
    start_frame();
    draw_centered(0, 16, resource_find("DIAG95A"));
    draw_centered(0, 32, resource_find("DIAG95B"));
    draw_text(0, 80, 64, resource_find("DG_VERS"));
    label = resource_find("DG_VW95");
    sprintf(text, "%s v%s", label, game_version);
    draw_text(0, 256, 64, text);
    draw_text(0, 80, 87, resource_find("DG_PROC"));
    family = cpu_type & 15;
    switch (cpu_type >> 16) {
    case 0:
        if (family == 5) label = resource_find("DG_PIP");
        else if (family >= 6) label = resource_find("DG_PIPP");
        else label = resource_find("DG_P486");
        break;
    case 1:
        if (family == 5) label = resource_find("DG_PC5");
        else if (family >= 6) label = resource_find("DG_PC6");
        else label = resource_find("DG_P486");
        break;
    case 2:
        if (family == 5) label = resource_find("DG_PAMD5");
        else if (family >= 6) label = resource_find("DG_PAMD6");
        else label = resource_find("DG_P486");
        break;
    default:
        family = cpu_type & 15;
        if (family == 5) label = resource_find("DG_P5");
        else if (family >= 6) label = resource_find("DG_P6");
        else label = resource_find("DG_P486");
        break;
    }
    draw_text(0, 256, 87, label);
    draw_text(0, 100, 105, resource_find("DG_MMX"));
    draw_text(0, 256, 105, resource_find(cpu_type & 256 ? "DG_MMXY" : "DG_MMXN"));
    draw_text(0, 80, 128, resource_find("DG_VID"));
    DirectDrawEnumerateA_thunk(primary_adapter, adapter);
    draw_text(0, 256, 128, adapter[0]);
    draw_text(0, 100, 146, resource_find("DG_VMEM"));
    sprintf(text, "%d.%dMb", dd_hardware_caps.dwVidMemTotal >> 20,
            ((dd_hardware_caps.dwVidMemTotal >> 10) & 1023)*10 >> 10);
    draw_text(0, 256, 146, text);
    draw_text(0, 100, 164, resource_find("DG_VDRIV"));
    draw_text(0, 256, 164, resource_find("DG_VDX"));
    draw_text(0, 100, 182, resource_find("DG_VTYPE"));
    if (!(dd_hardware_caps.dwCaps & 0x08000000))
        label = resource_find("DG_LFB");
    else {
        label = resource_find("DG_BANK");
        draw_diagnostic_lines("DGW_BANK", &group, &line);
    }
    draw_text(0, 256, 182, label);
    if (!group)
        gf_text_bigcen(0, 240, resource_find("DG_OPT"));
    else
        gf_text_bigcen(0, 240, resource_find("DG_WARN"));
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

/* UNRESOLVED: extent 96 != 99 */
void draw_diagnostic_lines(char *key, int *group, int *line)
{
    char *s = resource_find(key);
    char text[80], c, *p;
    int y;
    if (s) {
        do {
            p = text;
            do {
                c = *p++ = *s++;
            } while (c && c != '\\');
            p[-1] = 0;
            y = *group * 5 + (270 + *line * 18);
            draw_centered(0, y, text);
            ++s;
            ++*line;
        } while (c);
        ++*group;
    }
}
