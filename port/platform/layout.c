#include "layout.h"

static Placement fit(int w, int h, int width, int height)
{
    int x = SDL_min(w, h * width / height);
    int y = SDL_min(h, w * height / width);
    return (Placement){{(w - x) / 2, (h - y) / 2, x, y}, width, height};
}

Placement page_placement(int w, int h)
{
    return fit(w, h, 640, 480);
}

Placement view_placement(int w, int h)
{
    return fit(w, h, 600, 360);
}

/* Round edges independently, including negative offsets during shake. */
static int edge(int offset, int pixels, int extent)
{
    int value = offset * pixels;
    return (value + (value < 0 ? -extent / 2 : extent / 2)) / extent;
}

SDL_Rect placed_rect(Placement p, int x, int y, int w, int h)
{
    x -= (640 - p.width) / 2;
    y = (480 + p.height) / 2 - y - h;
    int left = edge(x, p.pixels.w, p.width);
    int bottom = edge(y, p.pixels.h, p.height);
    return (SDL_Rect){p.pixels.x + left, p.pixels.y + bottom,
                      edge(x + w, p.pixels.w, p.width) - left,
                      edge(y + h, p.pixels.h, p.height) - bottom};
}

/* Page origin and pixel steps in SDL's top-left window coordinates.
 * The drawable can be denser than the window and its bars may be odd. */
SDL_FRect window_mapping(Placement p, int dw, int dh, int w, int h)
{
    SDL_Rect r = p.pixels;
    float sx = (float)w / dw, sy = (float)h / dh;
    float dx = r.w * sx / p.width, dy = r.h * sy / p.height;
    return (SDL_FRect){r.x * sx - (640 - p.width) / 2 * dx,
                       (dh - r.y - r.h) * sy - (480 - p.height) / 2 * dy, dx, dy};
}
