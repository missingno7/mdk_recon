/* Inferred path: share/wininput.c. */
#include "mdk.h"
#include "config.h"
#include "platform_input.h"
#include <math.h>
#include <stdio.h>
#include <string.h>

/* Axes and buttons returned by the WinMM joystick API. */
#define JOY_RETURN_X 1
#define JOY_RETURN_Y 2
#define JOY_RETURN_Z 4
#define JOY_RETURN_R 8
#define JOY_RETURN_U 16
#define JOY_RETURN_V 32
#define JOY_RETURN_BUTTONS 0x80

/* DirectInput version and buffered keyboard events. */
#define DIRECTINPUT_VERSION 0x300
#define KEYBOARD_EVENT_COUNT 128

typedef struct {
    unsigned short manufacturer, product;
    char name[32];
    unsigned xmin, xmax, ymin, ymax, zmin, zmax;
    unsigned buttons, period_min, period_max;
    unsigned rmin, rmax, umin, umax, vmin, vmax;
    unsigned caps, max_axes, axes, max_buttons;
    char registry_key[32], oem_vxd[260];
} JoyCaps; /* JOYCAPSA */

typedef struct {
    DWORD size, flags, x, y, z, r, u, v, buttons, button, pov, reserved[2];
} JoyInfo; /* JOYINFOEX */

typedef struct {
    LONG x, y, wheel;
    unsigned char buttons[4];
} MouseState; /* DIMOUSESTATE */

WINIMPORT UINT __stdcall joyGetNumDevs(void);
WINIMPORT UINT __stdcall joyGetDevCapsA(UINT, JoyCaps *, UINT);
WINIMPORT UINT __stdcall joyGetPosEx(UINT, JoyInfo *);
LONG __stdcall DirectInputCreateA(HINSTANCE, DWORD, DirectInput **, void *);

extern const GUID GUID_SysMouse, GUID_SysKeyboard;
extern const DataFormat c_dfDIMouse, c_dfDIKeyboard;
extern char diagnostic_buffer[];

static DirectInput *direct_input = 0;
DirectInputDevice *di_mouse = 0;
DirectInputDevice *di_keyboard = 0;
/* The original never sets joy_available or increments joy_failures. Preserve the dormant failure path. */
static int joy_first_poll = 1;
static int joy_available = 0;
static int joy_failures = 0;

static float joy_scale[6];
static int joy_center[6];
static int joy_valid, joy_axes, joy_buttons;
static HWND input_window;

void init_joystick(void)
{
    JoyCaps caps;
    int i;

    if (!joy_first_poll)
        return;

    joy_first_poll = 0;
    if ((int)joyGetNumDevs() <= 0) {
        joy_valid = 0;
        return;
    }
    if (joyGetDevCapsA(0, &caps, sizeof(caps)) != 0) {
        joy_valid = 0;
        return;
    }

    joy_buttons = caps.buttons;
    joy_axes = caps.axes;
    /* The centre divides a signed sum. The half range uses an arithmetic shift. */
    joy_center[0] = ((int)caps.xmin + (int)caps.xmax) / 2;
    joy_scale[0] = ((int)caps.xmax - (int)caps.xmin) >> 1;
    joy_center[1] = ((int)caps.ymin + (int)caps.ymax) / 2;
    joy_scale[1] = ((int)caps.ymax - (int)caps.ymin) >> 1;
    joy_center[2] = ((int)caps.zmin + (int)caps.zmax) / 2;
    joy_scale[2] = ((int)caps.zmax - (int)caps.zmin) >> 1;
    joy_center[3] = ((int)caps.rmin + (int)caps.rmax) / 2;
    joy_scale[3] = ((int)caps.rmax - (int)caps.rmin) >> 1;
    joy_center[4] = ((int)caps.umin + (int)caps.umax) / 2;
    joy_scale[4] = ((int)caps.umax - (int)caps.umin) >> 1;
    joy_center[5] = ((int)caps.vmin + (int)caps.vmax) / 2;
    joy_scale[5] = ((int)caps.vmax - (int)caps.vmin) >> 1;
    for (i = 0; i < 6; ++i)
        if (joy_scale[i])
            joy_scale[i] = 1.0 / joy_scale[i];
}
/* Each enabled axis uses the current poll mask, info, value and axes. */
#define SAMPLE_AXIS(bit, field, i)                         \
    if (mask & (bit)) {                                    \
        value = ((int)info.field - joy_center[i]) * joy_scale[i]; \
        if (fabs(value) < 0.2)                             \
            value = 0.0f;                                  \
        axes[i] = value;                                   \
    }

void sample_joystick(int mask, float *axes, int *buttons)
{
    JoyInfo info;
    float value;
    init_joystick();
    memset(axes, 0, 6 * sizeof(*axes));
    *buttons = 0;
    memset(&info, 0, sizeof(info));
    info.size = sizeof(info);
    info.flags = JOY_RETURN_BUTTONS;
    if (mask & 1)
        info.flags |= JOY_RETURN_X;
    if (mask & 2)
        info.flags |= JOY_RETURN_Y;
    if (mask & 4)
        info.flags |= JOY_RETURN_Z;
    if (mask & 8)
        info.flags |= JOY_RETURN_R;
    if (mask & 16)
        info.flags |= JOY_RETURN_U;
    if (mask & 32)
        info.flags |= JOY_RETURN_V;

    if (joyGetPosEx(0, &info) != 0) {
        joy_valid = 0;
        if (joy_failures > 20) {
            joy_failures = 0;
            config.joyon = 0;
        }
        return;
    }

    SAMPLE_AXIS(1, x, 0)
    SAMPLE_AXIS(2, y, 1)
    SAMPLE_AXIS(4, z, 2)
    SAMPLE_AXIS(8, r, 3)
    SAMPLE_AXIS(16, u, 4)
    SAMPLE_AXIS(32, v, 5)
    *buttons = info.buttons;
}

