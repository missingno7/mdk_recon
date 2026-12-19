#include "layout.h"
#include "state.h"
#include "fall_3d.h"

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

bool gameplay_view(bool scene, bool background)
{
    if (!video.fill || GAME_STATE.menu_mode != SubModeNone)
        return false;
    switch (GAME_STATE.game_state) {
    case ModeTraversal:
    case ModeStream:
        return scene;
    case ModeFreefall:
        /* The landscape and city precede begin_scene. The intro also
         * submits a model, but the fall clock hasn't started yet. */
        return fall.time > 0 && (scene || background);
    default:
        return false;
    }
}
