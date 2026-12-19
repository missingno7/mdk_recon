/* Inferred path: main/keys.c. */
/* Keyboard processing. The first four words latch activity until the next
 * frame, the other four track keys that are still down. */
#include <stdio.h>
#include <string.h>
#include "keybindings.h"
#include "control.h"
#include "savegame.h"
#include "control_data.h"
#include "keys.h"
#include "fields.h"

/* PC keyboard scan codes. */
#define PK_KEYS SAVE_TAG('K', 'E', 'Y', 'S')
#define SC_BACKSLASH 43
#define SC_TAB 15
#define SC_DELETE 111
#define SC_INSERT 110
#define SC_END 107
#define SC_HOME 102
#define SC_PAGE_DOWN 109
#define SC_PAGE_UP 104
#define SC_W 17
#define SC_T 20
#define SC_S 31
#define SC_Q 16
#define SC_P 25
#define SC_B 48
#define SC_N 49
#define SC_J 36
#define SC_G 34
#define SC_F 33
#define SC_D 32

extern char diagnostic_buffer[];
void stopDemo(void);
void SAVE_StopDemoPlayback(void);
void SAVE_WritePacket(unsigned tag, const void *data);
int SAVE_ReadPacket(unsigned tag, void *data);

#define BIT(n) (1UL << ((n) & 31))
#define DOWN(n) (key_bits->pressed[(n) >> 5] & BIT(n))
#define HIT(n) (pressed[(n) >> 5] & BIT(n))

enum {
    ESC = 1, ENTER = 28, CTRL = 29, SHIFT = 42, RSHIFT = 54, ALT = 56,
    NUMLOCK = 69, RCTRL = 97, RALT = 101,
    UP = 103, LEFT = 105, RIGHT = 106, DOWN_ARROW = 108
};

static int installed = 0;
static unsigned long pressed[4] = {0};
static unsigned long previous[4] = {0};

/* Scan-code words and masks for a-z followed by 0-9. */
#define LETTER_CODES(X) \
    X(30), X(48), X(46), X(32), X(18), X(33), X(34), X(35), X(23), \
    X(36), X(37), X(38), X(50), X(49), X(24), X(25), X(16), X(19), \
    X(31), X(20), X(22), X(47), X(17), X(45), X(21), X(44), \
    X(11), X(2), X(3), X(4), X(5), X(6), X(7), X(8), X(9), X(10)
#define KEY_WORD(n) ((n) >> 5)
static int letter_word[36] = { LETTER_CODES(KEY_WORD) };
static unsigned long letter_mask[36] = { LETTER_CODES(BIT) };
#define ALNUM_WORD_0 0xc3ff0ffcUL
#define ALNUM_WORD_1 0x7f07fUL

#pragma pack(1)
static struct KeyHistory {
    char text[KEY_HISTORY_LENGTH];
} ring = { "                                " };
#pragma pack()
static char *cursor = ring.text;
static int changed = 0;
static char *lower_keys = "??1234567890_???QWERTYUIOP????AS";
static char *upper_keys = "DFGHJKL?????ZXCVBNM?????????????";

void clear_key_bits(void)
{
    memset(key_bits, 0, sizeof(*key_bits));
}


void init_keys(void)
{
    if (!installed) {
        /* The original swaps the fill byte and count, so this call clears nothing. Preserve the
         * arguments. */
        memset(&keys, sizeof(keys), 0);
        installed = 1;
        memset(key_bits, 0, sizeof(*key_bits));
    }
}


void close_keys(void)
{
    if (installed)
        installed = 0;
}

void reset_keys(void);


void wait_for_key_release(void)
{
    int state = 0;
    /* This original store is unused by the wait loop and is cleared by reset_keys at the end. */
    keys.values[KEY_ESCAPE] = HIT(ESC) ? 1 : 0;
    /* The loop stops waiting after Esc goes up, down and up again. Bit 127 is excluded from the held-key
     * test. */
    while (key_bits->down[0] || key_bits->down[1] || key_bits->down[2] || (key_bits->down[3] & 0x7fffffff)) {
        pumpEvents();
        mouse_key_read();
        reset_keys();
        if (state == 0) {
            if (!(key_bits->down[0] & BIT(ESC)))
                state = 1;
        } else if (state == 1) {
            if (key_bits->down[0] & BIT(ESC))
                state = 2;
        } else if (state == 2) {
            if (!(key_bits->down[0] & BIT(ESC))) {
                sprintf(diagnostic_buffer, "KEYBITS %8.8X %8.8X %8.8X %8.8X",
                        (unsigned)key_bits->down[0], (unsigned)key_bits->down[1], (unsigned)key_bits->down[2], (unsigned)key_bits->down[3]);
                debug_error(diagnostic_buffer);
                break;
            }
        }
    }
    reset_keys();
}


