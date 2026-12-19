#include <string.h>
#include "inasm.h"
#include "menu.h"

int d3d_selected_option;

#include "video.h"
#include "camera.h"
#include "mdkmem.h"
#include "optd3d_types.h"
#include "keys.h"
#include "mouse.h"
#include "state.h"
TestColor saved_test_colors[4];
int d3d_test_stage;
typedef char *MenuText;
static char *display_title = "Direct3D Configuration";
static char *device_format = "Current device = %s";
static char *not_available = "Not available";
static char *enabled = "On";
static char *disabled = "Off";
static char *alpha_blending = "Alpha Blending";
static char *stippled = "Stippled";
static char *direct3d = "Direct3D";
static char *direct3d_shiny = "Direct3D + Shiny";
static MenuText texture_sizes[] = {
    "S (64x64)", "M (128x128)", "L (256x256)", "XL (512x512) - not 3Dfx"
};
static char *chroma_keying = "Chroma keying";
static char *texture_alpha = "Texture alpha";
static char *blit = "Blit";
static char *texture = "Texture";
static MenuText option_names[] = {
    "Bilinear filtering", "Smooth shaded stream", "Masked textures",
    "Texture error detection", "Max texture size", "Kurt is a",
    "Screen fades", "Test"
};
static MenuText test_names[] = {
    "Direct3D features test", "Flat color", "Textured", "Transparency",
    "Gouraud transparency", "Lines", "Gouraud lines", "Transparent lines"
};
static Point3D test_up = {0, 0, -1};
static float test_angle = 0;
static int test_phase = 0;
matdef d3d_test_texture;
Camera saved_test_camera;
byte *d3d_test_pixels;

void matvec_normalise(Point3D *);
static void init_d3d_test(void);
static void close_d3d_test(void);
static void set_test_camera(Point3D *, Point3D *);
static void test_color(TestColor *, int);
static void render_d3d_test(void);
#define LEAVE_D3D_OPTIONS() do { \
    GAME_STATE.menu_mode = SubModeOptions; \
    if (d3d_test_stage) \
        close_d3d_test(); \
} while (0)

void open_d3d(void)
{
    GAME_STATE.menu_mode = SubModeD3D;
    d3d_selected_option = 0;
    d3d_test_stage = 0;
}

void close_d3d(void)
{
    LEAVE_D3D_OPTIONS();
}

static void draw_d3d_option(int row, int selected, int value, int unavailable)
{
    char *text;
    gf_text_smallleft(selected, 100, 64 + 20 * (row + 2), option_names[row]);
    if (unavailable) {
        text = not_available;
    } else {
        switch (row) {
        case 2:
            text = value ? texture_alpha : chroma_keying;
            break;
        case 3:
            text = value ? direct3d : direct3d_shiny;
            break;
        case 4:
            text = texture_sizes[value];
            break;
        case 5:
            text = value ? texture : blit;
            break;
        default:
            text = value ? enabled : disabled;
            break;
        }
    }
    gf_text_smallleft(0, 350, 64 + 20 * (row + 2), text);
}

#define OPT_BILINEAR      0x00001
#define OPT_SMOOTH_STREAM 0x00002
#define OPT_TEXTURE_ALPHA 0x00004
#define OPT_D3D_ERRORS    0x00008
#define OPT_KURT_TEXTURE  0x10000
#define OPT_SCREEN_FADES  0x20000

