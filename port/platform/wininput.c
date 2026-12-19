#include "backend.h"
#include "layout.h"
#include "gl.h"
#include "state.h"
#include "mouse.h"
#include <math.h>

int cursor_dx, cursor_dy, cursor_buttons;
int di_mouse_acquired, di_keyboard_acquired;
static int cursor_wheel;
static float cursor_x, cursor_y;
static bool cursor_moved, relative;
static SDL_Gamepad *pad;
static bool initialized;

void reset_input(void)
{
    SDL_zero(*key_bits);
    cursor_dx = cursor_dy = cursor_buttons = cursor_wheel = 0;
}

void mouse_event(const SDL_Event *event)
{
    static const int masks[] = {0, 1, 4, 2, 8};
    if (event->type == SDL_EVENT_MOUSE_MOTION) {
        cursor_dx += (int)event->motion.xrel;
        cursor_dy += (int)event->motion.yrel;
        cursor_x = event->motion.x;
        cursor_y = event->motion.y;
        cursor_moved = true;
    } else if (event->type == SDL_EVENT_MOUSE_WHEEL) {
        int direction = event->wheel.direction == SDL_MOUSEWHEEL_FLIPPED ? -120 : 120;
        cursor_wheel += (int)(event->wheel.y * direction);
    } else if (event->button.button < SDL_arraysize(masks)) {
        int bit = masks[event->button.button];
        if (event->type == SDL_EVENT_MOUSE_BUTTON_DOWN)
            cursor_buttons |= bit;
        else
            cursor_buttons &= ~bit;
    }
}

/* Menu input always follows the page, including over a retained view.
 * Convert drawable pixels back to SDL window coordinates for the mouse. */
static SDL_FRect screen_scale(void)
{
    int w, h;
    SDL_GetWindowSize(game_window, &w, &h);
    if (gl_enabled && video.fill) {
        int dw, dh;
        SDL_GetWindowSizeInPixels(game_window, &dw, &dh);
        SDL_Rect r = page_placement(dw, dh).pixels;
        if (w && h && r.w && r.h) {
            float sx = (float)w / dw, sy = (float)h / dh;
            return (SDL_FRect){r.x * sx, (dh - r.y - r.h) * sy,
                               r.w * sx / 640, r.h * sy / 480};
        }
    }
    float scale = SDL_max(SDL_min(w / 640.0f, h / 480.0f), 0.001f);
    return (SDL_FRect){(w - 640 * scale) / 2, (h - 480 * scale) / 2, scale, scale};
}

/* Menus draw their own pointer. There the system cursor stays free, so the
 * window can be left or resized; play captures it while the window has focus. */
static bool in_menu(void)
{
    return GAME_STATE.game_state == 0 || GAME_STATE.menu_mode != SubModeNone;
}

static void update_capture(void)
{
    bool want = game_window && di_mouse_acquired && window_active && !in_menu();
    if (want == relative)
        return;
    relative = want;
    SDL_SetWindowRelativeMouseMode(game_window, want);
    if (!want && window_active) {
        SDL_FRect p = screen_scale();
        SDL_WarpMouseInWindow(game_window, p.x + (mouse.pointer_x + video_left + 0.5f) * p.w,
                              p.y + (mouse.pointer_y + video_top + 0.5f) * p.h);
    }
    cursor_dx = cursor_dy = 0;
    cursor_moved = false;
}

void sample_mouse(int *buttons, int *dx, int *dy, int *wheel)
{
    pumpEvents();
    update_capture();
    if (in_menu() && cursor_moved && game_window) {
        /* The menu pointer follows the system cursor. */
        SDL_FRect p = screen_scale();
        cursor_dx = (int)SDL_floorf((cursor_x - p.x) / p.w) - video_left - mouse.pointer_x;
        cursor_dy = (int)SDL_floorf((cursor_y - p.y) / p.h) - video_top - mouse.pointer_y;
    }
    cursor_moved = false;
    *buttons = cursor_buttons;
    *dx = cursor_dx;
    *dy = cursor_dy;
    *wheel = cursor_wheel;
    cursor_dx = cursor_dy = cursor_wheel = 0;
}

static void init_joystick(void)
{
    if (pad && !SDL_GamepadConnected(pad)) {
        SDL_CloseGamepad(pad);
        pad = NULL;
    }
    if (!pad && initialized) {
        int count;
        SDL_JoystickID *ids = SDL_GetGamepads(&count);
        for (int i = 0; i < count && !pad; ++i)
            pad = SDL_OpenGamepad(ids[i]);
        SDL_free(ids);
    }
}

void joystick_caps(int *buttons, int *axes)
{
    init_joystick();
    *buttons = *axes = 0;
    if (pad) {
        for (int i = 0; i < SDL_GAMEPAD_BUTTON_COUNT && i < 31; ++i)
            if (SDL_GamepadHasButton(pad, (SDL_GamepadButton)i))
                *buttons = i + 1;
        for (int i = 0; i < 6; ++i)
            if (SDL_GamepadHasAxis(pad, (SDL_GamepadAxis)i))
                *axes = i + 1;
    }
}

void sample_joystick(int mask, float *axes, int *buttons)
{
    pumpEvents();
    init_joystick();
    *buttons = 0;
    for (int i = 0; i < 6; ++i) {
        float value = 0;
        if (pad && (mask & (1 << i))) {
            int raw = SDL_GetGamepadAxis(pad, (SDL_GamepadAxis)i);
            value = raw / (raw < 0 ? 32768.0f : 32767.0f);
        }
        axes[i] = fabsf(value) < 0.2f ? 0 : value;
    }
    if (pad)
        for (int i = 0; i < SDL_GAMEPAD_BUTTON_COUNT && i < 31; ++i)
            if (SDL_GetGamepadButton(pad, (SDL_GamepadButton)i))
                *buttons |= 1 << i;
}

void init_direct_input(void *instance, void *window)
{
    (void)instance;
    if (!initialized)
        initialized = SDL_InitSubSystem(SDL_INIT_GAMEPAD);
    reset_input();
    di_keyboard_acquired = 1;
    di_mouse_acquired = relative = window && SDL_SetWindowRelativeMouseMode(window, true);
    init_joystick();
}

void shutdown_direct_input(void)
{
    if (pad)
        SDL_CloseGamepad(pad);
    pad = NULL;
    if (initialized)
        SDL_QuitSubSystem(SDL_INIT_GAMEPAD);
    initialized = false;
    if (relative && game_window)
        SDL_SetWindowRelativeMouseMode(game_window, false);
    relative = false;
    di_keyboard_acquired = di_mouse_acquired = 0;
    reset_input();
}
