#include <stdlib.h>
#include <string.h>
#include "fields.h"
#include "menu.h"
#include "mdkmem.h"

#define WIDTH 600
#define HEIGHT 360
#define FIRE_BASE ((HEIGHT - 1) * WIDTH)
extern byte *screen;

/* The last row supplies random heat to the rows above. */
static byte *fire;

/* Original diagnostic at line 246. */































































































































































































































/* No caller in the image: the boundary is reviewed (D51), the name is ours. */
void intro_init(void)
{
    unsigned char *p;
    int i;

    FIELD(game_state) = 1;
    fire = MemAllocMsg(WIDTH * HEIGHT, "wibble", SOURCE, __LINE__);
    memset(fire, 0, WIDTH * HEIGHT);
    p = fire + FIRE_BASE;
    for (i = 0; i < WIDTH; i++)
        *p++ = (rand() & 127) + 128;
}







void intro_finit(void)
{
    mem_free(fire, SOURCE, __LINE__);
}

void intro_frame(void)
{
    int x, row, heat;
    unsigned char *p, *dest;

    start_frame();
    for (row = FIRE_TOP_ROW; row < HEIGHT - 1; row++) {
        p = fire + 1 + row * WIDTH;
        dest = screen + 1 + row * WIDTH;
        for (x = 0; x < WIDTH - 2; x++) {
            heat = ((p[WIDTH + 1] + (p[WIDTH] * 5 + (*p + p[WIDTH - 1]))) >> 3)
                 - (rand() & 7);
            if (heat < 0)
                heat = 0;
            *p++ = heat;
            *dest++ = ((unsigned char)heat >> 4) + 48;
        }
    }
    p = fire + FIRE_BASE;
    for (x = 0; x < WIDTH; x++)
        *p++ = (rand() & 127) + 128;
    end_frame();
}