void reset_keys(void)
{
    pressed[0] = pressed[1] = pressed[2] = pressed[3] = 0;
    previous[0] = key_bits->pressed[0] = previous[1] = key_bits->pressed[1] =
    previous[2] = key_bits->pressed[2] = previous[3] = key_bits->pressed[3] = 0;
    memset(&keys, 0, sizeof(keys));
}


void clear_history(void)
{
    memset(ring.text, ' ', KEY_HISTORY_LENGTH);
    cursor = ring.text;
}

/* Return the end so callers can compare suffixes at negative offsets. */

char *key_history(void)
{
    static char text[KEY_HISTORY_LENGTH + 1];
    if (!changed)
        return NULL;
    changed = 0;
    memcpy(text, cursor, ring.text + KEY_HISTORY_LENGTH - cursor);
    memcpy(text + (ring.text + KEY_HISTORY_LENGTH - cursor), ring.text, cursor - ring.text);
    text[KEY_HISTORY_LENGTH] = 0;
    return text + KEY_HISTORY_LENGTH;
}


int first_key(void)
{
    int i;
    if (pressed[0]) {
        for (i = 0; i < 32; i++)
            if (pressed[0] & (1UL << i)) return i;
    } else if (pressed[1]) {
        for (i = 0; i < 32; i++)
            if (pressed[1] & (1UL << i)) return i + 32;
    } else if (pressed[2]) {
        for (i = 0; i < 32; i++)
            if (pressed[2] & (1UL << i)) return i + 64;
    } else if (pressed[3]) {
        for (i = 0; i < 32; i++)
            if (pressed[3] & (1UL << i)) return i + 96;
    }
    return 0;
}

int read_key(void)
{
    int key = first_key();
    if (key == RSHIFT) key = SHIFT;
    else if (key == RCTRL) key = CTRL;
    else if (key == RALT) key = ALT;
    return key;
}


int key_character(int key)
{
    int ch;
    if (key >= 64) return 0;
    if (key < 32)
        ch = lower_keys[key];
    else
        ch = upper_keys[key - 32];
    if (ch == '?') return 0;
    return ch;
}

int key_held(int key)
{
    if (key == SHIFT) return keys.values[KEY_SHIFT_DOWN];
    if (key == CTRL) return keys.values[KEY_CTRL_DOWN];
    if (key == ALT) return keys.values[KEY_ALT_DOWN];
    return DOWN(key);
}


int key_pressed(int key)
{
    if (key == SHIFT) return keys.values[KEY_SHIFT];
    if (key == CTRL) return keys.values[KEY_CTRL];
    if (key == ALT) return keys.values[KEY_ALT];
    return HIT(key);
}


