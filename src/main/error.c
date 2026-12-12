/* Inferred path: main/error.c. */
#include <string.h>
#include "gf_text.h"
#include "mdkstate.h"

extern int save_heading(int, char *);

static int showing_error = 0;

void display_error(char *message)
{
    char *heading;
    start_frame();
    if (!gameInitialized || showing_error)
        return;
    showing_error = 1;
    write_palette(0, 256, menu_palette);
    gf_text_bigcen(0, 31, resource_find("ERR_M1"));
    heading = resource_find("ERR_M2");
    gf_text_bigcen(0, 67, heading);
    if (text_width(message) > 600) {
        /* The original measures the heading to split the message. */
        char *split = message + strlen(heading) / 2;
        char saved = *split;
        *split = 0;
        draw_centered(0, 100, message);
        *split = saved;
        message = split;
    }
    draw_centered(0, 125, message);
    write_palette(0, 256, menu_palette);
    end_frame();
    do {
        pumpEvents();
        update_clock();
    } while (!mouse_button && !accept_key && !escape_key);
    showing_error = 0;
}

void report_error(char *message)
{
    start_frame();
    if (!gameInitialized || showing_error)
        return;
    showing_error = 1;
    save_heading(100, message);
    write_palette(0, 256, menu_palette);
    end_frame();
    do {
        pumpEvents();
        update_clock();
    } while (!mouse_button && !accept_key && !escape_key);
    showing_error = 0;
}