void joystick_caps(int *buttons, int *axes)
{
    init_joystick();
    *buttons = joy_buttons;
    *axes = joy_axes;
}

int joystick_available(void)
{
    init_joystick();
    if (joy_available)
        return 1;
    return 0;
}

void sample_mouse(int *buttons, int *dx, int *dy, int *wheel)
{
    LONG result;
    MouseState state;

    if (di_mouse) {
        di_mouse_acquired = 1;
        for (;;) {
            result = di_mouse->vt->GetDeviceState(di_mouse, sizeof(state), &state);
            if (result == INPUT_LOST || result == INPUT_NOT_ACQUIRED) {
                if (di_mouse->vt->Acquire(di_mouse) == 0)
                    continue;
                di_mouse_acquired = 0;
            }
            break;
        }

        /* On these original failure paths the shared mouse outputs retain the previous sample. Preserve
         * the updates. */
        if (result == 0) {
            *dx = state.x;
            *dy = state.y;
            *wheel = state.wheel;
            *buttons = ((state.buttons[0] & 0x80) >> 7)
                     | ((state.buttons[1] & 0x80) >> 6)
                     | ((state.buttons[2] & 0x80) >> 5)
                     | ((state.buttons[3] & 0x80) >> 4);
        }
    } else {
        /* The fallback retains the Win32 message bits for Shift and Ctrl. Preserve their original
         * overlap with button bits. */
        *buttons = cursor_buttons;
        *dx = cursor_dx;
        *dy = cursor_dy;
        *wheel = 0;
        cursor_dy = 0;
        cursor_dx = 0;
    }
}

/* The two SDK descriptors configure the mouse and keyboard state layouts.
 * Their references resolve to AUTO data and remain RELOC_NORMALIZED. */
void init_direct_input(HINSTANCE instance, HWND window)
{
    LONG result;
    PropertyDword buffer_size;

    input_window = window;
    result = DirectInputCreateA(instance, DIRECTINPUT_VERSION, &direct_input, 0);
    if (result != 0) {
        sprintf(diagnostic_buffer, "Cannot initialise directinput 0x%X", result);
        debug_error(diagnostic_buffer);
        direct_input = 0;
        return;
    }

    if (!force_software) {
        if (direct_input->vt->CreateDevice(direct_input, &GUID_SysMouse, &di_mouse, 0) == 0) {
            if (di_mouse->vt->SetCooperativeLevel(di_mouse, window, 5) != 0)
                goto mouse_failed;
            if (di_mouse->vt->SetDataFormat(di_mouse, &c_dfDIMouse) == 0 &&
                di_mouse->vt->Acquire(di_mouse) == 0) {
                di_mouse_acquired = 1;
                goto keyboard;
            }
        }
    mouse_failed:
        debug_error("Cannot initialise mouse from directinput");
        if (di_mouse) {
            di_mouse->vt->Release(di_mouse);
            di_mouse = 0;
        }
        di_mouse_acquired = 0;
    }

keyboard:
    if (direct_input->vt->CreateDevice(direct_input, &GUID_SysKeyboard, &di_keyboard, 0) == 0) {
        if (di_keyboard->vt->SetCooperativeLevel(di_keyboard, window, 6) != 0)
            goto keyboard_failed;
        if (di_keyboard->vt->SetDataFormat(di_keyboard, &c_dfDIKeyboard) == 0) {
            memset(&buffer_size, 0, sizeof(buffer_size));
            buffer_size.header.size = sizeof(buffer_size);
            buffer_size.header.header_size = sizeof(buffer_size.header);
            buffer_size.header.object = 0;
            buffer_size.header.how = 0;
            buffer_size.value = KEYBOARD_EVENT_COUNT;
            if (di_keyboard->vt->SetProperty(di_keyboard, (const GUID *)1, &buffer_size.header) == 0 &&
                di_keyboard->vt->Acquire(di_keyboard) == 0) {
                di_keyboard_acquired = 1;
                return;
            }
        }
    }
keyboard_failed:
    debug_error("Cannot initialise keyboard from directinput");
    if (di_keyboard) {
        di_keyboard->vt->Release(di_keyboard);
        di_keyboard = 0;
    }
    di_keyboard_acquired = 0;
}

void shutdown_direct_input(void)
{
    if (di_mouse) {
        di_mouse->vt->Unacquire(di_mouse);
        di_mouse->vt->Release(di_mouse);
        di_mouse = 0;
    }
    if (di_keyboard) {
        di_keyboard->vt->Unacquire(di_keyboard);
        di_keyboard->vt->Release(di_keyboard);
        di_keyboard = 0;
    }
    if (direct_input) {
        direct_input->vt->Release(direct_input);
        direct_input = 0;
    }
}
