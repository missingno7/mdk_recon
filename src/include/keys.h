#ifndef MDK_KEYS_H
#define MDK_KEYS_H

enum {
    KEY_LEFT, KEY_RIGHT, KEY_UP, KEY_DOWN,
    KEY_LEFT_HELD, KEY_RIGHT_HELD, KEY_UP_HELD, KEY_DOWN_HELD,
    KEY_BACK, KEY_ENTER, KEY_ENTER_DOWN, KEY_ANY,
    KEY_D, KEY_F, KEY_G, KEY_J,
    KEY_APOSTROPHE, KEY_NO, KEY_P, KEY_Q_DOWN,
    KEY_S, KEY_T, KEY_W_DOWN, KEY_YES,
    KEY_EQUALS, KEY_PAGE_UP, KEY_PAGE_DOWN, KEY_HOME,
    KEY_END, KEY_INSERT, KEY_DEL, KEY_TAB_DOWN,
    KEY_BACKSLASH, KEY_F1, KEY_F2, KEY_F3,
    KEY_F4, KEY_F5, KEY_F6, KEY_F7,
    KEY_F8, KEY_F9, KEY_F10, KEY_F11,
    KEY_F12, KEY_NUMLOCK_DOWN, KEY_KEYPAD7_DOWN, KEY_BRACKET_LEFT,
    KEY_BRACKET_RIGHT, KEY_B, KEY_SHIFT_DOWN, KEY_CTRL_DOWN,
    KEY_ALT_DOWN, KEY_SHIFT, KEY_CTRL, KEY_ALT,
    KEY_CTRL_NUMLOCK, KEY_COUNT
};

#pragma pack(1)
typedef union {
    int values[KEY_COUNT];
    struct {
        int left1, right1, up1, down1, left, right, up, down;
        int escape_key, enter1, enter, skip_key;
        int dkey1, debug_key1, gkey1, jkey1, aposkey1, nokey1, pause_key, qkey;
        int skey1, tkey1, wkey, yeskey1, eqkey1, pageup, pagedown, home, end;
        int ins, del, tab, bslash1;
        int help_key, save_key, load_key, f4, f5, f6, f7, f8, f9;
        int abort_key, brightness_key, options_key;
        int numlck, kp7, sqbl, sqbr, bkey1;
        int shift, ctrl, alt, shift_click, ctrl_click, alt_click, pause_button;
    };
} KeyInfo;

typedef struct {
    unsigned long pressed[4];
    unsigned long down[4];
} KeyState;
#pragma pack()
extern KeyState *key_bits;
extern KeyInfo keys;
void poll_keyboard(void);
void close_keys(void);
void clear_history(void);
int key_character(int);

#endif