void update_keys(void)
{
    int i;
    poll_keyboard();
    if (demo.recording) {
        demo.data[1] = key_bits->pressed[0];
        demo.data[2] = key_bits->pressed[1];
        demo.data[3] = key_bits->pressed[2];
        demo.data[4] = key_bits->pressed[3];
        /* KEYS stores a leading 1 and four pressed-key words. Playback reads the words without checking
         * the marker. */
        demo.data[0] = 1;
        SAVE_WritePacket(PK_KEYS, demo.data);
    }
    if (demo.playing) {
        if (key_bits->pressed[0] | key_bits->pressed[1] | key_bits->pressed[2] | key_bits->pressed[3]) {
            SAVE_StopDemoPlayback();
            stopDemo();
            memset(key_bits, 0, sizeof(*key_bits));
            mouse_key_read(); /* Poll again with demo playback off. This re-enters update_keys once. */
            return;
        }
        if (!SAVE_ReadPacket(PK_KEYS, demo.data)) {
            SAVE_StopDemoPlayback();
            memset(key_bits, 0, sizeof(*key_bits));
            FIELD(illegal_demo) = 1;
            return;
        }
        key_bits->pressed[0] = demo.data[1];
        key_bits->pressed[1] = demo.data[2];
        key_bits->pressed[2] = demo.data[3];
        key_bits->pressed[3] = demo.data[4];
    }

    pressed[0] = key_bits->pressed[0] & ~previous[0];
    pressed[1] = key_bits->pressed[1] & ~previous[1];
    pressed[2] = key_bits->pressed[2] & ~previous[2];
    pressed[3] = key_bits->pressed[3] & ~previous[3];
    previous[0] = key_bits->pressed[0];
    previous[1] = key_bits->pressed[1];
    previous[2] = key_bits->pressed[2];
    previous[3] = key_bits->pressed[3];

    keys.values[KEY_LEFT] = HIT(LEFT) ? 1 : 0;
    keys.values[KEY_RIGHT] = HIT(RIGHT) ? 1 : 0;
    keys.values[KEY_UP] = HIT(UP) ? 1 : 0;
    keys.values[KEY_DOWN] = HIT(DOWN_ARROW) ? 1 : 0;
    keys.values[KEY_LEFT_HELD] = DOWN(LEFT) ? 1 : 0;
    keys.values[KEY_RIGHT_HELD] = DOWN(RIGHT) ? 1 : 0;
    keys.values[KEY_UP_HELD] = DOWN(UP) ? 1 : 0;
    keys.values[KEY_DOWN_HELD] = DOWN(DOWN_ARROW) ? 1 : 0;
    keys.values[KEY_ESCAPE] = HIT(ESC) ? 1 : 0;
    keys.values[KEY_ENTER] = HIT(ENTER) ? 1 : 0;
    keys.values[KEY_ENTER_DOWN] = DOWN(ENTER) ? 1 : 0;
    keys.values[KEY_D] = HIT(SC_D) ? 1 : 0;
    keys.values[KEY_F] = HIT(SC_F) ? 1 : 0;
    keys.values[KEY_G] = HIT(SC_G) ? 1 : 0;
    keys.values[KEY_J] = HIT(SC_J) ? 1 : 0;
    keys.values[KEY_NO] = HIT(SC_N) ? 1 : 0;
    keys.values[KEY_B] = HIT(SC_B) ? 1 : 0;
    keys.values[KEY_P] = HIT(SC_P) ? 1 : 0;
    keys.values[KEY_Q_DOWN] = DOWN(SC_Q) ? 1 : 0;
    keys.values[KEY_S] = HIT(SC_S) ? 1 : 0;
    keys.values[KEY_T] = HIT(SC_T) ? 1 : 0;
    keys.values[KEY_W_DOWN] = DOWN(SC_W) ? 1 : 0;
    /* The original accepts T, Y, O, S and J as affirmative keys. */
    keys.values[KEY_YES] = ((pressed[0] & (BIT(SC_T) | BIT(21) | BIT(24) | BIT(SC_S))) ||
                      HIT(SC_J)) ? 1 : 0;
    keys.values[KEY_APOSTROPHE] = HIT(40) ? 1 : 0;
    keys.values[KEY_BRACKET_LEFT] = DOWN(26) ? 1 : 0;
    keys.values[KEY_BRACKET_RIGHT] = DOWN(27) ? 1 : 0;
    keys.values[KEY_EQUALS] = HIT(13) ? 1 : 0;
    keys.values[KEY_PAGE_UP] = DOWN(SC_PAGE_UP) ? 1 : 0;
    keys.values[KEY_PAGE_DOWN] = DOWN(SC_PAGE_DOWN) ? 1 : 0;
    keys.values[KEY_HOME] = DOWN(SC_HOME) ? 1 : 0;
    keys.values[KEY_END] = DOWN(SC_END) ? 1 : 0;
    keys.values[KEY_INSERT] = DOWN(SC_INSERT) ? 1 : 0;
    keys.values[KEY_DEL] = DOWN(SC_DELETE) ? 1 : 0;
    keys.values[KEY_TAB_DOWN] = DOWN(SC_TAB) ? 1 : 0;
    keys.values[KEY_BACKSLASH] = HIT(SC_BACKSLASH) ? 1 : 0;
    keys.values[KEY_F1] = HIT(59) ? 1 : 0;
    keys.values[KEY_F2] = HIT(60) ? 1 : 0;
    keys.values[KEY_F3] = HIT(61) ? 1 : 0;
    keys.values[KEY_F4] = HIT(62) ? 1 : 0;
    keys.values[KEY_F5] = HIT(63) ? 1 : 0;
    keys.values[KEY_F6] = HIT(64) ? 1 : 0;
    keys.values[KEY_F7] = HIT(65) ? 1 : 0;
    keys.values[KEY_F8] = HIT(66) ? 1 : 0;
    keys.values[KEY_F9] = HIT(67) ? 1 : 0;
    keys.values[KEY_F10] = HIT(68) ? 1 : 0;
    keys.values[KEY_F11] = HIT(87) ? 1 : 0;
    keys.values[KEY_F12] = HIT(88) ? 1 : 0;
    keys.values[KEY_NUMLOCK_DOWN] = DOWN(NUMLOCK) ? 1 : 0;
    keys.values[KEY_KEYPAD7_DOWN] = DOWN(71) ? 1 : 0;
    /* Pause arrives as the Ctrl plus NumLock scan-code pair. */
    keys.values[KEY_CTRL_NUMLOCK] = (((pressed[0] | key_bits->pressed[0]) & BIT(CTRL)) &&
                             ((pressed[2] | key_bits->pressed[2]) & BIT(NUMLOCK))) ? 1 : 0;
    keys.values[KEY_ANY] = (key_bits->pressed[0] | key_bits->pressed[1] | key_bits->pressed[2] | key_bits->pressed[3]) ? 1 : 0;

    /* Modifier values retain the scan-code masks. Test for nonzero. */
    keys.values[KEY_SHIFT_DOWN] = DOWN(SHIFT) | DOWN(RSHIFT);
    keys.values[KEY_CTRL_DOWN] = DOWN(CTRL) | DOWN(RCTRL);
    keys.values[KEY_ALT_DOWN] = DOWN(ALT) | DOWN(RALT);
    keys.values[KEY_SHIFT] = HIT(SHIFT) | HIT(RSHIFT);
    keys.values[KEY_CTRL] = HIT(CTRL) | HIT(RCTRL);
    keys.values[KEY_ALT] = HIT(ALT) | HIT(RALT);

    keyinput.sidestepleft = key_held(config.key.sidel);
    keyinput.sidestepright = key_held(config.key.sider);
    keyinput.left = key_held(config.key.left);
    keyinput.right = key_held(config.key.right);
    keyinput.up = key_held(config.key.up);
    keyinput.down = key_held(config.key.down);
    keyinput.jump = key_held(config.key.jump);
    keyinput.side = key_held(config.key.side);
    keyinput.fire = key_held(config.key.fire);
    keyinput.sniper = key_pressed(config.key.sniper);
    keyinput.turbo = key_held(config.key.turbo);
    keyinput.sturbo = key_pressed(config.key.sturbo);
    keyinput.lookup = key_held(config.key.lookup);
    keyinput.lookdown = key_held(config.key.lookdown);
    keyinput.zoomin = key_held(config.key.zoomin);
    keyinput.zoomin1 = key_pressed(config.key.zoomin);
    keyinput.zoomout = key_held(config.key.zoomout);
    keyinput.zoomout1 = key_pressed(config.key.zoomout);
    keyinput.item1 = key_pressed(config.key.number[0]);
    keyinput.item2 = key_pressed(config.key.number[1]);
    keyinput.item3 = key_pressed(config.key.number[2]);
    keyinput.item4 = key_pressed(config.key.number[3]);
    keyinput.item5 = key_pressed(config.key.number[4]);
    keyinput.item6 = key_pressed(config.key.number[5]);
    keyinput.item7 = key_pressed(config.key.number[6]);
    keyinput.item8 = key_pressed(config.key.number[7]);
    keyinput.item9 = key_pressed(config.key.number[8]);
    keyinput.item0 = key_pressed(config.key.number[9]);
    keyinput.itemnext = key_pressed(config.key.itemnext);
    keyinput.itemprev = key_pressed(config.key.itemprev);
    keyinput.itemuse = key_pressed(config.key.itemuse);

    /* Letters and digits have a fixed scan order for simultaneous hits. */
    if ((pressed[1] & ALNUM_WORD_1) | (pressed[0] & ALNUM_WORD_0)) {
        changed = 1;
        for (i = 0; i < 36; i++) {
            if (pressed[letter_word[i]] & letter_mask[i]) {
                if (i >= 26)
                    *cursor++ = '0' + i - 26;
                else
                    *cursor++ = 'a' + i;
                if (cursor >= ring.text + KEY_HISTORY_LENGTH)
                    cursor = ring.text;
            }
        }
    }
    key_bits->pressed[0] = key_bits->down[0];
    key_bits->pressed[1] = key_bits->down[1];
    key_bits->pressed[2] = key_bits->down[2];
    key_bits->pressed[3] = key_bits->down[3];
}
