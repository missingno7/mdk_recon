/* Mouse configuration and live input test (Mac unit optmouse). */
#include <string.h>
#include "menu.h"

/* Mac spellings with the established PC linkage names. */
#define click_a cycle_mouse_axis


static int mouse_row, mouse_buttons;

#include "mouse.h"

#define MOUSE_BUTTON_COUNT 4
#define MOUSE_AXIS_COUNT 3

extern int mouse_column;


void test_mouse(void)
{
    int x, y;
    gf_rect(2, 50, 110, 150, 210);
    /* The configured mouse divisors must be nonzero before these results are converted to ints. */
    x = mouse.mouse_dx * 50 / config.mousewxscale[0];
    y = mouse.mouse_dy * 50 / config.mousewxscale[1];
    if (x > 50) x = 50;
    if (x < -50) x = -50;
    if (y > 50) y = 50;
    if (y < -50) y = -50;
    x += 100;
    y += 160;
    gf_rect(3, x-3, y-3, x+3, y+3);
    gf_rect(3, x-2, y-2, x+2, y+2);
}

/* 00429e58 */
void mouse_item(int row, char *key)
{
    char *text = gf_text_find(key);
    int width = gf_text_smallwidth(text);
    gf_text_smallleft(row == mouse_row, (300 - width) >> 1, 16 + row*16, text);
}

/* 00429eb8 */
void mouse_a_item(int axis, char *label, char *mapping, float value)
{
    char *text = gf_text_find(mapping);
    int x;
    int y = 350 - (5 - axis)*16;
    gf_text_smallleft(axis + 4 == mouse_row, 90, y, text);
    text = gf_text_find(label);
    gf_text_smallleft(0, 60, y, text);
    gf_rect(14, 10, y-11, 50, y-3);
    x = value * 20 + 30;
    gf_fillrect(6, x-2, y-11, x+2, y-3);
}

#define BUTTON_X(i) (428 - mouse_buttons * 16 / 2 + (i) * 16)

