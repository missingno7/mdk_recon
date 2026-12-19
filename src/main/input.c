/* Sample keyboard, mouse and joystick each frame. Demo playback suppresses mouse and joystick sampling.
 * Where available, the names follow the PC callers. */
#include <ctype.h>
#include <string.h>
#include "config.h"
#include "joystick.h"
#include "mouse.h"
#include "control_data.h"
#include "keys.h"
#include "mdktime.h"

struct Joystick live_joystick;
KeyInfo keys;
MouseStruct mouse;
KeyInput keyinput;

/* Mac spellings with the established PC linkage names. */
#define joy_set_axlist update_joystick


void joystick_caps(int *, int *);
void init_keys(void);
void update_keys(void);
void sample_mouse(int *buttons, int *dx, int *dy, int *dz);
void sample_joystick(int mask, float *axes, int *buttons);

void joy_set_axlist(void)
{
    int buttons, axes, i;
    char *map;
    joystick_caps(&buttons, &axes);
    if (axes > JOY_AXES)
        axes = JOY_AXES;
    map = config.joywaxesmap;
    live_joystick.axis_mask = 0;
    for (i = 0; i < axes && *map; ++i, ++map) {
        if (isalpha(*map))
            live_joystick.axis_mask |= 1 << i;
    }
}

void input_init(void)
{
    init_keys();
    /* Input starts at the center of the 600 by 360 view. The original Y clamp uses the width as its
     * threshold. */
    mouse.pointer_x = 300;
    mouse.pointer_y = 180;
    memset(live_joystick.axis, 0, sizeof(live_joystick.axis));
    live_joystick.buttons = 0;
    joy_set_axlist();
}

void mouse_key_read(void)
{
    update_keys();
    if (demo.playing || demo.recording)
        goto clear_input;

    sample_mouse(&mouse.buttons, &mouse.mouse_dx, &mouse.mouse_dy, &mouse.wheel_delta);
    if (mouse.mouse_dx) {
        mouse.pointer_x += mouse.mouse_dx;
        if (mouse.pointer_x >= 600) mouse.pointer_x = 599;
        else if (mouse.pointer_x < 0) mouse.pointer_x = 0;
    }
    if (mouse.mouse_dy) {
        mouse.pointer_y += mouse.mouse_dy;
        /* The original compares Y with 600 and clamps to 359, allowing 360 through 599. Preserve the
         * threshold. */
        if (mouse.pointer_y >= 600) mouse.pointer_y = 359;
        else if (mouse.pointer_y < 0) mouse.pointer_y = 0;
    }
    if (mouse.wheel_delta)
        mouse.wheel_total += mouse.wheel_delta;
    /* The original tests joyon twice, making the clear unreachable when joystick input is off. */
    if (config.joyon) {
        if (!config.joyon) {
            memset(live_joystick.axis, 0, sizeof(live_joystick.axis));
            live_joystick.buttons = 0;
        } else
            sample_joystick(live_joystick.axis_mask, live_joystick.axis, &live_joystick.buttons);
    }
    return;

clear_input:
    memset(&mouse, 0, sizeof(mouse));
    memset(live_joystick.axis, 0, sizeof(live_joystick.axis));
    live_joystick.buttons = 0;
}
