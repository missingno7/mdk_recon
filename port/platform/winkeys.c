#include "backend.h"

KeyState keyboard_state;
KeyState *key_bits = &keyboard_state;

/* DirectInput E0 keys use the upper bit. main/keys.c indexes four 32-bit words. */
unsigned char extended_scan_codes[128] = {
    [28]=96, [29]=97, [53]=98, [55]=99, [56]=101, [71]=102, [72]=103,
    [73]=104, [75]=105, [77]=106, [79]=107, [80]=108, [81]=109, [82]=110,
    [83]=111, [91]=125, [92]=126, [93]=127
};

static const unsigned char direct_input[SDL_SCANCODE_COUNT] = {
    [SDL_SCANCODE_A] = 30,48,46,32,18,33,34,35,23,36,37,38,50,49,24,25,16,19,31,20,22,47,17,45,21,44,
    [SDL_SCANCODE_1] = 2,3,4,5,6,7,8,9,10,11,
    [SDL_SCANCODE_RETURN] = 28,1,14,15,57,12,13,26,27,43,43,39,40,41,51,52,53,58,
    [SDL_SCANCODE_F1] = 59,60,61,62,63,64,65,66,67,68,87,88,
    [SDL_SCANCODE_PRINTSCREEN] = 183,70,69,210,199,201,211,207,209,205,203,208,200,
    [SDL_SCANCODE_NUMLOCKCLEAR] = 69,181,55,74,78,156,79,80,81,75,76,77,71,72,73,82,83,
    [SDL_SCANCODE_NONUSBACKSLASH] = 86,221,
    [SDL_SCANCODE_LCTRL] = 29,42,56,219,157,54,184,220
};

void update_scan_code(int down, int scan, int extended)
{
    if ((unsigned)scan >= 128)
        return;
    if (extended)
        scan = extended_scan_codes[scan];
    if (!scan)
        return;
    int index = scan >> 5;
    unsigned long mask = 1UL << (scan & 31);
    if (down) {
        key_bits->pressed[index] |= mask;
        key_bits->down[index] |= mask;
    } else {
        key_bits->down[index] &= ~mask;
    }
}

void keyboard_event(const SDL_KeyboardEvent *key)
{
    if (!key->repeat && (unsigned)key->scancode < SDL_SCANCODE_COUNT) {
        int scan = direct_input[key->scancode];
        update_scan_code(key->type == SDL_EVENT_KEY_DOWN, scan & 127, scan & 128);
    }
}

void poll_keyboard(void)
{
    pumpEvents();
}
