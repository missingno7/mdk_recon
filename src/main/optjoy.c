/* Provisional filename. Joystick configuration helpers. */
#include <string.h>
#include "menu.h"

extern int joy_row, joy_buttons, joy_axes;

#pragma pack(1)
struct Joystick {
    int mask, buttons;
    float axis[6];
};
#pragma pack()
extern struct Joystick live_joystick, joy_sample;
extern int joy_button, saved_joyon;
extern unsigned char joy_limit;
void joystick_caps(int *, int *);
void update_joystick(void);

/* UNRESOLVED: unplaced CONST pool */
void test_joy(void)
{
    int x, y;
    outline_box(2, 50, 110, 150, 210);
    x = joy_sample.axis[0] * 50 + 100;
    y = joy_sample.axis[1] * 50 + 160;
    outline_box(3, x-3, y-3, x+3, y+3);
    outline_box(3, x-2, y-2, x+2, y+2);
}

/* 004281d8 */
void joy_label(int row, char *key)
{
    char *text = resource_find(key);
    int width = text_width(text);
    draw_text(row == joy_row, (300 - width) >> 1, 16 + row*16, text);
}

/* UNRESOLVED: HIGHLOW mismatch */
void joy_axis(int axis, char *label, char *mapping, float value)
{
    char *text = resource_find(mapping);
    int y = 350 - (5 - axis)*16;
    int x;
    draw_text(axis + 4 == joy_row, 90, y, text);
    text = resource_find(label);
    draw_text(0, 60, y, text);
    outline_box(14, 10, y-11, 50, y-3);
    x = value * 20 + 30;
    fill_box(6, x-2, y-11, x+2, y-3);
}

/* UNRESOLVED: extent 356 != 352 */
void joy_button_row(int row, char *key, int mask, int count, int selected)
{
    char *text = resource_find(key);
    int y = 350 - (19 - row)*16;
    int x, i;
    draw_text(0, 428 - joy_buttons*16/2 - text_width(text) - 8, y, text);
    for (i = 0; i < count; ++i) {
        x = 428 - joy_buttons*16/2 + i*16;
        if (mask & (1 << i)) {
            fill_box(6, x, y-13, x+13, y-1);
            if (selected == i) {
                x = 428 - joy_buttons*16/2 + i*16;
                outline_box(14, x, y-14, x+14, y);
            }
        } else {
            outline_box(14, x+1, y-13, x+13, y-1);
            if (selected == i) {
                x = 428 - joy_buttons*16/2 + i*16;
                outline_box(6, x, y-14, x+14, y);
            }
        }
    }
}

/* 00428454 */
void open_joystick(void)
{
    menu_mode = 3;
    joy_row = 0;
    joy_button = 0;
    joy_sample = live_joystick;
    joy_limit = 6;
    saved_joyon = joyon;
    joyon = 0;
    joystick_caps(&joy_buttons, &joy_axes);
    if (joy_axes > 6) joy_axes = 6;
    joy_sample.mask = (1 << joy_axes) - 1;
}

/* 004284e0 */
void close_joystick(int cancel)
{
    joyon = saved_joyon;
    update_joystick();
    menu_mode = 11;
}

/* UNRESOLVED: unplaced CONST pool */
void cycle_joy_axis(int row, int direction)
{
    int axis = row - 4;
    char *p = joywaxesmap;
    while (axis >= strlen(joywaxesmap))
        strcat(joywaxesmap, "0");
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
    config_changed = 1;
}

/* 004285d4 */
void toggle_joy_button(int action, int button)
{
    int *p = &joywbuttmapa[button];
    if (!(*p & (1 << action)))
        *p &= ~exclusive_buttons[action];
    *p ^= 1 << action;
    config_changed = 1;
}

#include <stdio.h>

void sample_joystick(int, float *, int *);