void mouse_menu_row(int row, char *key, int mask, int count, int selected)
{
    char *text = gf_text_find(key);
    int y = 350 - (19 - row)*16;
    int i;
    gf_text_smallleft(0, 428 - mouse_buttons*16/2 - gf_text_smallwidth(text) - 8, y, text);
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

static int mouse_axes;

/* 0042a0d4 */
void open_mouse(void)
{
    GAME_STATE.menu_mode = 4;
    mouse_row = 0;
    mouse_column = 0;
    mouse_axes = MOUSE_AXIS_COUNT;
    mouse_buttons = MOUSE_BUTTON_COUNT;
}

/* 0042a110 */
void click_a(int row, int direction)
{
    int axis = row - 4;
    char *p = config.mousewaxesmap;
    while (axis >= strlen(config.mousewaxesmap))
        strcat(config.mousewaxesmap, "0");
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
    config.modified = 1;
}

/* 0042a1e4 */
void toggle_mouse_button(int action, int button)
{
    int *p = &config.mousewbuttons[button];
    if (!(*p & (1 << action)))
        *p &= ~exclusive_buttons[action];
    *p ^= 1 << action;
    config.modified = 1;
}

/* 0042a238 */
void close_mouse(void)
{
    GAME_STATE.menu_mode = 11;
}

#include <stdio.h>

/* 0042a258 */
void optmouse_action(void)
{
    int row, i, j, buttons, ch;
    char action[12], label[12], axis[12];
    float value;
    char *map;

    if (FIELD(escape_key)) {
        GAME_STATE.menu_mode = 11;
        return;
    }
    if (options_up() && --mouse_row < 0) mouse_row = mouse_axes + 19;
    if (options_down() && ++mouse_row > mouse_axes + 19) mouse_row = 0;
    if (mouse.mouse_dx || mouse.mouse_dy || mouse.buttons) {
        if (mouse.pointer_x > 590) mouse.pointer_x = 590;
        if (mouse.pointer_y > 350) mouse.pointer_y = 350;
        if (mouse.pointer_x < 250) {
            row = (mouse.pointer_y - 2) / 16;
            if (row >= 0 && row < 4) mouse_row = row;
            if (row >= 4) {
                row = (mouse.pointer_y - 259) / 16;
                if (row >= 0 && row < mouse_axes) mouse_row = row + 4;
            }
        } else {
            row = (mouse.pointer_y - 33) / 16;
            if (row >= 0 && row < 16) {
                mouse_row = row + (mouse_axes + 4);
                i = (mouse.pointer_x - (428 - mouse_buttons*16/2))/16;
                if (i >= mouse_buttons) i = mouse_buttons - 1;
                if (i < 0) i = 0;
                mouse_column = i;
            }
        }
    }
    if (options_left()) {
        switch (mouse_row) {
        case 1:
            config.mouseon = !config.mouseon;
            config.modified = 1;
            break;
        case 2:
            config.mouseyreversed = !config.mouseyreversed;
            config.modified = 1;
            break;
        }
        if (mouse_row >= 4 && mouse_row < mouse_axes + 4)
            click_a(mouse_row, -1);
        if (mouse_row >= mouse_axes + 4 && mouse_row <= mouse_axes + 19) {
            if (--mouse_column < 0) mouse_column = mouse_buttons - 1;
        }
    }
    if (options_right()) {
        switch (mouse_row) {
        case 1:
            config.mouseon = !config.mouseon;
            config.modified = 1;
            break;
        case 2:
            config.mouseyreversed = !config.mouseyreversed;
            config.modified = 1;
            break;
        }
        if (mouse_row >= 4 && mouse_row < mouse_axes + 4)
            click_a(mouse_row, 1);
        if (mouse_row >= mouse_axes + 4 && mouse_row <= mouse_axes + 19) {
            if (++mouse_column >= mouse_buttons) mouse_column = 0;
        }
    }
    if (options_click()) {
        switch (mouse_row) {
        case 0:
            break;
        case 1:
            config.mouseon = !config.mouseon;
            config.modified = 1;
            break;
        case 2:
            config.mouseyreversed = !config.mouseyreversed;
            config.modified = 1;
            break;
        case 3:
            GAME_STATE.menu_mode = 11;
            return;
        }
        if (mouse_row >= 4 && mouse_row < mouse_axes + 4)
            click_a(mouse_row, 1);
        if (mouse_row >= mouse_axes + 4 && mouse_row <= mouse_axes + 19) {
            toggle_mouse_button(mouse_row - (mouse_axes + 4), mouse_column);
        }
    }
    start_frame();
    /* The mouse test reuses the joystick text entries for axes, buttons and test controls. */
    mouse_item(0, "JOY_TEST");
    mouse_item(1, config.mouseon ? "M_ENA" : "M_DIS");
    mouse_item(2, config.mouseyreversed ? "M_REV" : "M_NORM");
    mouse_item(3, "JOY_QUIT");
    mouse_menu_row(-1, "JOY_B", mouse.buttons, mouse_buttons, -1);
    for (i = 0; i < 16; ++i) {
        int *binding = config.mousewbuttons;
        buttons = 0;
        for (j = 0; j < mouse_buttons; ++j)
            if (binding[j] & (1 << i)) buttons |= 1 << j;
        sprintf(action, "JOY_B%c", 'A'+i);
        if (mouse_axes + 4 + i == mouse_row)
            mouse_menu_row(i, action, buttons, mouse_buttons, mouse_column);
        else
            mouse_menu_row(i, action, buttons, mouse_buttons, -1);
    }
    map = config.mousewaxesmap;
    for (i = 0; i < mouse_axes; ++i) {
        ch = *map;
        if (ch) ++map;
        if (ch < 'A' || ch > 'H') ch = '0';
        sprintf(axis, "JOY_A%c", ch);
        sprintf(label, "JOY_AX%d", i);
        value = mouse.delta[i] / config.mousewxscale[i];
        if (value > 1.0) value = 1;
        else if (value < -1.0) value = -1;
        mouse_a_item(i, label, axis, value);
    }
    test_mouse();
    draw_pointer(mouse.pointer_x, mouse.pointer_y);
    end_frame();
    finish_frame();
}
