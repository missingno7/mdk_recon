/* PC input. Function names follow existing callers where available. */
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
    if (axes > 6)
        axes = 6;
    map = config.joywaxesmap;
    live_joystick.mask = 0;
    for (i = 0; i < axes && *map; ++i, ++map) {
        if (isalpha(*map))
            live_joystick.mask |= 1 << i;
    }
}

void input_init(void)
{
    init_keys();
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

    sample_mouse(&mouse.keys, &mouse.mouse_dx, &mouse.mouse_dy, &mouse.rz);
    if (mouse.mouse_dx) {
        mouse.pointer_x += mouse.mouse_dx;
        if (mouse.pointer_x >= 600) mouse.pointer_x = 599;
        else if (mouse.pointer_x < 0) mouse.pointer_x = 0;
    }
    if (mouse.mouse_dy) {
        mouse.pointer_y += mouse.mouse_dy;
        /* The PC code checks 600 for both axes. */
        if (mouse.pointer_y >= 600) mouse.pointer_y = 359;
        else if (mouse.pointer_y < 0) mouse.pointer_y = 0;
    }
    if (mouse.rz)
        mouse.z += mouse.rz;
    /* The PC build tests joyon twice. The inner clear is unreachable. */
    if (config.joyon) {
        if (!config.joyon) {
            memset(live_joystick.axis, 0, sizeof(live_joystick.axis));
            live_joystick.buttons = 0;
        } else
            sample_joystick(live_joystick.mask, live_joystick.axis, &live_joystick.buttons);
    }
    return;

clear_input:
    memset(&mouse, 0, sizeof(mouse));
    memset(live_joystick.axis, 0, sizeof(live_joystick.axis));
    live_joystick.buttons = 0;
}
