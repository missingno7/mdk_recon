/* Inferred path: main/control.c. */
#include "state.h"
#include <math.h>
#include <stdio.h>
#include "mdk.h"
#include "config.h"
#include "control_types.h"
#include "world.h"

/* The PS1 mutually_exclusive_controls table also has sixteen entries. */
enum { BUTTON_FIRE = 1, BUTTON_SNIPER = 2 };
int exclusive_buttons[16] = {
    BUTTON_SNIPER, BUTTON_FIRE, 0, 0x7c18, 0x7c18, 0xe0, 0x3e0, 0x3e0,
    0x3c0, 0x3c0, 0x1c18, 0x1c18, 0x1c18, 0x6018, 0x6018, 0
};

/* The PC parser reads an unsigned long. The PS1 port retains a static ctl_init. */
static unsigned long ctl_init = 0;

/* No caller in the image: the boundary is reviewed (D51), the name is ours. */
void parse_ctl_init(char *text)
{
    sscanf(text, "%lu", &ctl_init);
}

static void do_ctl_init(void)
{
}

void frame_hook(void)
{
}

#define READ_BUTTONS(bits) do { \
    int mask = (bits); \
    if (mask & BUTTON_FIRE) control.fire = 1; \
    if (mask & BUTTON_SNIPER) joysniprq = 1; \
    if (mask & 0x0004) control.jump = 1; \
    if (mask & 0x0008) control.lookup = 1; \
    if (mask & 0x0010) control.lookdown = 1; \
    if (mask & 0x0020) control.itemuse = 1; \
    if (mask & 0x0040) control.itemnext = 1; \
    if (mask & 0x0080) control.itemprev = 1; \
    if (mask & 0x0100) control.want_zoom++; \
    if (mask & 0x0200) control.want_zoom--; \
    if (mask & 0x0400) want_side = 1; \
    if (mask & 0x0800) sidectl = -1; \
    if (mask & 0x1000) sidectl = 1; \
    if (mask & 0x2000) movectl = -1; \
    if (mask & 0x4000) movectl = 1; \
    if (mask & 0x8000) joyturbo = 1; \
} while (0)

#define LIMIT_MOUSE(v) do { \
    (v) /= g_timing.g_frame_dt_ticks; \
    if ((v) > 4) (v) = 4; \
    else if ((v) < -4) (v) = -4; \
} while (0)

#define SIDE_ACCEL (40.0 / 900.0)
#define SIDE_MAX (20.0 / 30.0)
#define TURBO_ACCEL (80.0 / 900.0)
#define TURBO_MAX (40.0 / 30.0)

