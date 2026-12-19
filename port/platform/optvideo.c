/* Native Video page, one level above the original renderer's Direct3D page. */
#include "gl.h"
#include "menu.h"
#include "mouse.h"
#include <stdio.h>

enum Row {
    DISPLAY, VSYNC, SCALE, MSAA, ANISOTROPY, TEXTURE, UI, PLACEMENT, DEPTH, RENDERER, DIRECT3D, BACK
};

static const enum Row enhanced[] = {
    DISPLAY, VSYNC, SCALE, MSAA, ANISOTROPY, TEXTURE, UI, PLACEMENT, DEPTH, RENDERER, BACK
};
static const enum Row original[] = {DISPLAY, VSYNC, RENDERER, DIRECT3D, BACK};
static const struct {
    char *label;
    const char *key;
} items[] = {
    [DISPLAY]    = {"Display mode", "fullscreen"},
    [VSYNC]      = {"VSync", "vsync"},
    [SCALE]      = {"Render scale", "render_scale"},
    [MSAA]       = {"Anti-aliasing", "msaa"},
    [ANISOTROPY] = {"Anisotropic filtering", "anisotropy"},
    [TEXTURE]    = {"Texture filtering", "texture_filter"},
    [UI]         = {"2D filter", "ui_filter"},
    [PLACEMENT]  = {"View", "view"},
    [DEPTH]      = {"Depth", "depth"},
    [RENDERER]   = {"Renderer", "renderer"},
    [DIRECT3D]   = {"Direct3D options", NULL},
    [BACK]       = {"Back", NULL}
};

static int selected;
static char *error;

void open_video_menu(void)
{
    selected = 0;
    error = NULL;
}

/* Incoming percentages and anisotropy need not be menu presets. Move to
 * the adjacent preset in the chosen direction, wrapping at either end. */
static int step(int current, int direction, const int *values, int count)
{
    for (int i = 0; i < count; ++i) {
        int n = values[direction > 0 ? i : count - 1 - i];
        if (direction > 0 ? n > current : n < current)
            return n;
    }
    return values[direction > 0 ? 0 : count - 1];
}

static const char *next_value(enum Row row, int direction, char number[16])
{
    static const int scales[] = {
        25, 50, 75, 100, 125, 150, 175, 200, 225, 250, 275, 300, 325, 350, 375, 400
    };
    static const char *const filters[] = {[UI_SHARP] = "sharp", [UI_LINEAR] = "linear", [UI_NEAREST] = "nearest"};
    static const char *const sync[] = {"off", "on", "adaptive"};
    int values[5], count = 0, n;
    switch (row) {
    case DISPLAY: return video.fullscreen ? "off" : "desktop";
    /* Adaptive is -1, equivalent to index 2 in the three-way cycle. */
    case VSYNC: return sync[(video.vsync + direction + 3) % 3];
    case SCALE:
        n = step(video.scale, direction, scales, SDL_arraysize(scales));
        break;
    case MSAA:
        values[count++] = 0;
        for (int i = 2; i <= 8; i *= 2)
            if (gl_supports_samples(i))
                values[count++] = i;
        n = step(video.samples, direction, values, count);
        if (n == video.samples)
            return NULL;
        break;
    case ANISOTROPY:
        if (!video.linear || gl_max_anisotropy <= 1)
            return NULL;
        for (int i = 1; i <= gl_max_anisotropy; i *= 2)
            values[count++] = i;
        n = step(video.anisotropy, direction, values, count);
        break;
    case TEXTURE: return video.linear ? "nearest" : "linear";
    case UI: return filters[((int)video.ui_filter + direction + 3) % 3];
    case PLACEMENT: return video.fill ? "original" : "fill";
    case DEPTH: return video.depth ? "off" : "on";
    case RENDERER: return video.enhanced ? "original" : "enhanced";
    default: return NULL;
    }
    snprintf(number, 16, "%d", n);
    return number;
}

static void change(enum Row row, int direction)
{
    char number[16];
    const char *key = items[row].key;
    const char *value = next_value(row, direction, number);
    if (!value)
        return;

    VideoOptions previous = video;
    mdk_video_option(key, value);
    bool ok = true;
    if (row == DISPLAY)
        ok = SDL_SetWindowFullscreen(mdk_window(), video.fullscreen);
    else if (row == VSYNC)
        ok = mdk_apply_vsync();
    else if (gl_enabled && row != RENDERER)
        ok = gl_apply_video(previous);

    error = NULL;
    if (!ok) {
        video = previous;
        error = "Could not apply setting";
    } else if (!mdk_settings_save(key, value)) {
        if (row == RENDERER)
            video = previous;
        error = "Could not save settings.cfg";
    }
    if (error)
        fprintf(stderr, "mdk: %s (%s=%s)\n", error, key, value);
}

