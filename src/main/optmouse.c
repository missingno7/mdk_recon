/* Provisional filename. Mouse configuration helpers. */
#include <string.h>
#include "menu.h"

/* Mac spellings with the established PC linkage names. */
#define click_a cycle_mouse_axis
#define optmouse_action mouse_menu

extern int mouse_row, mouse_buttons, mouse_axes;

#include "mouse.h"
extern int mouse_column;


void test_mouse(void)
{
    int x, y;
    outline_box(2, 50, 110, 150, 210);
    x = mouse_dx * 50 / mousewxscale[0];
    y = mouse_dy * 50 / mousewxscale[1];
    if (x > 50) x = 50;
    if (x < -50) x = -50;
    if (y > 50) y = 50;
    if (y < -50) y = -50;
    x += 100;
    y += 160;
    outline_box(3, x-3, y-3, x+3, y+3);
    outline_box(3, x-2, y-2, x+2, y+2);
}

/* 00429e58 */
void mouse_label(int row, char *key)
{
    char *text = resource_find(key);
    int width = text_width(text);
    draw_text(row == mouse_row, (300 - width) >> 1, 16 + row*16, text);
}

/* UNRESOLVED: HIGHLOW mismatch */
void mouse_axis(int axis, char *label, char *mapping, float value)
{
    char *text = resource_find(mapping);
    int y = 350 - (5 - axis)*16;
    int x;
    draw_text(axis + 4 == mouse_row, 90, y, text);
    text = resource_find(label);
    draw_text(0, 60, y, text);
    outline_box(14, 10, y-11, 50, y-3);
    x = value * 20 + 30;
    fill_box(6, x-2, y-11, x+2, y-3);
}

/* UNRESOLVED: extent 356 != 352 */
void mouse_button_row(int row, char *key, int mask, int count, int selected)
{
    char *text = resource_find(key);
    int y = 350 - (19 - row)*16;
    int x, i;
    draw_text(0, 428 - mouse_buttons*16/2 - text_width(text) - 8, y, text);
    for (i = 0; i < count; ++i) {
        x = 428 - mouse_buttons*16/2 + i*16;
        if (mask & (1 << i)) {
            fill_box(6, x, y-13, x+13, y-1);
            if (selected == i) {
                x = 428 - mouse_buttons*16/2 + i*16;
                outline_box(14, x, y-14, x+14, y);
            }
        } else {
            outline_box(14, x+1, y-13, x+13, y-1);
            if (selected == i) {
                x = 428 - mouse_buttons*16/2 + i*16;
                outline_box(6, x, y-14, x+14, y);
            }
        }
    }
}

/* 0042a0d4 */
void open_mouse(void)
{
    menu_mode = 4;
    mouse_row = 0;
    mouse_column = 0;
    mouse_axes = 3;
    mouse_buttons = 4;
}

/* 0042a110 */
void click_a(int row, int direction)
{
    int axis = row - 4;
    char *p = mousewaxesmap;
    while (axis >= strlen(mousewaxesmap))
        strcat(mousewaxesmap, "0");
    p += axis;
    if (direction == -1) {
        if (*p == '0') *p = 'H';
        else {
            --*p;
            if (*p < 'A' || *p > 'H') *p = '0';
        }
    } else {
        if (*p == '0') *p = 'A';
        else {
            ++*p;
            if (*p < 'A' || *p > 'H') *p = '0';
        }
    }
    config_changed = 1;
}

/* 0042a1e4 */
void toggle_mouse_button(int action, int button)
{
    int *p = &mousewbuttmapa[button];
    if (!(*p & (1 << action)))
        *p &= ~exclusive_buttons[action];
    *p ^= 1 << action;
    config_changed = 1;
}

/* 0042a238 */
void close_mouse(void)
{
    menu_mode = 11;
}

#include <stdio.h>

