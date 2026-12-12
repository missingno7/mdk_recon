/* Inferred path: share/winkeys.c. */
#include "mdk.h"
#include "platform_input.h"
#include <string.h>

#include "keys.h"

KeyState keyboard_state;
KeyState *key_bits = &keyboard_state;
extern unsigned char extended_scan_codes[128];

void update_scan_code(int down, int scan, int extended)
{
    unsigned long mask;
    int index;

    if (extended)
        scan = extended_scan_codes[scan];

    index = scan >> 5;
    mask = 1UL << (scan & 31);
    if (down) {
        key_bits->pressed[index] |= mask;
        key_bits->down[index] |= mask;
    } else {
        key_bits->down[index] &= ~mask;
    }
}

/* UNRESOLVED: byte mismatch at +b9 */
void poll_keyboard(void)
{
    DeviceEvent events[64];
    DWORD count;
    unsigned i;
    LONG result;

    if (di_keyboard) {
        di_keyboard_acquired = 1;
        do {
            count = 64;
            memset(events, 0, sizeof(events));
            result = di_keyboard->vt->GetDeviceData(di_keyboard, sizeof(DeviceEvent),
                                                     events, &count, 0);
            if (result != INPUT_LOST && result != INPUT_NOT_ACQUIRED)
                break;
            if (di_keyboard->vt->Acquire(di_keyboard) != 0) {
                di_keyboard_acquired = 0;
                break;
            }
        } while (1);

        if (result == 0 || result == 1) {
            for (i = 0; i < count; ++i) {
                int scan = events[i].offset & 255;
                DWORD down;
                int index;
                unsigned long mask;
                if (scan > 127)
                    scan = extended_scan_codes[scan & 127];
                index = scan >> 5;
                down = events[i].data & 0x80;
                mask = 1UL << (scan & 31);
                if (down) {
                    key_bits->pressed[index] |= mask;
                    key_bits->down[index] |= mask;
                } else {
                    key_bits->down[index] &= ~mask;
                }
            }
        }
    }
}