void update_d3d_options(void)
{
    int row;
    unsigned long toggled;

    if (d3d_test_stage) {
        render_d3d_test();
        return;
    }
    if (keys.escape_key) {
        LEAVE_D3D_OPTIONS();
        return;
    }

    if (options_up() && --d3d_selected_option < 0)
        d3d_selected_option = 8;
    if (options_down() && ++d3d_selected_option >= 9)
        d3d_selected_option = 0;
    if (mouse.mouse_dx || mouse.mouse_dy || mouse.buttons) {
        if (mouse.pointer_x > 590)
            mouse.pointer_x = 590;
        if (mouse.pointer_y > 350)
            mouse.pointer_y = 350;
        if (mouse.pointer_x > 90 && mouse.pointer_x < 510) {
            row = mouse.pointer_y - 50;
            row = row / 20 - 2;
            if (row >= 0 && row < 9)
                d3d_selected_option = row;
        }
    }
    if (options_left() || options_right() || options_click()) {
        switch (d3d_selected_option) {
        case 0:
            renderer_options ^= OPT_BILINEAR;
            begin_scene();
            d3d_reset_batch(&main_batch);
            end_scene();
            break;
        case 3:
            renderer_options ^= OPT_D3D_ERRORS;
            begin_scene();
            d3d_reset_batch(&main_batch);
            end_scene();
            break;
        case 6:
            renderer_options ^= OPT_SCREEN_FADES;
            break;
        case 2:
            toggled = renderer_options ^ OPT_TEXTURE_ALPHA;
            if (device_caps & OPT_TEXTURE_ALPHA)
                renderer_options = toggled;
            else if (renderer_options & OPT_TEXTURE_ALPHA)
                renderer_options = toggled;
            refresh_colors();
            begin_scene();
            d3d_reset_batch(&main_batch);
            end_scene();
            break;
        case 4:
            renderer_options += OPT_SIZE_STEP;
            refresh_colors();
            break;
        case 1:
            renderer_options ^= OPT_SMOOTH_STREAM;
            begin_scene();
            d3d_reset_batch(&main_batch);
            end_scene();
            break;
        case 5:
            renderer_options ^= OPT_KURT_TEXTURE;
            break;
        case 8:
            LEAVE_D3D_OPTIONS();
            return;
        case 7:
            init_d3d_test();
            break;
        }
        config.modified = 1;
    }

    start_frame();
    gf_text_bigcen(0, 31, display_title);
    for (row = 0; row < 7; ++row) {
        switch (row) {
        case 2:
            if (device_caps & OPT_TEXTURE_ALPHA) /* Rows 0-3 select the same-numbered option bits. */
                draw_d3d_option(row, d3d_selected_option == row,
                                renderer_options & (1UL << row), 0);
            else {
                draw_d3d_option(row, d3d_selected_option == row, 0, 0);
                renderer_options &= ~(1UL << row);
            }
            break;
        case 4:
            switch (((long)renderer_options >> OPT_SIZE_SHIFT) & 3) { /* Mask off the sign extension. */
            case 0:
                draw_d3d_option(row, d3d_selected_option == row, 0, 0);
                max_texture_size = 64;
                break;
            case 1:
                draw_d3d_option(row, d3d_selected_option == row, 1, 0);
                max_texture_size = 128;
                break;
            case 2:
                draw_d3d_option(row, d3d_selected_option == row, 2, 0);
                max_texture_size = 256;
                break;
            case 3:
                draw_d3d_option(row, d3d_selected_option == row, 3, 0);
                max_texture_size = 512;
                break;
            }
            break;
        case 3:
            draw_d3d_option(row, d3d_selected_option == row,
                            renderer_options & (1UL << row), 0);
            break;
        case 5:
            draw_d3d_option(row, d3d_selected_option == row, renderer_options & OPT_KURT_TEXTURE, 0);
            break;
        case 6:
            draw_d3d_option(row, d3d_selected_option == row, renderer_options & OPT_SCREEN_FADES,
                            !(device_caps & OPT_SCREEN_FADES));
            break;
        default:
            draw_d3d_option(row, d3d_selected_option == row, renderer_options & (1UL << row),
                            !(device_caps & (1UL << row)));
            break;
        }
    }
    gf_text_smallcen(d3d_selected_option == 7, 244, option_names[7]);
    gf_text_smallcen(d3d_selected_option == 8, 264, gf_text_find("OM_QUIT"));
    draw_pointer(mouse.pointer_x, mouse.pointer_y);
    end_frame();
    finish_frame();
}

float d3d_test_time;
static void init_d3d_test(void)
{
    int x, y;
    byte *pixel;
    saved_test_camera = camera;
    memcpy(saved_test_colors, glass_rgba_or_stream_alpha.test, sizeof(saved_test_colors));
    d3d_test_stage = 1;
    d3d_test_time = 0;
/* Keep the following gaps for the original allocation and release diagnostic line numbers. */


























































































    d3d_test_pixels = MemAllocMsg(256 * 128, "wibble", SOURCE, __LINE__);
    pixel = d3d_test_pixels;
    for (y = 0; y < 128; ++y)
        for (x = 0; x < 256; ++x)
            *pixel++ = ((y ^ x) >> 4) & 1;
    d3d_test_texture.pow2 = 8;
    d3d_test_texture.xsize = 256;
    d3d_test_texture.ysize = 128;
    d3d_test_texture.opts = 0;
    d3d_test_texture.distance.signature = 0x5a0e1bca;
    d3d_test_texture.mmask.xmask = 255;
    d3d_test_texture.bitmap = d3d_test_pixels;
    d3d_test_texture.ymask = -128;
    d3d_test_texture.mmask2.ymask = 0xff00;
    set_palette(menu_palette, 3);
    create_texture(&d3d_test_texture);
}

