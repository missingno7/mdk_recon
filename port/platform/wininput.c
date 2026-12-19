#include "backend.h"
#include <math.h>

int cursor_dx, cursor_dy, cursor_buttons;
int di_mouse_acquired, di_keyboard_acquired;
static int cursor_wheel;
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

void sample_mouse(int *buttons, int *dx, int *dy, int *wheel)
{
    pumpEvents();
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
    di_mouse_acquired = window && SDL_SetWindowRelativeMouseMode(window, true);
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
    if (di_mouse_acquired && game_window)
        SDL_SetWindowRelativeMouseMode(game_window, false);
    di_keyboard_acquired = di_mouse_acquired = 0;
    reset_input();
}
