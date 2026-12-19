/* Keyboard bindings menu (Mac unit optkey). */
#include "menu.h"
#include "keybindings.h"
#include "mouse.h"

#define KEY_BINDINGS 19
#define KEY_ROW_QUIT 20
#define KEY_MENU_ROWS 21
#define KEY_ROW_PITCH 30
#define KEY_COLUMN_PITCH 310

static int capturing, key_row;
char english_keys[128] = {
    0, 1, '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '-', '=', 2, 3,
    'Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P', '[', ']', 4, 5, 'A', 'S',
    'D', 'F', 'G', 'H', 'J', 'K', 'L', ';', '\'', '`', 6, 0, 'Z', 'X', 'C', 'V',
    'B', 'N', 'M', ',', '.', '/', 0, '*', 7, 8, 9, 10, 11, 12, 13, 14,
    15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
    31, 0x80, 0x81, 0x82, 0, 0, 0, 0x83, 0x84, 0, 0, 0, 0, 0, 0, 0,
    0x85, 0, 0x86, 0x87, 0x86, 0, 0x88, 0x89, 0x8a, 0x8b, 0x8c, 0x8d, 0x8e, 0x8f, 0x90, 0x91,
    0x92, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
};
char french_keys[128] = {
    0, 1, '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', ')', '=', 2, 3,
    'A', 'Z', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P', '^', '$', 4, 5, 'Q', 'S',
    'D', 'F', 'G', 'H', 'J', 'K', 'L', 'M', '%', '2', 6, '*', 'W', 'X', 'C', 'V',
    'B', 'N', ',', ';', ':', '!', 'a', '*', 7, 8, 9, 10, 11, 12, 13, 14,
    15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
    31, 0x80, 0x81, 0x82, 'b', 'c', '<', 0x83, 0x84, 'e', 'f', 'g', 'h', 'i', 'j', 'k',
    0x85, 'l', 0x86, 0x87, 0x86, 'm', 0x88, 0x89, 0x8a, 0x8b, 0x8c, 0x8d, 0x8e, 0x8f, 0x90, 0x91,
    0x92, 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z', '?', '?'
};
char german_keys[128] = {
    0, 1, '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '\\', '\'', 2, 3,
    'Q', 'W', 'E', 'R', 'T', 'Z', 'U', 'I', 'O', 'P', 0xdc, '+', 4, 5, 'A', 'S',
    'D', 'F', 'G', 'H', 'J', 'K', 'L', 0xd6, 0xc4, '^', 6, '#', 'Y', 'X', 'C', 'V',
    'B', 'N', 'M', ',', '.', '-', 'a', '*', 7, 8, 9, 10, 11, 12, 13, 14,
    15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
    31, 0x80, 0x81, 0x82, 'b', 'c', '<', 0x83, 0x84, 'e', 'f', 'g', 'h', 'i', 'j', 'k',
    0x85, 'l', 0x86, 0x87, 0x86, 'm', 0x88, 0x89, 0x8a, 0x8b, 0x8c, 0x8d, 0x8e, 0x8f, 0x90, 0x91,
    0x92, 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z', '?', '?'
};

char *lookup_string(char *);

/* 00427a60 */
void open_keyboard(void)
{
    GAME_STATE.menu_mode = 5;
    capturing = 0;
    key_row = KEY_ROW_QUIT;
}

/* 00427a88 */
void close_keyboard(void)
{
    GAME_STATE.menu_mode = 11;
}

/* 00427a98. The three keyboard layout names are inferred. */
void map_item(int index, char *name, int key)
{
    int row;
    int y;
    char *text = gf_text_find(name);
    int column = index / 10;
    char *language;
    char symbol[2];
    int selected;

    row = index - column * 10;
    selected = !capturing && index == key_row;
    gf_text_smallleft(selected,
              10 + column * KEY_COLUMN_PITCH, 64 + row * KEY_ROW_PITCH, text);
    /* The original resolves the language anew for each displayed binding. */
    language = lookup_string("LANG");
    /* The bindings must be valid scan-code indices into the selected language table. */
    symbol[0] = english_keys[key];
    if (language) {
        if (*language == 'F') symbol[0] = french_keys[key];
        else if (*language == 'G') symbol[0] = german_keys[key];
    }
    symbol[1] = 0;
    y = 64 + row * KEY_ROW_PITCH;
    selected = capturing && index == key_row;
    gf_text_smallleft(selected,
              210 + column * KEY_COLUMN_PITCH, y, symbol);
}

void default_keys(void);