/* control_traversal in the PS1 port. */
void input_read_axes(void)
{
    static int was_joysniprq = 0;
    float turnctl, movectl = 0, sidectl = 0, movexctl, wmmovectl;
    int turnturbo, moveturbo, sideturbo, joyturbo = 0;
    int want_side, joysniprq = 0;
    int i, axis, *buttons;
    char *map;

    if (keyinput.sturbo)
        damp_loc.sturbo = !damp_loc.sturbo;

    control.jump = keyinput.jump;
    control.sniper = keyinput.sniper;
    control.fire = keyinput.fire;
    control.itemuse = keyinput.itemuse;
    control.itemnext = keyinput.itemnext;
    control.itemprev = keyinput.itemprev;
    control.item1 = keyinput.item1;
    control.item2 = keyinput.item2;
    control.item3 = keyinput.item3;
    control.item4 = keyinput.item4;
    control.item5 = keyinput.item5;
    control.item6 = keyinput.item6;
    control.item7 = keyinput.item7;
    control.item8 = keyinput.item8;
    control.item9 = keyinput.item9;
    control.item0 = keyinput.item0;
    control.lookup = keyinput.lookup;
    control.lookdown = keyinput.lookdown;
    if (keyinput.zoomin) control.want_zoom++;
    if (keyinput.zoomout) control.want_zoom--;

    want_side = keyinput.side;
    buttons = config.joybuttons;
    for (i = 0; i < 16; i++, buttons++) {
        if (!(live_joystick.buttons & (1 << i))) continue;
        READ_BUTTONS(*buttons);
    }
    buttons = config.mousewbuttons;
    for (i = 0; i < 4; i++, buttons++) {
        if (!(mouse.keys & (1 << i))) continue;
        READ_BUTTONS(*buttons);
    }
    if (joysniprq && !was_joysniprq)
        control.sniper = 1;
    was_joysniprq = joysniprq;

    /* A/B/C map turn, forward and strafe. D/E/F invert those axes. */
    turnctl = 0;
    turnturbo = keyinput.turbo || damp_loc.sturbo || joyturbo;
    if (keyinput.left && !want_side)
        turnctl = -1;
    else if (keyinput.right && !want_side)
        turnctl = 1;
    else if (config.joyon) {
        map = config.joywaxesmap;
        for (i = 0; i < 6; i++) {
            axis = *map++;
            if (!axis) break;
            if ((axis == 'A' || axis == 'D') && !want_side && live_joystick.axis[i]) {
                turnctl = live_joystick.axis[i];
                if (axis == 'D') turnctl = -turnctl;
                turnturbo |= config.joytype != 0;
                break;
            }
        }
    }

    /* Keep the directional input separate from the button-adjusted movement. */
    wmmovectl = 0;
    moveturbo = keyinput.turbo || damp_loc.sturbo || joyturbo;
    if (keyinput.up)
        movectl = wmmovectl = -1;
    else if (keyinput.down)
        movectl = wmmovectl = 1;
    else if (config.joyon) {
        map = config.joywaxesmap;
        for (i = 0; i < 6; i++) {
            axis = *map++;
            if (!axis) break;
            if ((axis == 'B' || axis == 'E') && live_joystick.axis[i]) {
                wmmovectl = live_joystick.axis[i];
                if (axis == 'E') wmmovectl = -wmmovectl;
                moveturbo |= config.joytype != 0;
                if (fabs(wmmovectl) > fabs(movectl))
                    movectl = wmmovectl;
                break;
            }
        }
    }

    sideturbo = keyinput.turbo || damp_loc.sturbo || joyturbo;
    if ((keyinput.left && want_side) || keyinput.sidestepleft)
        sidectl = -1;
    else if ((keyinput.right && want_side) || keyinput.sidestepright)
        sidectl = 1;
    else if (config.joyon) {
        map = config.joywaxesmap;
        for (i = 0; i < 6; i++) {
            axis = *map++;
            if (!axis) break;
            if ((axis == 'C' || axis == 'F' || ((axis == 'A' || axis == 'D') && want_side))
                && live_joystick.axis[i]) {
                sidectl = live_joystick.axis[i];
                if (axis == 'F' || axis == 'D') sidectl = -sidectl;
                sideturbo |= config.joytype != 0;
                break;
            }
        }
    }
    if (fabs(turnctl) > fabs(sidectl)) movexctl = turnctl;
    else movexctl = sidectl;

    if (config.mouseon) {
        map = config.mousewaxesmap;
        for (i = 0; i < 3; i++) {
            int sign, zoom_step;
            axis = *map++;
            if (!axis) break;
            if (axis == 'G' || axis == 'H') {
                if (mouse.delta[i]) {
                    sign = 1;
                    if (axis == 'H') sign = -1;
                    /* The rounding direction always comes from X, even for Y/Z. */
                    if (mouse.delta[0] < 0)
                        zoom_step = (int)(mouse.delta[i] / config.mousewxscale[i] - 1);
                    else
                        zoom_step = (int)(mouse.delta[i] / config.mousewxscale[i] + 1);
                    control.want_zoom += sign * zoom_step;
                    if (control.want_zoom > 8) control.want_zoom = 8;
                    else if (control.want_zoom < -8) control.want_zoom = -8;
                }
                break;
            }
        }
    }

    if (turnctl) {
        if (turnturbo) {
            control.turn_accel = turnctl * 1.3;
            control.turn_max = turnctl * 6.0;
        } else {
            control.turn_accel = turnctl * .9;
            control.turn_max = turnctl * 4.0;
        }
        control.droid_turn_accel = turnctl * .9 * .75;
        control.droid_turn_max = turnctl * 4.0 * .75;
    } else {
        control.turn_accel = 0;
        control.turn_max = 0;
        control.droid_turn_accel = 0;
        control.droid_turn_max = 0;
    }
    if (movexctl) {
        if (turnturbo || sideturbo) {
            control.sniper_turn_accel = movexctl * .6;
            control.sniper_turn_max = movexctl * 6.0;
        } else {
            control.sniper_turn_accel = movexctl * .4;
            control.sniper_turn_max = movexctl * 4.0;
        }
        control.slide_rot_speed = -movexctl * 45;
        control.snow_turn_speed = movexctl * 4.0;
        control.bomber_x_accel = movexctl * (1.0 / 3.0);
        control.bomber_x_max = movexctl * 10.0;
    } else {
        control.sniper_turn_accel = 0;
        control.sniper_turn_max = 0;
        control.slide_rot_speed = 0;
        control.snow_turn_speed = 0;
        control.bomber_x_accel = 0;
        control.bomber_x_max = 0;
    }
    if (sidectl) {
        if (sideturbo) {
            control.sidestep_accel = sidectl * TURBO_ACCEL;
            control.sidestep_max = sidectl * TURBO_MAX;
        } else {
            control.sidestep_accel = sidectl * SIDE_ACCEL;
            control.sidestep_max = sidectl * SIDE_MAX;
        }
    } else {
        control.sidestep_accel = 0;
        control.sidestep_max = 0;
    }
    if (movectl) {
        if (moveturbo) {
            control.sniper_pitch_accel = wmmovectl * .6;
            control.sniper_pitch_max = wmmovectl * 6.0;
            control.move_accel = -movectl * TURBO_ACCEL;
            if (damp_loc.chuting) control.move_max = -movectl;
            else control.move_max = -movectl * TURBO_MAX;
        } else {
            control.sniper_pitch_accel = wmmovectl * .4;
            control.sniper_pitch_max = wmmovectl * 4.0;
            control.move_accel = -movectl * SIDE_ACCEL;
            control.move_max = -movectl * SIDE_MAX;
        }
        control.droid_move_accel = -movectl * SIDE_ACCEL * .5;
        control.droid_move_max = -movectl * SIDE_MAX * .5;
        control.snow_move_speed = -movectl * .05;
        control.bomber_y_accel = wmmovectl * (1.0 / 3.0);
        control.bomber_y_max = wmmovectl * 10.0;
        if (wmmovectl < 0) control.slide_go_speed = -movectl * 15;
        else control.slide_go_speed = -movectl * 35;
        if (GAME_STATE.detail_codes && FIELD(key_tab))
            control.move_max = control.move_accel = -movectl * (200.0 / 30.0);
    } else {
        control.sniper_pitch_accel = 0;
        control.sniper_pitch_max = 0;
        control.move_accel = 0;
        control.move_max = 0;
        control.droid_move_accel = 0;
        control.droid_move_max = 0;
        control.snow_move_speed = 0;
        control.bomber_y_accel = 0;
        control.bomber_y_max = 0;
        control.slide_go_speed = 0;
    }

    control.mouse4turn = 0;
    if (config.mouseon) {
        float mside, mmove, mturn, mx;
        mturn = mmove = mside = 0;
        map = config.mousewaxesmap;
        for (i = 0; i < 3; i++) {
            axis = *map++;
            if (!axis) break;
            switch (axis) {
            case 'A': case 'D':
                if (!want_side) {
                    if (mouse.delta[i]) {
                        mturn = mouse.delta[i] / config.mousewxscale[i];
                        if (axis == 'D') mturn = -mturn;
                        if (fabs(mturn) < .2) mturn = 0;
                    }
                } else goto mouse_side;
                break;
            case 'B': case 'E':
                if (mouse.delta[i]) {
                    mmove = mouse.delta[i] / config.mousewxscale[i];
                    if (axis == 'E') mmove = -mmove;
                    if (fabs(mmove) < .2) mmove = 0;
                }
                break;
            case 'C': case 'F':
            mouse_side:
                if (mouse.delta[i]) {
                    mside = mouse.delta[i] / config.mousewxscale[i];
                    if (axis == 'F' || axis == 'D') mside = -mside;
                    if (fabs(mside) < .2) mside = 0;
                }
                break;
            }
        }
        if (fabs(mturn) > fabs(mside)) mx = mturn;
        else mx = mside;
        if (mturn) {
            LIMIT_MOUSE(mturn);
            control.turn_max = mturn * 6.0 * .5;
            control.turn_accel = control.turn_max / g_timing.g_frame_dt_ticks;
            control.droid_turn_accel = control.turn_accel * .75;
            control.droid_turn_max = control.turn_max * .75;
            control.mouse4turn = 1;
        }
        if (mx) {
            LIMIT_MOUSE(mx);
            control.snow_turn_speed = mx * 4.0;
            control.slide_rot_speed = -mx * 45;
        }
        if (mside) {
            LIMIT_MOUSE(mside);
            control.sidestep_max = mside * TURBO_MAX * .5;
            control.sidestep_accel = control.sidestep_max / g_timing.g_frame_dt_ticks;
        }
        if (mmove) {
            float inv_ticks;
            LIMIT_MOUSE(mmove);
            if (damp_loc.chuting) control.move_max = -mmove * .5;
            else control.move_max = -mmove * TURBO_MAX * .5;
            control.droid_move_max = -mmove * SIDE_MAX * .5 * .5;
            control.snow_move_speed = -mmove * .05 * .5;
            /* Mouse selects the scale, but slide speed uses the earlier movement. */
            if (mmove < 0) control.slide_go_speed = -movectl * 15 * .5;
            else control.slide_go_speed = -movectl * 35 * .5;
            inv_ticks = 1.0f / g_timing.g_frame_dt_ticks;
            control.move_accel = control.move_max * inv_ticks;
            control.droid_move_accel = control.droid_move_max * inv_ticks;
        }
    }

    if (control.want_zoom > 0) {
        control.sniper_zoomin_accel = -.01;
        control.sniper_zoomin_max = -.15;
        control.want_zoom -= g_timing.g_frame_ticks;
        if (control.want_zoom < 0) control.want_zoom = 0;
    } else if (control.want_zoom < 0) {
        control.sniper_zoomin_accel = .01;
        control.sniper_zoomin_max = .15;
        control.want_zoom += g_timing.g_frame_ticks;
        if (control.want_zoom > 0) control.want_zoom = 0;
    } else {
        control.sniper_zoomin_accel = 0;
        control.sniper_zoomin_max = 0;
    }
}

