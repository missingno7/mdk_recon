#ifndef MDK_KEYBINDINGS_H
#define MDK_KEYBINDINGS_H

#include "config.h"

/* Keys.c uses the entire group of consecutive scan codes. The symbol
 * database names its first word keyleft. Keep that linker name. */
#pragma pack(1)
typedef struct {
    int left, right, up, down, jump, side, fire, sniper, turbo, sturbo;
    int lookup, lookdown, zoomin, zoomout, number[10];
    int itemnext, itemprev, itemuse, sidel, sider;
} KeyBindings;
#pragma pack()
#define BINDING(name) (((KeyBindings *)&keyleft)->name)

#endif
