/* Inferred path share/blit_scale.c from the PC function group. */
#include "mdk.h"
#include "menu.h"
#include "video.h"
#include "blit.h"
#include "camera.h"

#include "fields.h"

/* Both scalers clip to the same bounds. The frame path also handles the view origin, lock and palette. */
void blit_scaled_to_frame(const BLIT *blit)
{
#ifdef MDK_NATIVE
    if (native2d_scaled(blit)) return;
#endif
    BLITPASS run;
    int pitch;
    unsigned short *frame;
    int x, y, x_start, y_step, x_step, y_start, bottom, right;
    int colour;

    run.size[0] = (blit->image_width * blit->scale_x) >> 8;
    run.size[1] = (blit->image_height * blit->scale_y) >> 8;
    if (run.size[0] <= 0 || run.size[1] <= 0)
        return;

    x_start = y_start = 0;
    run.source = blit->image;
    x = blit->x - (run.size[0] >> 1);
    x_step = (blit->image_width << 16) / run.size[0];
    x -= VIEW.topleft[0];
    if (x < 0) {
        run.size[0] += x;
        if (run.size[0] <= 0)
            return;
        x_start = -(x * x_step);
        run.source += x_start >> 16;
        x = 0;
    }
    y = blit->y - (run.size[1] >> 1);
    y_step = (blit->image_height << 16) / run.size[1];
    y -= VIEW.topleft[1];
    if (y < 0) {
        run.size[1] += y;
        if (run.size[1] <= 0)
            return;
        y_start -= y * y_step;
        run.source += (y_start >> 16) * blit->image_width;
        y = 0;
    }

    right = FIELD(scale_clip_width) - x;
    bottom = FIELD(scale_clip_height) - y;
    if (right <= 0 || bottom <= 0)
        return;
    if (run.size[0] > right)
        run.size[0] = right;
    if (run.size[1] > bottom)
        run.size[1] = bottom;

    run.x_step = x_step >> 16;
    { /* The frame path computes each low fractional half before placing it in the blit pass. */
        unsigned x_frac, y_frac;
        x_frac = (x_start & 0xffffU) << 16;
        run.x_start_frac = x_frac;
        y_frac = (y_start & 0xffffU) << 16;
        run.y_start_frac = y_frac;
    }
    x_step = (x_step & 0xffffU) << 16;
    run.x_step_frac = x_step;
    run.y_step_frac = (y_step & 0xffffU) << 16;
    run.y_step = blit->image_width * (y_step >> 16);
    run.source_width = blit->image_width;
    lockFrame(&frame, &pitch);
    pitch >>= 1;
    run.dest = frame + (y + VIEW.topleft[1]) * pitch + x + VIEW.topleft[0];
    for (colour = 0; colour < 256; ++colour)
        run.palette[colour] = palette_remap[colour];
    run.dest_skip = (pitch - run.size[0]) * sizeof(*frame);
    run.colour_map = blit->colour_map;
    blit->draw(&run);
    unlockFrame();
}

void blit_scaled_to_buffer(const BLIT *blit, int width, int height,
                           int pitch, byte *frame)
{
    BLITPASS run;
    int y, x;
    int bottom;
    int x_start, x_step;
    int y_start, right, y_step;

    run.size[0] = (blit->image_width * blit->scale_x) >> 8;
    run.size[1] = (blit->image_height * blit->scale_y) >> 8;
    if (run.size[0] <= 0 || run.size[1] <= 0)
        return;

    run.source = blit->image;
    x = blit->x - (run.size[0] >> 1);
    x_step = (blit->image_width << 16) / run.size[0];
    y_start = x_start = 0;
    if (x < 0) {
        run.size[0] += x;
        if (run.size[0] <= 0)
            return;
        x_start = -(x * x_step);
        run.source += x_start >> 16;
        x = 0;
    }
    y = blit->y - (run.size[1] >> 1);
    y_step = (blit->image_height << 16) / run.size[1];
    if (y < 0) {
        run.size[1] += y;
        if (run.size[1] <= 0)
            return;
        y_start -= y * y_step;
        run.source += (y_start >> 16) * blit->image_width;
        y = 0;
    }

    right = width - x;
    bottom = height - y;
    if (right <= 0 || bottom <= 0)
        return;
    if (run.size[0] > right)
        run.size[0] = right;
    if (run.size[1] > bottom)
        run.size[1] = bottom;

    run.x_step = x_step >> 16;
    run.x_step_frac = (x_step & 0xffff) << 16;
    run.x_start_frac = (x_start & 0xffff) << 16;
    run.y_start_frac = (y_start & 0xffff) << 16;
    run.y_step_frac = (y_step & 0xffff) << 16;
    run.y_step = blit->image_width * (y_step >> 16);
    run.source_width = blit->image_width;
    run.dest = frame + y * pitch + x;
    run.dest_skip = pitch - run.size[0];
    run.colour_map = blit->colour_map;
    blit->draw(&run);
}