/* UNRESOLVED: extent 1699 != 1707, wrong switch targets */
void joy_menu(void)
{
    int row, i, j, buttons, ch;
    char *map, label[12], action[12], axis[12];
    sample_joystick(joy_sample.mask, joy_sample.axis, &joy_sample.buttons);
    if (escape_key) {
        close_joystick(1);
        return;
    }
    if (joy_limit == 6) {
        if (up_pressed() && --joy_row < 0) joy_row = joy_axes + 19;
        if (down_pressed() && ++joy_row > joy_axes + 19) joy_row = 0;
        if (mouse_dx || mouse_dy || mouse_button) {
            if (pointer_x > 590) pointer_x = 590;
            if (pointer_y > 350) pointer_y = 350;
            if (pointer_x < 250) {
                row = (pointer_y - 2) / 16;
                if (row >= 0 && row < 4) joy_row = row;
                if (row >= 4) {
                    row = (pointer_y - 259) / 16;
                    if (row >= 0 && row < joy_axes) joy_row = row + 4;
                }
            } else {
                row = (pointer_y - 33) / 16;
                if (row >= 0 && row < 16) {
                    joy_row = joy_axes + 4 + row;
                    i = (pointer_x - (428 - joy_buttons*16/2))/16;
                    if (i >= joy_buttons) i = joy_buttons - 1;
                    if (i < 0) i = 0;
                    joy_button = i;
                }
            }
        }
        if (left_pressed()) {
            switch (joy_row) {
            case 1:
                saved_joyon = !saved_joyon;
                config_changed = 1;
                break;
            case 2:
                if (--joytype < 0) joytype = 1;
                config_changed = 1;
                break;
            }
            if (joy_row >= 4 && joy_row < joy_axes + 4)
                cycle_joy_axis(joy_row, -1);
            if (joy_row >= joy_axes + 4 && joy_row <= joy_axes + 19) {
                if (--joy_button < 0) joy_button = joy_buttons - 1;
            }
        }
        if (right_pressed()) {
            switch (joy_row) {
            case 1:
                saved_joyon = !saved_joyon;
                config_changed = 1;
                break;
            case 2:
                if (++joytype > 1) joytype = 0;
                config_changed = 1;
                break;
            }
            if (joy_row >= 4 && joy_row < joy_axes + 4)
                cycle_joy_axis(joy_row, 1);
            if (joy_row >= joy_axes + 4 && joy_row <= joy_axes + 19) {
                if (++joy_button >= joy_buttons) joy_button = 0;
            }
        }
        if (accept_pressed()) {
            switch (joy_row) {
            case 0:
                break;
            case 1:
                saved_joyon = !saved_joyon;
                config_changed = 1;
                break;
            case 2:
                if (++joytype > 1) joytype = 0;
                config_changed = 1;
                break;
            case 3:
                close_joystick(0);
                return;
            }
            if (joy_row >= 4 && joy_row < joy_axes + 4)
                cycle_joy_axis(joy_row, 1);
            if (joy_row >= joy_axes + 4 && joy_row <= joy_axes + 19) {
                toggle_joy_button(joy_row - (joy_axes + 4), joy_button);
            }
        }
    }
    start_frame();
    if (joy_limit == 6) {
        joy_label(0, "JOY_TEST");
        joy_label(1, saved_joyon ? "JOY_DIS" : "JOY_ENA");
        joy_label(2, !joytype ? "JOY_GPAD" : "JOY_PROP");
        joy_label(3, "JOY_QUIT");
    }
    joy_button_row(-1, "JOY_B", joy_sample.buttons, joy_buttons, -1);
    for (i = 0; i < 16; ++i) {
        buttons = 0;
        for (j = 0; j < joy_buttons; ++j)
            if (joywbuttmapa[j] & (1 << i)) buttons |= 1 << j;
        sprintf(action, "JOY_B%c", 'A'+i);
        joy_button_row(i, action, buttons, joy_buttons,
                       joy_axes + 4 + i == joy_row ? joy_button : -1);
    }
    map = joywaxesmap;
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
    draw_pointer(pointer_x, pointer_y);
    end_frame();
    finish_frame();
}
