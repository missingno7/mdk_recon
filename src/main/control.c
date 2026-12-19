/* Inferred path: main/control.c. */
#include "state.h"
#include <math.h>
#include <stdio.h>
#include "mdk.h"
#include "config.h"
#include "control_types.h"
#include "world.h"

/* Axis mapping letters in the controller configuration. */
#define AXIS_TURN 'A'
#define AXIS_MOVE 'B'
#define AXIS_SIDE 'C'
#define AXIS_TURN_INVERTED 'D'
#define AXIS_MOVE_INVERTED 'E'
#define AXIS_SIDE_INVERTED 'F'
#define AXIS_ZOOM 'G'
#define AXIS_ZOOM_INVERTED 'H'

/* Mouse and zoom step limits. */
#define MOUSE_DELTA_LIMIT 4
#define ZOOM_STEP_LIMIT 8

/* On-foot, sniper and mounted movement tuning. */
#define WALK_ACCEL (40.0 / 900.0)
#define WALK_MAX (20.0 / 30.0)
#define RUN_ACCEL (80.0 / 900.0)
#define RUN_MAX (40.0 / 30.0)
#define WALK_TURN_ACCEL .9
#define WALK_TURN_MAX 4.0
#define RUN_TURN_ACCEL 1.3
#define RUN_TURN_MAX 6.0
#define DROID_TURN_SCALE .75
#define SLOW_SNIPER_ACCEL .4
#define FAST_SNIPER_ACCEL .6
#define SLIDE_TURN_SPEED 45
#define SLIDE_FORWARD_SPEED 15
#define SLIDE_BACK_SPEED 35
#define BOARD_TURN_SPEED 4.0
#define BOARD_MOVE_SPEED .05
#define BOMBER_AXIS_ACCEL (1.0 / 3.0)
#define BOMBER_AXIS_MAX 10.0
#define SUPER_MOVE_PER_TICK (200.0 / 30.0)

/* The PS1 mutually_exclusive_controls table also has sixteen entries. */
enum { BUTTON_FIRE = 1, BUTTON_SNIPER = 2 };
int exclusive_buttons[16] = {
    BUTTON_SNIPER, BUTTON_FIRE, 0, 0x7c18, 0x7c18, 0xe0, 0x3e0, 0x3e0,
    0x3c0, 0x3c0, 0x1c18, 0x1c18, 0x1c18, 0x6018, 0x6018, 0
};

/* The PC parser reads an unsigned long. The PS1 port retains a static ctl_init. */
static unsigned long ctl_init = 0;

/* Uncalled parser for the control-init number. D51 reviews the boundary.
 * The name is reconstructed. */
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
/* Both devices update movectl, sidectl, want_side, joyturbo and joysniprq here. */
#define READ_BUTTONS(bits) do { \
    int mask = (bits); \
    if (mask & BUTTON_FIRE) control.fire = 1; \
    if (mask & BUTTON_SNIPER) joysniprq = 1; \
    if (mask & BUTTON_JUMP) control.jump = 1; \
    if (mask & BUTTON_LOOK_UP) control.lookup = 1; \
    if (mask & BUTTON_LOOK_DOWN) control.lookdown = 1; \
    if (mask & BUTTON_USE_ITEM) control.itemuse = 1; \
    if (mask & BUTTON_NEXT_ITEM) control.itemnext = 1; \
    if (mask & BUTTON_PREV_ITEM) control.itemprev = 1; \
    if (mask & BUTTON_ZOOM_IN) control.want_zoom++; \
    if (mask & BUTTON_ZOOM_OUT) control.want_zoom--; \
    if (mask & BUTTON_SIDE) want_side = 1; \
    if (mask & BUTTON_SIDE_LEFT) sidectl = -1; \
    if (mask & BUTTON_SIDE_RIGHT) sidectl = 1; \
    if (mask & BUTTON_FORWARD) movectl = -1; /* Forward and back buttons update movectl alone. */ \
    if (mask & BUTTON_BACK) movectl = 1; \
    if (mask & BUTTON_TURBO) joyturbo = 1; \
} while (0)