void control_endlev(void)
{
    if (keyinput.left) control.endlev_lr = -1;
    else if (keyinput.right) control.endlev_lr = 1;
    else control.endlev_lr = live_joystick.axis[0];
    if (keyinput.up) control.endlev_ud = -1;
    else if (keyinput.down) control.endlev_ud = 1;
    else control.endlev_ud = live_joystick.axis[1];
}

#define FALL_ACCEL (200.0 / 17.0)
#define FALL_MAX (2000.0 / 17.0)

void control_freefall(struct alien_data *me)
{
    if (keyinput.left) {
        control.fall_x_accel = -FALL_ACCEL;
        control.fall_x_max = -FALL_MAX;
    } else if (keyinput.right) {
        control.fall_x_accel = FALL_ACCEL;
        control.fall_x_max = FALL_MAX;
    } else {
        control.fall_x_accel = live_joystick.axis[0] * FALL_ACCEL;
        control.fall_x_max = live_joystick.axis[0] * FALL_MAX;
    }
    if (keyinput.up) {
        control.fall_y_accel = FALL_ACCEL;
        control.fall_y_max = FALL_MAX;
    } else if (keyinput.down) {
        control.fall_y_accel = -FALL_ACCEL;
        control.fall_y_max = -FALL_MAX;
    } else {
        control.fall_y_accel = -live_joystick.axis[1] * FALL_ACCEL;
        control.fall_y_max = -live_joystick.axis[1] * FALL_MAX;
    }
}

void control_stream(void)
{
    if (keyinput.left) control.stream_x_accel = 180;
    else if (keyinput.right) control.stream_x_accel = -180;
    else control.stream_x_accel = -live_joystick.axis[0] * 180.0;
    if (keyinput.up) control.stream_y_accel = 180;
    else if (keyinput.down) control.stream_y_accel = -180;
    else control.stream_y_accel = -live_joystick.axis[1] * 180.0;
}