static char *display_value(enum Row row, char text[64])
{
    switch (row) {
    case DISPLAY: return video.fullscreen ? "Fullscreen desktop" : "Window";
    case VSYNC: return video.vsync < 0 ? "Adaptive" : video.vsync ? "On" : "Off";
    case SCALE:
        snprintf(text, 64, "%d%%", video.scale);
        break;
    case MSAA:
        if (!gl_supports_samples(2) && !gl_supports_samples(4) && !gl_supports_samples(8))
            return "Not available";
        if (!video.samples)
            return "Off";
        snprintf(text, 64, "%dx", video.samples);
        break;
    case ANISOTROPY:
        if (gl_max_anisotropy <= 1)
            return "Not available";
        if (!video.linear)
            return "Off (nearest)";
        if (video.anisotropy <= 1)
            return "Off";
        snprintf(text, 64, "%dx", video.anisotropy);
        break;
    case TEXTURE: return video.linear ? "Linear" : "Nearest";
    case UI: return video.ui_filter == UI_SHARP ? "Sharp" : video.ui_filter == UI_LINEAR ? "Linear" : "Nearest";
    case PLACEMENT: return video.fill ? "Fill" : "Original";
    case DEPTH: return video.depth ? "On" : "Off";
    case RENDERER:
        snprintf(text, 64, "%s%s", video.enhanced ? "Enhanced" : "Original",
                 video.enhanced != gl_enabled ? " (after restart)" : "");
        break;
    default: return NULL;
    }
    return text;
}

/* Return true to descend into the Direct3D options and feature test. */
bool update_video_menu(void)
{
    const enum Row *rows = gl_enabled ? enhanced : original;
    int count = gl_enabled ? SDL_arraysize(enhanced) : SDL_arraysize(original);
    int top = gl_enabled ? 82 : 108;
    int spacing = gl_enabled ? 24 : 30;
    if (keys.escape_key) {
        GAME_STATE.menu_mode = SubModeOptions;
        return false;
    }

    /* Alt+Enter can change the window independently of settings.cfg. */
    video.fullscreen = (SDL_GetWindowFlags(mdk_window()) & SDL_WINDOW_FULLSCREEN) != 0;
    if (options_up() && --selected < 0)
        selected = count - 1;
    if (options_down() && ++selected >= count)
        selected = 0;
    bool hover = false;
    if (mouse.mouse_dx || mouse.mouse_dy || mouse.buttons) {
        mouse.pointer_x = SDL_min(mouse.pointer_x, 590);
        mouse.pointer_y = SDL_min(mouse.pointer_y, 350);
        /* Text baselines sit six pixels below the middle of a row. */
        int y = mouse.pointer_y - (top - 6 - spacing / 2);
        hover = mouse.pointer_x >= 100 && mouse.pointer_x < 560 && y >= 0 && y < count * spacing;
        if (hover)
            selected = y / spacing;
    }
    int direction = options_left() ? -1 : options_right() ? 1 : 0;
    if (options_click() && (!mouse.buttons || hover))
        direction = 1;
    if (direction) {
        enum Row row = rows[selected];
        if (row == BACK) {
            GAME_STATE.menu_mode = SubModeOptions;
            return false;
        }
        if (row == DIRECT3D)
            return true;
        change(row, direction);
    }

    start_frame();
    gf_text_bigcen(0, 46, "Video");
    for (int i = 0; i < count; ++i) {
        enum Row row = rows[i];
        int y = top + spacing * i;
        char text[64];
        char *value = display_value(row, text);
        if (value) {
            gf_text_smallleft(i == selected, 120, y, items[row].label);
            gf_text_smallleft(0, 355, y, value);
        } else {
            gf_text_smallcen(i == selected, y, items[row].label);
        }
    }
    if (error)
        gf_text_smallcen(0, 348, error);
    draw_pointer(mouse.pointer_x, mouse.pointer_y);
    end_frame();
    finish_frame();
    return false;
}