#define LIMIT_MOUSE(v) do { \
    (v) /= g_timing.dt_ticks; \
    if ((v) > MOUSE_DELTA_LIMIT) (v) = MOUSE_DELTA_LIMIT; \
    else if ((v) < -MOUSE_DELTA_LIMIT) (v) = -MOUSE_DELTA_LIMIT; \
} while (0)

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
    /* The last four bits still use the same binding loop even though the walking map names only twelve. */
    for (i = 0; i < 16; i++, buttons++) {
        if (!(live_joystick.buttons & (1 << i))) continue;
        READ_BUTTONS(*buttons);
    }
    buttons = config.mousewbuttons;
    for (i = 0; i < 4; i++, buttons++) {
        if (!(mouse.buttons & (1 << i))) continue;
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
        for (i = 0; i < JOY_AXES; i++) {
            axis = *map++;
            if (!axis) break;
            if ((axis == AXIS_TURN || axis == AXIS_TURN_INVERTED) && !want_side && live_joystick.axis[i]) {
                turnctl = live_joystick.axis[i];
                if (axis == AXIS_TURN_INVERTED) turnctl = -turnctl;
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
        for (i = 0; i < JOY_AXES; i++) {
            axis = *map++;
            if (!axis) break;
            if ((axis == AXIS_MOVE || axis == AXIS_MOVE_INVERTED) && live_joystick.axis[i]) {
                wmmovectl = live_joystick.axis[i];
                if (axis == AXIS_MOVE_INVERTED) wmmovectl = -wmmovectl;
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
        for (i = 0; i < JOY_AXES; i++) {
            axis = *map++;
            if (!axis) break;
            if ((axis == AXIS_SIDE || axis == AXIS_SIDE_INVERTED || ((axis == AXIS_TURN || axis == AXIS_TURN_INVERTED) && want_side))
                && live_joystick.axis[i]) {
                sidectl = live_joystick.axis[i];
                if (axis == AXIS_SIDE_INVERTED || axis == AXIS_TURN_INVERTED) sidectl = -sidectl;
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
            if (axis == AXIS_ZOOM || axis == AXIS_ZOOM_INVERTED) {
                if (mouse.delta[i]) {
                    sign = 1;
                    if (axis == AXIS_ZOOM_INVERTED) sign = -1;
                    /* The original picks the rounding direction from X for all zoom axes. */
                    if (mouse.delta[0] < 0)
                        zoom_step = (int)(mouse.delta[i] / config.mousewxscale[i] - 1);
                    else
                        zoom_step = (int)(mouse.delta[i] / config.mousewxscale[i] + 1);
                    control.want_zoom += sign * zoom_step;
                    if (control.want_zoom > ZOOM_STEP_LIMIT) control.want_zoom = ZOOM_STEP_LIMIT;
                    else if (control.want_zoom < -ZOOM_STEP_LIMIT) control.want_zoom = -ZOOM_STEP_LIMIT;
                }
                break;
            }
        }
    }

    if (turnctl) {
        if (turnturbo) {
            control.turn_accel = turnctl * RUN_TURN_ACCEL;
            control.turn_max = turnctl * RUN_TURN_MAX;
        } else {
            control.turn_accel = turnctl * WALK_TURN_ACCEL;
            control.turn_max = turnctl * WALK_TURN_MAX;
        }
        control.droid_turn_accel = turnctl * WALK_TURN_ACCEL * DROID_TURN_SCALE;
        control.droid_turn_max = turnctl * WALK_TURN_MAX * DROID_TURN_SCALE;
    } else {
        control.turn_accel = 0;
        control.turn_max = 0;
        control.droid_turn_accel = 0;
        control.droid_turn_max = 0;
    }
    if (movexctl) {
        if (turnturbo || sideturbo) {
            control.sniper_turn_accel = movexctl * FAST_SNIPER_ACCEL;
            control.sniper_turn_max = movexctl * RUN_TURN_MAX;
        } else {
            control.sniper_turn_accel = movexctl * SLOW_SNIPER_ACCEL;
            control.sniper_turn_max = movexctl * WALK_TURN_MAX;
        }
        control.slide_rot_speed = -movexctl * SLIDE_TURN_SPEED;
        control.snow_turn_speed = movexctl * BOARD_TURN_SPEED;
        control.bomber_x_accel = movexctl * BOMBER_AXIS_ACCEL;
        control.bomber_x_max = movexctl * BOMBER_AXIS_MAX;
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
            control.sidestep_accel = sidectl * RUN_ACCEL;
            control.sidestep_max = sidectl * RUN_MAX;
        } else {
            control.sidestep_accel = sidectl * WALK_ACCEL;
            control.sidestep_max = sidectl * WALK_MAX;
        }
    } else {
        control.sidestep_accel = 0;
        control.sidestep_max = 0;
    }
    if (movectl) {
        if (moveturbo) {
            control.sniper_pitch_accel = wmmovectl * FAST_SNIPER_ACCEL;
            control.sniper_pitch_max = wmmovectl * RUN_TURN_MAX;
            control.move_accel = -movectl * RUN_ACCEL;
            if (damp_loc.chuting) control.move_max = -movectl;
            else control.move_max = -movectl * RUN_MAX;
        } else {
            control.sniper_pitch_accel = wmmovectl * SLOW_SNIPER_ACCEL;
            control.sniper_pitch_max = wmmovectl * WALK_TURN_MAX;
            control.move_accel = -movectl * WALK_ACCEL;
            control.move_max = -movectl * WALK_MAX;
        }
        control.droid_move_accel = -movectl * WALK_ACCEL * .5;
        control.droid_move_max = -movectl * WALK_MAX * .5;
        control.snow_move_speed = -movectl * BOARD_MOVE_SPEED;
        control.bomber_y_accel = wmmovectl * BOMBER_AXIS_ACCEL;
        control.bomber_y_max = wmmovectl * BOMBER_AXIS_MAX;
        if (wmmovectl < 0) control.slide_go_speed = -movectl * SLIDE_FORWARD_SPEED;
        else control.slide_go_speed = -movectl * SLIDE_BACK_SPEED;
        /* The movemecrazy cheat enables the 200-units-per-second Tab override. */
        if (GAME_STATE.detail_codes && FIELD(key_tab))
            control.move_max = control.move_accel = -movectl * SUPER_MOVE_PER_TICK;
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
                } else goto mouse_side; /* The side button turns the steering axis into strafe. */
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
            control.turn_accel = control.turn_max / g_timing.dt_ticks;
            control.droid_turn_accel = control.turn_accel * .75;
            control.droid_turn_max = control.turn_max * .75;
            control.mouse4turn = 1;
        }
        if (mx) {
            LIMIT_MOUSE(mx);
            control.snow_turn_speed = mx * BOARD_TURN_SPEED;
            control.slide_rot_speed = -mx * SLIDE_TURN_SPEED;
        }
        if (mside) {
            LIMIT_MOUSE(mside);
            control.sidestep_max = mside * RUN_MAX * .5;
            control.sidestep_accel = control.sidestep_max / g_timing.dt_ticks;
        }
        if (mmove) {
            float inv_ticks;
            LIMIT_MOUSE(mmove);
            if (damp_loc.chuting) control.move_max = -mmove * .5;
            else control.move_max = -mmove * RUN_MAX * .5;
            control.droid_move_max = -mmove * WALK_MAX * .5 * .5;
            control.snow_move_speed = -mmove * BOARD_MOVE_SPEED * .5;
            /* The original tests mouse movement for the scale and applies it to the earlier keyboard
             * value. */
            if (mmove < 0) control.slide_go_speed = -movectl * SLIDE_FORWARD_SPEED * .5;
            else control.slide_go_speed = -movectl * SLIDE_BACK_SPEED * .5;
            inv_ticks = 1.0f / g_timing.dt_ticks;
            control.move_accel = control.move_max * inv_ticks;
            control.droid_move_accel = control.droid_move_max * inv_ticks;
        }
    }

    if (control.want_zoom > 0) {
        control.sniper_zoomin_accel = -.01;
        control.sniper_zoomin_max = -.15;
        control.want_zoom -= g_timing.ticks;
        if (control.want_zoom < 0) control.want_zoom = 0;
    } else if (control.want_zoom < 0) {
        control.sniper_zoomin_accel = .01;
        control.sniper_zoomin_max = .15;
        control.want_zoom += g_timing.ticks;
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

/* The caller passes an actor, but free-fall controls read the input state directly. */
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
