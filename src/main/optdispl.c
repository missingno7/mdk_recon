#include <string.h>
#include <stdio.h>
#include "menu.h"
#include "video.h"
#include "mdkmem.h"
#include "mouse.h"
extern int display_row;















unsigned char *display_lut = NULL, *shaded_lut = NULL;





/* colour test bars for the display options */
void optdispl_drawbar(void)
{
    int i, band, first, x, y = 200;
    for (band = 0; band < 4; y += 32, ++band) {
        x = 60;
        first = 64 + band * 48;
        for (i = 0; i < 48; x += 10, ++i) {
            gf_fillrect(first + i, x, y, x + 9, y + 31);
        }
    }
}

/* Preserve the source line number of the diagnostic below. */













void optdispl_init(void)
{
    int i, value;
    GAME_STATE.menu_mode = 7;
    display_row = 2;
    display_lut = MemAllocMsg(768, "dlut", SOURCE, __LINE__);
    shaded_lut = MemAllocMsg(768, "slut", SOURCE, __LINE__);
    read_palette(display_lut);
    memcpy(shaded_lut, display_lut, 192);
    for (i = 0; i < 48; ++i) {
        value = i * 255 / 47;
        shaded_lut[(64 + i)*3 + 0] = value;
        shaded_lut[(64 + i)*3 + 1] = value;
        shaded_lut[(64 + i)*3 + 2] = value;
        shaded_lut[(112 + i)*3 + 0] = value;
        shaded_lut[(112 + i)*3 + 1] = 0;
        shaded_lut[(112 + i)*3 + 2] = 0;
        shaded_lut[(160 + i)*3 + 0] = 0;
        shaded_lut[(160 + i)*3 + 1] = value;
        shaded_lut[(160 + i)*3 + 2] = 0;
        shaded_lut[(208 + i)*3 + 0] = 0;
        shaded_lut[(208 + i)*3 + 1] = 0;
        shaded_lut[(208 + i)*3 + 2] = value;
    }
    setPalette(shaded_lut);
}

void optdispl_finit(void)
{
    GAME_STATE.menu_mode = 11;
    write_palette(0, 256, display_lut);

    mem_free(shaded_lut, SOURCE, __LINE__);
    mem_free(display_lut, SOURCE, __LINE__);
}

/* 00425ab4 */
void cycle_brightness(void)
{
    unsigned char palette[768];
    read_palette(palette);
    if (++config.brightness >= 8)
        config.brightness = 0;
    write_palette(0, 256, palette);
    refresh_colors();
    refresh_display();
}


void optdispl_action(void)
{
    int row;
    char text[80], *format;
    if (options_up() && --display_row < 0) display_row = 2;
    if (options_down() && ++display_row >= 3) display_row = 0;
    if (mouse.mouse_dx || mouse.mouse_dy || mouse.keys) {
        if (mouse.pointer_x > 590) mouse.pointer_x = 590;
        if (mouse.pointer_y > 350) mouse.pointer_y = 350;
        row = (mouse.pointer_y - 5) / 36;
        if (row >= 0 && row < 3)
            display_row = row;
    }
    if (FIELD(escape_key)) {
        optdispl_finit();
        return;
    }
    if (options_left()) {
        if (display_row == 0) {
            if (--config.brightness < 0) config.brightness = 7;
            config.modified = 1;
            write_palette(0, 256, shaded_lut);
        } else if (display_row == 1) {
            config.forcepcorrect = !config.forcepcorrect;
            config.modified = 1;
        }
    }
    if (options_right()) {
        if (display_row == 0) {
            if (++config.brightness >= 8) config.brightness = 0;
            config.modified = 1;
            write_palette(0, 256, shaded_lut);
        } else if (display_row == 1) {
            config.forcepcorrect = !config.forcepcorrect;
            config.modified = 1;
        }
    }
    if (options_click()) {
        if (display_row == 0) {
            if (++config.brightness >= 8) config.brightness = 0;
            config.modified = 1;
            write_palette(0, 256, shaded_lut);
        } else if (display_row == 1) {
            config.forcepcorrect = !config.forcepcorrect;
            config.modified = 1;
        } else {
            optdispl_finit();
            return;
        }
    }
    start_frame();
    format = gf_text_find("DSP_BRGT");
    sprintf(text, format, config.brightness);
    options_text_bigcen(display_row == 0, 31, text);
    options_text_bigcen(display_row == 1, 67, gf_text_find(config.forcepcorrect ? "DSP_DETH" : "DSP_DETL"));
    options_text_bigcen(display_row == 2, 103, gf_text_find("DSP_QUIT"));
    optdispl_drawbar();
    draw_pointer(mouse.pointer_x, mouse.pointer_y);
    end_frame();
    finish_frame();
}
