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
extern char english_keys[], french_keys[], german_keys[];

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
            if (key_row == 0) binding = &BINDING(left);
            else if (key_row == 1) binding = &BINDING(right);
            else if (key_row == 2) binding = &BINDING(up);
            else if (key_row == 3) binding = &BINDING(down);
            else if (key_row == 4) binding = &BINDING(jump);
            else if (key_row == 5) binding = &BINDING(sidel);
            else if (key_row == 6) binding = &BINDING(side);
            else if (key_row == 7) binding = &BINDING(sider);
            else if (key_row == 8) binding = &BINDING(sniper);
            else if (key_row == 9) binding = &BINDING(fire);
            else if (key_row == 10) binding = &BINDING(turbo);
            else if (key_row == 11) binding = &BINDING(sturbo);
            else if (key_row == 12) binding = &BINDING(lookup);
            else if (key_row == 13) binding = &BINDING(lookdown);
            else if (key_row == 14) binding = &BINDING(zoomin);
            else if (key_row == 15) binding = &BINDING(zoomout);
            else if (key_row == 16) binding = &BINDING(itemnext);
            else if (key_row == 17) binding = &BINDING(itemprev);
            else if (key_row == 18) binding = &BINDING(itemuse);
            else binding = 0;
            if (binding && key != *binding) {
                int *changed = &config.modified;
                *changed = 1;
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
    map_item(0, "KM_LEFT", BINDING(left));
    map_item(1, "KM_RIGHT", BINDING(right));
    map_item(2, "KM_UP", BINDING(up));
    map_item(3, "KM_DOWN", BINDING(down));
    map_item(4, "KM_JUMP", BINDING(jump));
    map_item(5, "KM_SIDEL", BINDING(sidel));
    map_item(6, "KM_SIDE", BINDING(side));
    map_item(7, "KM_SIDER", BINDING(sider));
    map_item(8, "KM_SNIPE", BINDING(sniper));
    map_item(9, "KM_FIRE", BINDING(fire));
    map_item(10, "KM_TURBO", BINDING(turbo));
    map_item(11, "KM_STURB", BINDING(sturbo));
    map_item(12, "KM_LKUP", BINDING(lookup));
    map_item(13, "KM_LKDWN", BINDING(lookdown));
    map_item(14, "KM_ZOOMI", BINDING(zoomin));
    map_item(15, "KM_ZOOMO", BINDING(zoomout));
    map_item(16, "KM_INEXT", BINDING(itemnext));
    map_item(17, "KM_IPREV", BINDING(itemprev));
    map_item(18, "KM_IUSE", BINDING(itemuse));
    gf_text_smallcen(key_row == KEY_BINDINGS, 16, gf_text_find("KM_RESET"));
    gf_text_smallcen(key_row == KEY_ROW_QUIT, 32, gf_text_find("KM_QUIT"));
    if (capturing)
        gf_text_smallcen(0, 354, gf_text_find("KM_DOIT"));
    draw_pointer(mouse.pointer_x, mouse.pointer_y);
    end_frame();
    finish_frame();
}
