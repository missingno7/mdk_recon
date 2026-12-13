/* Inferred path main/gfx_span.c from the PC function group. */
#include <stdlib.h>

/* The callers put the full converted shade in EBX. The plotter stores BL. */
void screen_plot(int, int, int);
/* UNRESOLVED: held */
void draw_shaded_line(int shade1, int shade2, int x1, int y1, int x2, int y2)
{
    int width = abs(x2 - x1);
    int height = abs(y2 - y1);

    if (height <= width) {
        int x, y, end, y_step;
        int error, twice_height, diagonal_error;
        float shade, shade_step;

        if (x1 > x2) {
            end = x1;
            x = x2;
            y = y2;
            if (height == 0)
                y_step = 0;
            else if (y1 < y2)
                y_step = -1;
            else
                y_step = 1;
            shade = shade2;
            shade_step = (float)(shade1 - shade2) / (float)(end - x + 1);
        } else {
            end = x2;
            x = x1;
            y = y1;
            if (height == 0)
                y_step = 0;
            else if (y1 < y2)
                y_step = 1;
            else
                y_step = -1;
            shade = shade1;
            shade_step = (float)(shade2 - shade1) / (float)(end - x + 1);
        }

        twice_height = 2 * height;
        error = twice_height - width;
        diagonal_error = 2 * (height - width);
        screen_plot(x, y, (int)shade);
        while (x < end) {
            ++x;
            if (error < 0) {
                error += twice_height;
            } else {
                y += y_step;
                error += diagonal_error;
            }
            shade += shade_step;
            screen_plot(x, y, (int)shade);
        }
    } else {
        int x, y, end, x_step;
        int error, twice_width, diagonal_error;
        float shade, shade_step;

        if (y1 > y2) {
            end = y1;
            y = y2;
            x = x2;
            if (width == 0)
                x_step = 0;
            else if (x1 < x2)
                x_step = -1;
            else
                x_step = 1;
            shade = shade2;
            shade_step = (float)(shade1 - shade2) / (float)(end - y + 1);
        } else {
            end = y2;
            y = y1;
            x = x1;
            if (width == 0)
                x_step = 0;
            else if (x1 < x2)
                x_step = 1;
            else
                x_step = -1;
            shade = shade1;
            shade_step = (float)(shade2 - shade1) / (float)(end - y + 1);
        }

        twice_width = 2 * width;
        error = twice_width - height;
        diagonal_error = 2 * (width - height);
        do {
            screen_plot(x, y, (int)shade);
            if (y >= end)
                break;
            ++y;
            if (error < 0) {
                error += twice_width;
            } else {
                x += x_step;
                error += diagonal_error;
            }
            shade += shade_step;
        } while (1);
    }
}