static void close_d3d_test(void)
{
    camera = saved_test_camera;
    memcpy(glass_rgba_or_stream_alpha.test, saved_test_colors, sizeof(saved_test_colors));









    release_texture(&d3d_test_texture);
    mem_free(d3d_test_pixels, SOURCE, __LINE__);
    d3d_test_stage = 0;
    clearVideo();
    end_frame();
    clearVideo();
}

#define DOT(a, b) ((a)->x * (b)->x + (a)->y * (b)->y + (a)->z * (b)->z)
/* Test camera: two inline cross products (D45), one scale per axis. */
static void set_test_camera(Point3D *eye, Point3D *target)
{
    Point3D forward, right;
    float xscale, yscale, zscale;

    VIEW.width = VIEW.defwidth = 2.4f;
    VIEW.size[0] = 600;
    VIEW.size[1] = 360;
    VIEW.topleft[0] = VIEW.topleft[1] = 0;
    VIEW.centre[0] = 300;
    VIEW.centre[1] = 180;

    forward.x = target->x - eye->x;
    forward.y = target->y - eye->y;
    forward.z = target->z - eye->z;
    matvec_normalise(&forward);
    inasm_MAT_cross(&test_up, &forward, &right);
    matvec_normalise(&right);
    inasm_MAT_cross(&forward, &right, &test_up);

    xscale = 1.0 / (VIEW.width * 0.5f);
    yscale = 1.0 / (VIEW.width * 360.0f * (1.0f / 600.0f) * 0.5);
    zscale = 1.0f;
    VIEW.vrp = *eye;

    VIEW.norm_mat[0][0] = right.x;
    VIEW.norm_mat[0][1] = right.y;
    VIEW.norm_mat[0][2] = right.z;
    VIEW.norm_mat[0][3] = -DOT(&right, eye);

    VIEW.norm_mat[1][0] = test_up.x;
    VIEW.norm_mat[1][1] = test_up.y;
    VIEW.norm_mat[1][2] = test_up.z;
    VIEW.norm_mat[1][3] = -DOT(&test_up, eye);

    VIEW.norm_mat[2][0] = forward.x;
    VIEW.norm_mat[2][1] = forward.y;
    VIEW.norm_mat[2][2] = forward.z;
    VIEW.norm_mat[2][3] = -DOT(&forward, eye);

    VIEW.orth_mat[0][0] = right.x * xscale;
    VIEW.orth_mat[0][1] = right.y * xscale;
    VIEW.orth_mat[0][2] = right.z * xscale;
    VIEW.orth_mat[0][3] = -DOT(&right, eye) * xscale;

    VIEW.orth_mat[1][0] = test_up.x * yscale;
    VIEW.orth_mat[1][1] = test_up.y * yscale;
    VIEW.orth_mat[1][2] = test_up.z * yscale;
    VIEW.orth_mat[1][3] = -DOT(&test_up, eye) * yscale;

    VIEW.orth_mat[2][0] = forward.x * zscale;
    VIEW.orth_mat[2][1] = forward.y * zscale;
    VIEW.orth_mat[2][2] = forward.z * zscale;
    VIEW.orth_mat[2][3] = -DOT(&forward, eye) * zscale;
}

static void test_color(TestColor *color, int intensity)
{
    intensity &= 255;
    if (intensity < 128) {
        color->red = 0;
        color->blue = intensity * 2;
    } else {
        color->blue = 0;
        color->red = (128 - intensity) * 2; /* Above 128 the PC narrows a negative red value to a byte. */
    }
    if (intensity >= 64 && intensity < 192)
        color->green = (intensity - 64) * 2;
    else
        color->green = 0;
    color->alpha = 128;
}

void STREAM_DrawClippedTri(Point3D2D *, Point3D2D *, Point3D2D *, int, int, int);
void draw_line_3d(Point3D2D *, Point3D2D *, int);

