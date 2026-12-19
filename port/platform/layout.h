#ifndef MDK_LAYOUT_H
#define MDK_LAYOUT_H

#include "backend.h"

/* Both logical rectangles are centred on the same point in page space.
 * The destination uses GL's bottom-left origin. */
typedef struct {
    SDL_Rect pixels;
    int width, height;
} Placement;

Placement page_placement(int w, int h);
Placement view_placement(int w, int h);
SDL_Rect placed_rect(Placement p, int x, int y, int w, int h);
SDL_FRect window_mapping(Placement p, int dw, int dh, int w, int h);

#endif
