/* Inferred path: main/error.c. */
#include <string.h>
#include "gf_text.h"
#include "video.h"
#include "mdkstate.h"
#include "mouse.h"
extern int save_heading(int, char *);

static int showing_error = 0;

void display_error(char *message)
{
    char *heading;
    /* The original starts the frame before either early exit. Preserve the order in both dialogs. */
    start_frame();
    if (!gameInitialized || showing_error)
        return;
    showing_error = 1;
    write_palette(0, 256, menu_palette);
    gf_text_bigcen(0, 31, gf_text_find("ERR_M1"));
    heading = gf_text_find("ERR_M2");
    gf_text_bigcen(0, 67, heading);
    if (gf_text_smallwidth(message) > 600) {
        /* The original splits the message using the heading length. */
        char *split = message + strlen(heading) / 2;
        char saved = *split;
        *split = 0;
        gf_text_smallcen(0, 100, message);
        *split = saved;
        message = split;
    }
    gf_text_smallcen(0, 125, message);
    write_palette(0, 256, menu_palette);
    end_frame();
    do {
        pumpEvents();
        mouse_key_read();
    } while (!mouse.buttons && !FIELD(accept_key) && !FIELD(escape_key));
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
        mouse_key_read();
    } while (!mouse.buttons && !FIELD(accept_key) && !FIELD(escape_key));
    showing_error = 0;
}
