/* Provisional filename. Joystick configuration helpers. */
#include <string.h>
#include "menu.h"

static int joy_row, joy_buttons, saved_joyon;

#include "joystick.h"
#include "mouse.h"
static struct Joystick joy_sample;
static unsigned char joy_limit;
void joystick_caps(int *, int *);
void update_joystick(void);

/* 00428130 */
void test_joy(void)
{
    int x, y;
    gf_rect(2, 50, 110, 150, 210);
    x = joy_sample.axis[0] * 50 + 100;
    y = joy_sample.axis[1] * 50 + 160;
    gf_rect(3, x-3, y-3, x+3, y+3);
    gf_rect(3, x-2, y-2, x+2, y+2);
}

/* 004281d8 */
void joy_label(int row, char *key)
{
    char *text = gf_text_find(key);
    int width = gf_text_smallwidth(text);
    gf_text_smallleft(row == joy_row, (300 - width) >> 1, 16 + row*16, text);
}

/* UNRESOLVED: HIGHLOW mismatch */
void joy_axis(int axis, char *label, char *mapping, float value)
{
    char *text = gf_text_find(mapping);
    int x;
    int y = 350 - (5 - axis)*16;
    gf_text_smallleft(axis + 4 == joy_row, 90, y, text);
    text = gf_text_find(label);
    gf_text_smallleft(0, 60, y, text);
    gf_rect(14, 10, y-11, 50, y-3);
    x = value * 20 + 30;
    gf_fillrect(6, x-2, y-11, x+2, y-3);
}

#define BUTTON_X(i) (428 - joy_buttons * 16 / 2 + (i) * 16)

void joy_button_row(int row, char *key, int mask, int count, int selected)
{
    char *text = gf_text_find(key);
    int y = 350 - (19 - row)*16;
    int i;
    gf_text_smallleft(0, 428 - joy_buttons*16/2 - gf_text_smallwidth(text) - 8, y, text);
    for (i = 0; i < count; ++i) {
        if (mask & (1 << i)) {
            gf_fillrect(6, BUTTON_X(i), y-13, BUTTON_X(i) + 13, y-1);
            if (selected == i)
                gf_rect(14, BUTTON_X(i), y-14, BUTTON_X(i) + 14, y);
        } else {
            gf_rect(14, BUTTON_X(i) + 1, y-13, BUTTON_X(i) + 13, y-1);
            if (selected == i)
                gf_rect(6, BUTTON_X(i), y-14, BUTTON_X(i) + 14, y);
        }
    }
}

#undef BUTTON_X

static int joy_column, joy_axes;

/* 00428454 */
void open_joystick(void)
{
    GAME_STATE.menu_mode = 3;
    joy_row = 0;
    joy_column = 0;
    joy_sample = live_joystick;
    joy_limit = 6;
    saved_joyon = config.joyon;
    config.joyon = 0;
    joystick_caps(&joy_buttons, &joy_axes);
    if (joy_axes > 6) joy_axes = 6;
    joy_sample.mask = (1 << joy_axes) - 1;
}

/* 004284e0 */
void close_joystick(int cancel)
{
    config.joyon = saved_joyon;
    update_joystick();
    GAME_STATE.menu_mode = 11;
}

/* 00428500 */
void cycle_joy_axis(int row, int direction)
{
    int axis = row - 4;
    char *p = config.joywaxesmap;
    while (axis >= strlen(config.joywaxesmap))
        strcat(config.joywaxesmap, "0");
    p += axis;
    if (direction == -1) {
        if (*p == '0') *p = 'F';
        else {
            --*p;
            if (*p < 'A' || *p > 'F') *p = '0';
        }
    } else {
        if (*p == '0') *p = 'A';
        else {
            ++*p;
            if (*p < 'A' || *p > 'F') *p = '0';
        }
    }
    config.modified = 1;
}

/* 004285d4 */
void toggle_joy_button(int action, int button)
{
    int *p = &config.joybuttons[button];
    if (!(*p & (1 << action)))
        *p &= ~exclusive_buttons[action];
    *p ^= 1 << action;
    config.modified = 1;
}

#include <stdio.h>

void sample_joystick(int, float *, int *);