/* 00427bbc */
void optkey_action(void)
{
    int key, *binding, row;
    if (capturing) {
        if (FIELD(escape_key)) {
            capturing = 0;
        } else if ((key = read_key()) != 0) {
            /* Screen order differs from the binding record. Number keys are fixed. */
            if (key_row == 0) binding = &config.key.left;
            else if (key_row == 1) binding = &config.key.right;
            else if (key_row == 2) binding = &config.key.up;
            else if (key_row == 3) binding = &config.key.down;
            else if (key_row == 4) binding = &config.key.jump;
            else if (key_row == 5) binding = &config.key.sidel;
            else if (key_row == 6) binding = &config.key.side;
            else if (key_row == 7) binding = &config.key.sider;
            else if (key_row == 8) binding = &config.key.sniper;
            else if (key_row == 9) binding = &config.key.fire;
            else if (key_row == 10) binding = &config.key.turbo;
            else if (key_row == 11) binding = &config.key.sturbo;
            else if (key_row == 12) binding = &config.key.lookup;
            else if (key_row == 13) binding = &config.key.lookdown;
            else if (key_row == 14) binding = &config.key.zoomin;
            else if (key_row == 15) binding = &config.key.zoomout;
            else if (key_row == 16) binding = &config.key.itemnext;
            else if (key_row == 17) binding = &config.key.itemprev;
            else if (key_row == 18) binding = &config.key.itemuse;
            else binding = 0;
            if (binding && key != *binding) {
                config.modified = 1;
                *binding = key;
            }
            capturing = 0;
        }
    } else {
        if (options_up() || options_left()) {
            if (--key_row < 0) key_row = KEY_ROW_QUIT;
        }
        if (options_down() || options_right()) {
            if (++key_row >= KEY_MENU_ROWS) key_row = 0;
        }
        if (mouse.mouse_dx || mouse.mouse_dy || mouse.buttons) {
            if (mouse.pointer_x > 590) mouse.pointer_x = 590;
            if (mouse.pointer_y > 350) mouse.pointer_y = 350;
            if (mouse.pointer_y < 64) {
                if (mouse.pointer_y >= 2 && mouse.pointer_y < 18) key_row = KEY_BINDINGS;
                else if (mouse.pointer_y >= 18 && mouse.pointer_y < 34) key_row = KEY_ROW_QUIT;
            } else {
                row = (mouse.pointer_y - 50) / 30;
                /* The original accepts left-column row 10, which selects the first right-column item.
                 * Preserve the comparison. */
                if (row > 10) row = -1;
                if (row >= 0 && mouse.pointer_x >= 320) row += 10;
                if (row >= 0 && row < KEY_BINDINGS) key_row = row;
            }
        }
        if (FIELD(escape_key)) {
            /* Both exit paths set the menu mode directly. The separate close_keyboard entry is unused
             * here. */
            GAME_STATE.menu_mode = 11;
            return;
        }
        if (options_click()) {
            if (key_row < KEY_BINDINGS) capturing = 1;
            else if (key_row == KEY_BINDINGS) {
                default_keys();
                config.modified = 1;
            } else {
                GAME_STATE.menu_mode = 11;
                return;
            }
        }
    }
    start_frame();
    map_item(0, "KM_LEFT", config.key.left);
    map_item(1, "KM_RIGHT", config.key.right);
    map_item(2, "KM_UP", config.key.up);
    map_item(3, "KM_DOWN", config.key.down);
    map_item(4, "KM_JUMP", config.key.jump);
    map_item(5, "KM_SIDEL", config.key.sidel);
    map_item(6, "KM_SIDE", config.key.side);
    map_item(7, "KM_SIDER", config.key.sider);
    map_item(8, "KM_SNIPE", config.key.sniper);
    map_item(9, "KM_FIRE", config.key.fire);
    map_item(10, "KM_TURBO", config.key.turbo);
    map_item(11, "KM_STURB", config.key.sturbo);
    map_item(12, "KM_LKUP", config.key.lookup);
    map_item(13, "KM_LKDWN", config.key.lookdown);
    map_item(14, "KM_ZOOMI", config.key.zoomin);
    map_item(15, "KM_ZOOMO", config.key.zoomout);
    map_item(16, "KM_INEXT", config.key.itemnext);
    map_item(17, "KM_IPREV", config.key.itemprev);
    map_item(18, "KM_IUSE", config.key.itemuse);
    gf_text_smallcen(key_row == KEY_BINDINGS, 16, gf_text_find("KM_RESET"));
    gf_text_smallcen(key_row == KEY_ROW_QUIT, 32, gf_text_find("KM_QUIT"));
    if (capturing)
        gf_text_smallcen(0, 354, gf_text_find("KM_DOIT"));
    draw_pointer(mouse.pointer_x, mouse.pointer_y);
    end_frame();
    finish_frame();
}
