/* Inferred path: main/fade.c. */
#include <time.h>
#include "menu.h"
#include "video.h"

#define FIXED_COLOURS 64

void resetPalette(void) /* setPalette writes the fixed menu colours followed by the current level colours. */
{
    write_palette(0, 256, menu_palette);
}

void setPalette(byte *palette)
{
    write_palette(0, FIXED_COLOURS, menu_palette);
    write_palette(FIXED_COLOURS, 192, palette + FIXED_COLOURS * 3);
}

void flash_palette_color(int duration, int red, int green, int blue)
{
    byte previous[256 * 3], solid[256 * 3];
    int count = 256;
    byte *rgb = solid;
    clock_t end;

    while (count-- > 0) {
        *rgb++ = red;
        *rgb++ = green;
        *rgb++ = blue;
    }
    read_palette(previous);
    write_palette(0, 256, solid);
    end = duration * CLOCKS_PER_SEC / 30; /* The busy wait converts 1/30-second ticks to clock units. */
    end += clock();
    while (clock() < end) {
    }
    write_palette(0, 256, previous);
}