/* 00428638 */
void joy_menu(void)
{
    int row, i, j, buttons, ch;
    char *map, axis[12], label[12], action[12];
    sample_joystick(joy_sample.mask, joy_sample.axis, &joy_sample.buttons);
    if (escape_key) {
        close_joystick(1);
        return;
    }
    if (joy_limit == 6) {
        if (options_up() && --joy_row < 0) joy_row = joy_axes + 19;
        if (options_down() && ++joy_row > joy_axes + 19) joy_row = 0;
        if (mouse.mouse_dx || mouse.mouse_dy || mouse.keys) {
            if (mouse.pointer_x > 590) mouse.pointer_x = 590;
            if (mouse.pointer_y > 350) mouse.pointer_y = 350;
            if (mouse.pointer_x < 250) {
                row = (mouse.pointer_y - 2) / 16;
                if (row >= 0 && row < 4) joy_row = row;
                if (row >= 4) {
                    row = (mouse.pointer_y - 259) / 16;
                    if (row >= 0 && row < joy_axes) joy_row = row + 4;
                }
            } else {
                row = (mouse.pointer_y - 33) / 16;
                if (row >= 0 && row < 16) {
                    joy_row = row + (joy_axes + 4);
                    i = (mouse.pointer_x - (428 - joy_buttons*16/2))/16;
                    if (i >= joy_buttons) i = joy_buttons - 1;
                    if (i < 0) i = 0;
                    joy_column = i;
                }
            }
        }
        if (options_left()) {
            switch (joy_row) {
            case 1:
                saved_joyon = !saved_joyon;
                config.modified = 1;
                break;
            case 2:
                if (--config.joytype < 0) config.joytype = 1;
                config.modified = 1;
                break;
            }
            if (joy_row >= 4 && joy_row < joy_axes + 4)
                cycle_joy_axis(joy_row, -1);
            if (joy_row >= joy_axes + 4 && joy_row <= joy_axes + 19) {
                if (--joy_column < 0) joy_column = joy_buttons - 1;
            }
        }
        if (options_right()) {
            switch (joy_row) {
            case 1:
                saved_joyon = !saved_joyon;
                config.modified = 1;
                break;
            case 2:
                if (++config.joytype > 1) config.joytype = 0;
                config.modified = 1;
                break;
            }
            if (joy_row >= 4 && joy_row < joy_axes + 4)
                cycle_joy_axis(joy_row, 1);
            if (joy_row >= joy_axes + 4 && joy_row <= joy_axes + 19) {
                if (++joy_column >= joy_buttons) joy_column = 0;
            }
        }
        if (options_click()) {
            switch (joy_row) {
            case 0:
                break;
            case 1:
                saved_joyon = !saved_joyon;
                config.modified = 1;
                break;
            case 2:
                if (++config.joytype > 1) config.joytype = 0;
                config.modified = 1;
                break;
            case 3:
                close_joystick(0);
                return;
            }
            if (joy_row >= 4 && joy_row < joy_axes + 4)
                cycle_joy_axis(joy_row, 1);
            if (joy_row >= joy_axes + 4 && joy_row <= joy_axes + 19) {
                toggle_joy_button(joy_row - (joy_axes + 4), joy_column);
            }
        }
    }
    start_frame();
    if (joy_limit == 6) {
        joy_label(0, "JOY_TEST");
        joy_label(1, saved_joyon ? "JOY_DIS" : "JOY_ENA");
        joy_label(2, !config.joytype ? "JOY_GPAD" : "JOY_PROP");
        joy_label(3, "JOY_QUIT");
    }
    joy_button_row(-1, "JOY_B", joy_sample.buttons, joy_buttons, -1);
    for (i = 0; i < 16; ++i) {
        int *binding = config.joybuttons;
        buttons = 0;
        for (j = 0; j < joy_buttons; ++j)
            if (binding[j] & (1 << i)) buttons |= 1 << j;
        sprintf(action, "JOY_B%c", 'A'+i);
        if (joy_axes + 4 + i == joy_row)
            joy_button_row(i, action, buttons, joy_buttons, joy_column);
        else
            joy_button_row(i, action, buttons, joy_buttons, -1);
    }
    map = config.joywaxesmap;
    for (i = 0; i < joy_axes; ++i) {
        ch = *map;
        if (ch) ++map;
        if (ch < 'A' || ch > 'F') ch = '0';
        sprintf(axis, "JOY_A%c", ch);
        sprintf(label, "JOY_AX%d", i);
        joy_axis(i, label, axis, joy_sample.axis[i]);
    }
    if (joy_limit != 0 && joy_limit != 1 && joy_limit != 2)
        test_joy();
    draw_pointer(mouse.pointer_x, mouse.pointer_y);
    end_frame();
    finish_frame();
}