static void render_d3d_test(void)
{
    /* The fourth UV reuses the camera target after set_test_camera returns. */
    union {
        Point3D target;
        TexUV last_uv;
    } scratch = {{0, 0, 80}};
    Point3D eye = {160, 160, 210};
    matdef **saved_materials;
    Point3D2D projected[512];
    int i, color, row;
    float cosine, sine;
    Point3D point;
    TexUV uv[3];
    float radius;
    matdef *test_material;

    if (escape_key) {
        close_d3d_test();
        return;
    }
    start_frame();
    test_angle = test_angle - g_frame_dt * 30.0;
    while (test_angle < 0.0) {
        test_angle += 10;
        test_phase = (test_phase + 1) & 255;
    }
    set_test_camera(&eye, &scratch.target);
    for (i = 0; i < 512; ++i) {
        sincosd(i * 10 + test_angle, &sine, &cosine);
        radius = i * 0.5 + 2.0;
        point.x = sine * radius;
        point.y = cosine * radius;
        point.z = sind(i * 90.0 * (1.0 / 512.0)) * 200.0;
        project_point(&VIEW.orth_mat[0][0], &point, &projected[i]);
    }

    saved_materials = materials.matdefindx;
    test_material = &d3d_test_texture;
    materials.matdefindx = &test_material;
    begin_scene();
    begin_batch(&main_batch);

    switch (d3d_test_stage) {
    case 2:
        color = 0;
        uv[0].u = (test_phase & 3) * 64;
        uv[1].u = (test_phase & 3) * 64 + 64;
        uv[1].v = uv[0].v = 0;
        uv[2].u = uv[0].u;
        scratch.last_uv.u = uv[1].u;
        scratch.last_uv.v = uv[2].v = 127;
        break;
    case 3:
        color = -1024;
        break;
    case 4:
        color = -1024;
        break;
    default:
        color = test_phase & 63;
        color = -color;
        break;
    }

    for (row = 0; row < 475; ++row) {
        switch (d3d_test_stage) {
        case 2:
            uv[0].u += 64;
            if (uv[0].u >= 200)
                uv[0].u = 0;
            uv[1].u = scratch.last_uv.u = uv[0].u + 64.0;
            uv[2].u = uv[0].u;
            break;
        case 3:
            test_color(&glass_rgba_or_stream_alpha.test[0], test_phase + row);
            break;
        case 4:
            test_color(&glass_rgba_or_stream_alpha.test[0], test_phase + row);
            test_color(&glass_rgba_or_stream_alpha.test[1], test_phase + row + 1);
            test_color(&glass_rgba_or_stream_alpha.test[2], test_phase + row + 36);
            test_color(&glass_rgba_or_stream_alpha.test[3], test_phase + row + 37);
            break;
        default:
            if (--color <= -64)
                color = -1;
            break;
        }

        if (d3d_test_stage == 4) {
            STREAM_DrawClippedTri(&projected[row], &projected[row + 1], &projected[row + 36],
                                -1029, -1030, -1031);
            STREAM_DrawClippedTri(&projected[row + 1], &projected[row + 36], &projected[row + 37],
                                -1030, -1031, -1032);
        } else if (d3d_test_stage == 5) {
            draw_line_3d(&projected[row], &projected[row + 1], color);
        } else {
            draw_tri(&projected[row], &projected[row + 1], &projected[row + 36],
                                &uv[0], &uv[1], &uv[2], color);
            draw_tri(&projected[row + 1], &projected[row + 36], &projected[row + 37],
                                &uv[1], &uv[2], &scratch.last_uv, color);
        }
    }

    if (d3d_test_stage == 7 || d3d_test_stage == 6) {
        glass_rgba_or_stream_alpha.test[0].green = 0;
        glass_rgba_or_stream_alpha.test[0].blue = 0;
        glass_rgba_or_stream_alpha.test[0].red = 255;
        glass_rgba_or_stream_alpha.test[0].alpha = 128;
        for (row = 128; row != 320; ++row) {
            projected[0].sx = 100;
            projected[1].sx = 500;
            projected[0].sy = projected[1].sy = row;
            if (d3d_test_stage == 6)
                draw_effect(&projected[0], &projected[1], 17, 37);
            else
                draw_line_3d(&projected[0], &projected[1], -1024);
        }
    }

    end_batch(&main_batch);
    end_scene();
    materials.matdefindx = saved_materials;
    gf_text_bigcen(0, 31, test_names[0]);
    gf_text_bigcen(0, 95, test_names[d3d_test_stage]);
    end_frame();
    finish_frame();
    d3d_test_time += g_frame_dt;
    if (d3d_test_time > D3D_STAGE_SECONDS) {
        d3d_test_time = 0;
        if (++d3d_test_stage >= D3D_STAGE_LIMIT)
            close_d3d_test();
    }
}
