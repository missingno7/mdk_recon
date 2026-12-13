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
void map_item(int index, char *name, int key)
{
    char *text = gf_text_find(name);
    int column = index / 10;
    int row = index - column * 10;
    char *language;
    char symbol[2];
    int selected;

    selected = !capturing && index == key_row;
    gf_text_smallleft(selected,
              10 + column * 310, 64 + row * 30, text);
    language = lookup_string("LANG");
    symbol[0] = english_keys[key];
    if (language) {
        if (*language == 'F') symbol[0] = french_keys[key];
        else if (*language == 'G') symbol[0] = german_keys[key];
    }
    symbol[1] = 0;
    selected = capturing && index == key_row;
    gf_text_smallleft(selected,
              210 + column * 310, 64 + row * 30, symbol);
}

void default_keys(void);

/* UNRESOLVED: extent 1369 != 1394 */
void optkey_action(void)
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
        if (options_up() || options_left()) {
            if (--key_row < 0) key_row = 20;
        }
        if (options_down() || options_right()) {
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
        if (options_click()) {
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
    map_item(0, "KM_LEFT", keyleft);
    map_item(1, "KM_RIGHT", keyright);
    map_item(2, "KM_UP", keyup);
    map_item(3, "KM_DOWN", keydown);
    map_item(4, "KM_JUMP", keyjump);
    map_item(5, "KM_SIDEL", keysidel);
    map_item(6, "KM_SIDE", keyside);
    map_item(7, "KM_SIDER", keysider);
    map_item(8, "KM_SNIPE", keysniper);
    map_item(9, "KM_FIRE", keyfire);
    map_item(10, "KM_TURBO", keyturbo);
    map_item(11, "KM_STURB", keysturbo);
    map_item(12, "KM_LKUP", keylookup);
    map_item(13, "KM_LKDWN", keylookdown);
    map_item(14, "KM_ZOOMI", keyzoomin);
    map_item(15, "KM_ZOOMO", keyzoomout);
    map_item(16, "KM_INEXT", keyitemnext);
    map_item(17, "KM_IPREV", keyitemprev);
    map_item(18, "KM_IUSE", keyitemuse);
    gf_text_smallcen(key_row == 19, 16, gf_text_find("KM_RESET"));
    gf_text_smallcen(key_row == 20, 32, gf_text_find("KM_QUIT"));
    if (capturing)
        gf_text_smallcen(0, 354, gf_text_find("KM_DOIT"));
    draw_pointer(pointer_x, pointer_y);
    end_frame();
    finish_frame();
}