/* 0042a258 */
void optmouse_action(void)
{
    int row, i, j, buttons, ch;
    char action[12], label[12], axis[12];
    float value;
    char *map;

    if (escape_key) {
        menu_mode = 11;
        return;
    }
    if (up_pressed() && --mouse_row < 0) mouse_row = mouse_axes + 19;
    if (down_pressed() && ++mouse_row > mouse_axes + 19) mouse_row = 0;
    if (mouse_dx || mouse_dy || mouse_button) {
        if (pointer_x > 590) pointer_x = 590;
        if (pointer_y > 350) pointer_y = 350;
        if (pointer_x < 250) {
            row = (pointer_y - 2) / 16;
            if (row >= 0 && row < 4) mouse_row = row;
            if (row >= 4) {
                row = (pointer_y - 259) / 16;
                if (row >= 0 && row < mouse_axes) mouse_row = row + 4;
            }
        } else {
            row = (pointer_y - 33) / 16;
            if (row >= 0 && row < 16) {
                mouse_row = row + (mouse_axes + 4);
                i = (pointer_x - (428 - mouse_buttons*16/2))/16;
                if (i >= mouse_buttons) i = mouse_buttons - 1;
                if (i < 0) i = 0;
                mouse_column = i;
            }
        }
    }
    if (left_pressed()) {
        switch (mouse_row) {
        case 1:
            mouseon = !mouseon;
            config_changed = 1;
            break;
        case 2:
            mouseyreversed = !mouseyreversed;
            config_changed = 1;
            break;
        }
        if (mouse_row >= 4 && mouse_row < mouse_axes + 4)
            click_a(mouse_row, -1);
        if (mouse_row >= mouse_axes + 4 && mouse_row <= mouse_axes + 19) {
            if (--mouse_column < 0) mouse_column = mouse_buttons - 1;
        }
    }
    if (right_pressed()) {
        switch (mouse_row) {
        case 1:
            mouseon = !mouseon;
            config_changed = 1;
            break;
        case 2:
            mouseyreversed = !mouseyreversed;
            config_changed = 1;
            break;
        }
        if (mouse_row >= 4 && mouse_row < mouse_axes + 4)
            click_a(mouse_row, 1);
        if (mouse_row >= mouse_axes + 4 && mouse_row <= mouse_axes + 19) {
            if (++mouse_column >= mouse_buttons) mouse_column = 0;
        }
    }
    if (accept_pressed()) {
        switch (mouse_row) {
        case 0:
            break;
        case 1:
            mouseon = !mouseon;
            config_changed = 1;
            break;
        case 2:
            mouseyreversed = !mouseyreversed;
            config_changed = 1;
            break;
        case 3:
            menu_mode = 11;
            return;
        }
        if (mouse_row >= 4 && mouse_row < mouse_axes + 4)
            click_a(mouse_row, 1);
        if (mouse_row >= mouse_axes + 4 && mouse_row <= mouse_axes + 19) {
            toggle_mouse_button(mouse_row - (mouse_axes + 4), mouse_column);
        }
    }
    start_frame();
    mouse_label(0, "JOY_TEST");
    mouse_label(1, mouseon ? "M_ENA" : "M_DIS");
    mouse_label(2, mouseyreversed ? "M_REV" : "M_NORM");
    mouse_label(3, "JOY_QUIT");
    mouse_button_row(-1, "JOY_B", mouse_button, mouse_buttons, -1);
    for (i = 0; i < 16; ++i) {
        int *binding = mousewbuttmapa;
        buttons = 0;
        for (j = 0; j < mouse_buttons; ++j)
            if (binding[j] & (1 << i)) buttons |= 1 << j;
        sprintf(action, "JOY_B%c", 'A'+i);
        if (mouse_axes + 4 + i == mouse_row)
            mouse_button_row(i, action, buttons, mouse_buttons, mouse_column);
        else
            mouse_button_row(i, action, buttons, mouse_buttons, -1);
    }
    map = mousewaxesmap;
    for (i = 0; i < mouse_axes; ++i) {
        ch = *map;
        if (ch) ++map;
        if (ch < 'A' || ch > 'H') ch = '0';
        sprintf(axis, "JOY_A%c", ch);
        sprintf(label, "JOY_AX%d", i);
        value = mouse.delta[i] / mousewxscale[i];
        if (value > 1.0) value = 1;
        else if (value < -1.0) value = -1;
        mouse_axis(i, label, axis, value);
    }
    test_mouse();
    draw_pointer(pointer_x, pointer_y);
    end_frame();
    finish_frame();
}
