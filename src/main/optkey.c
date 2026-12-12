/* Provisional filename. Key assignment helpers. */
#include "menu.h"
extern int capturing, key_row;
extern char english_keys[], french_keys[], german_keys[];

char *lookup_string(char *);

/* 00427a60 */
void open_keyboard(void)
{
    menu_mode = 5;
    capturing = 0;
    key_row = 20;
}

/* 00427a88 */
void close_keyboard(void)
{
    menu_mode = 11;
}

/* UNRESOLVED: HIGHLOW mismatch */
void key_label(int index, char *name, int key)
{
    char *text = resource_find(name);
    int column = index / 10;
    int row = index - column * 10;
    char *language;
    char symbol[2];
    int selected;

    selected = !capturing && index == key_row;
    draw_text(selected,
              10 + column * 310, 64 + row * 30, text);
    language = lookup_string("LANG");
    symbol[0] = english_keys[key];
    if (language) {
        if (*language == 'F') symbol[0] = french_keys[key];
        else if (*language == 'G') symbol[0] = german_keys[key];
    }
    symbol[1] = 0;
    selected = capturing && index == key_row;
    draw_text(selected,
              210 + column * 310, 64 + row * 30, symbol);
}

void default_keys(void);

/* UNRESOLVED: extent 1369 != 1394 */
void keyboard_menu(void)
{
    int key, *binding, row;
    if (capturing) {
        if (escape_key) {
            capturing = 0;
        } else if ((key = read_key()) != 0) {
            binding = 0;
            if (key_row == 0) binding = &keyleft;
            else if (key_row == 1) binding = &keyright;
            else if (key_row == 2) binding = &keyup;
            else if (key_row == 3) binding = &keydown;
            else if (key_row == 4) binding = &keyjump;
            else if (key_row == 5) binding = &keysidel;
            else if (key_row == 6) binding = &keyside;
            else if (key_row == 7) binding = &keysider;
            else if (key_row == 8) binding = &keysniper;
            else if (key_row == 9) binding = &keyfire;
            else if (key_row == 10) binding = &keyturbo;
            else if (key_row == 11) binding = &keysturbo;
            else if (key_row == 12) binding = &keylookup;
            else if (key_row == 13) binding = &keylookdown;
            else if (key_row == 14) binding = &keyzoomin;
            else if (key_row == 15) binding = &keyzoomout;
            else if (key_row == 16) binding = &keyitemnext;
            else if (key_row == 17) binding = &keyitemprev;
            else if (key_row == 18) binding = &keyitemuse;
            if (binding && key != *binding) {
                config_changed = 1;
                *binding = key;
            }
            capturing = 0;
        }
    } else {
        if (up_pressed() || left_pressed()) {
            if (--key_row < 0) key_row = 20;
        }
        if (down_pressed() || right_pressed()) {
            if (++key_row >= 21) key_row = 0;
        }
        if (mouse_dx || mouse_dy || mouse_button) {
            if (pointer_x > 590) pointer_x = 590;
            if (pointer_y > 350) pointer_y = 350;
            if (pointer_y < 64) {
                if (pointer_y >= 2 && pointer_y < 18) key_row = 19;
                if (pointer_y >= 18 && pointer_y < 34) key_row = 20;
            } else {
                row = (pointer_y - 50) / 30;
                if (row <= 10) {
                    if (row >= 0 && pointer_x >= 320) row += 10;
                    if (row >= 0 && row < 19) key_row = row;
                }
            }
        }
        if (escape_key) {
            close_keyboard();
            return;
        }
        if (accept_pressed()) {
            if (key_row < 19) capturing = 1;
            else if (key_row == 19) {
                default_keys();
                config_changed = 1;
            } else {
                close_keyboard();
                return;
            }
        }
    }
    start_frame();
    key_label(0, "KM_LEFT", keyleft);
    key_label(1, "KM_RIGHT", keyright);
    key_label(2, "KM_UP", keyup);
    key_label(3, "KM_DOWN", keydown);
    key_label(4, "KM_JUMP", keyjump);
    key_label(5, "KM_SIDEL", keysidel);
    key_label(6, "KM_SIDE", keyside);
    key_label(7, "KM_SIDER", keysider);
    key_label(8, "KM_SNIPE", keysniper);
    key_label(9, "KM_FIRE", keyfire);
    key_label(10, "KM_TURBO", keyturbo);
    key_label(11, "KM_STURB", keysturbo);
    key_label(12, "KM_LKUP", keylookup);
    key_label(13, "KM_LKDWN", keylookdown);
    key_label(14, "KM_ZOOMI", keyzoomin);
    key_label(15, "KM_ZOOMO", keyzoomout);
    key_label(16, "KM_INEXT", keyitemnext);
    key_label(17, "KM_IPREV", keyitemprev);
    key_label(18, "KM_IUSE", keyitemuse);
    draw_centered(key_row == 19, 16, resource_find("KM_RESET"));
    draw_centered(key_row == 20, 32, resource_find("KM_QUIT"));
    if (capturing)
        draw_centered(0, 354, resource_find("KM_DOIT"));
    draw_pointer(pointer_x, pointer_y);
    end_frame();
    finish_frame();
}
