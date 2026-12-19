/* Inferred path main/gfx_span.c from the PC function group. */
#include <stdlib.h>

/* The indexed line plotter receives the shade in EBX and stores BL.
 * This entry is unused by the PC frame path. */
void screen_plot(int, int, int);
/* Mac traceback gfx_line_fade__Fiiiiii, PC entry 00416d00. */
void gfx_line_fade(int shade1, int shade2, int x1, int y1, int x2, int y2)
{
#ifdef MDK_NATIVE
    if (native2d_line(shade1, shade2, x1, y1, x2, y2)) return;
#endif
    int width, height;
    int straight_error;
    int diagonal_error, error;
    int x, y;
    int x_end, y_end;
    int y_step, x_step;
    float shade, shade_step;

    width = abs(x2 - x1);
    height = abs(y2 - y1);

    if (height <= width) {
        if (x1 > x2) {
            x = x2;
            y = y2;
            x_end = x1;
            if (height == 0)
                y_step = 0;
            else if (y1 < y2)
                y_step = -1;
            else
                y_step = 1;
            shade = shade2;
            shade_step = (float)(shade1 - shade2) / (float)(x_end - x + 1);
        } else {
            x = x1;
            y = y1;
            x_end = x2;
            if (height == 0)
                y_step = 0;
            else if (y1 < y2)
                y_step = 1;
            else
                y_step = -1;
            shade = shade1;
            shade_step = (float)(shade2 - shade1) / (float)(x_end - x + 1);
        }

        straight_error = 2 * height;
        error = straight_error - width;
        diagonal_error = 2 * (height - width);
        screen_plot(x, y, (int)shade);
        while (x < x_end) {
            ++x;
            if (error < 0) {
                error += straight_error;
            } else {
                y += y_step;
                error += diagonal_error;
            }
            shade += shade_step;
            screen_plot(x, y, (int)shade);
        }
    } else {
        if (y1 > y2) {
            x = x2;
            y = y2;
            y_end = y1;
            if (width == 0)
                x_step = 0;
            else if (x1 < x2)
                x_step = -1;
            else
                x_step = 1;
            shade = shade2;
            shade_step = (float)(shade1 - shade2) / (float)(y_end - y + 1);
        } else {
            x = x1;
            y = y1;
            y_end = y2;
            if (width == 0)
                x_step = 0;
            else if (x1 < x2)
                x_step = 1;
            else
                x_step = -1;
            shade = shade1;
            shade_step = (float)(shade2 - shade1) / (float)(y_end - y + 1);
        }

        straight_error = 2 * width;
        error = straight_error - height;
        diagonal_error = 2 * (width - height);
        screen_plot(x, y, (int)shade);
        while (y < y_end) {
            ++y;
            if (error < 0) {
                error += straight_error;
            } else {
                x += x_step;
                error += diagonal_error;
            }
            shade += shade_step;
            screen_plot(x, y, (int)shade);
        }
    }
}
