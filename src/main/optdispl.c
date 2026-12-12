#include <string.h>
#include <stdio.h>
#include "menu.h"
#include "mdkmem.h"
extern int display_row;

















extern unsigned char *display_lut, *shaded_lut;

void refresh_colors(void);
void refresh_display(void);


/* UNRESOLVED: byte mismatch at +24 */
void draw_color_test(void)
{
    int band, i, x, first, y = 200;
    for (band = 0; band < 4; ++band, y += 32) {
        first = 64 + band * 48;
        x = 60;
        for (i = 0; i < 48; ++i, x += 10) {
            fill_box(first + i, x, y, x + 9, y + 31);
        }
    }
}

/* Preserve the source line number of the diagnostic below. */












/* UNRESOLVED: unplaced CONST pool */
void open_display(void)
{
    int i, value;
    menu_mode = 7;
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
/* UNRESOLVED: unplaced CONST pool */
void close_display(void)
{
    menu_mode = 11;
    write_palette(0, 256, display_lut);

    mem_free(shaded_lut, SOURCE, __LINE__);
    mem_free(display_lut, SOURCE, __LINE__);
}

/* 00425ab4 */
void cycle_brightness(void)
{
    unsigned char palette[768];
    read_palette(palette);
    if (++brightness >= 8)
        brightness = 0;
    write_palette(0, 256, palette);
    refresh_colors();
    refresh_display();
}

/* UNRESOLVED: unplaced CONST pool */
void display_menu(void)
{
    int row;
    char text[80], *format;
    if (up_pressed() && --display_row < 0) display_row = 2;
    if (down_pressed() && ++display_row >= 3) display_row = 0;
    if (mouse_dx || mouse_dy || mouse_button) {
        if (pointer_x > 590) pointer_x = 590;
        if (pointer_y > 350) pointer_y = 350;
        row = (pointer_y - 5) / 36;
        if (row >= 0 && row < 3)
            display_row = row;
    }
    if (escape_key) {
        close_display();
        return;
    }
    if (left_pressed()) {
        if (display_row == 0) {
            if (--brightness < 0) brightness = 7;
            config_changed = 1;
            write_palette(0, 256, shaded_lut);
        } else if (display_row == 1) {
            forcepcorrect = !forcepcorrect;
            config_changed = 1;
        }
    }
    if (right_pressed()) {
        if (display_row == 0) {
            if (++brightness >= 8) brightness = 0;
            config_changed = 1;
            write_palette(0, 256, shaded_lut);
        } else if (display_row == 1) {
            forcepcorrect = !forcepcorrect;
            config_changed = 1;
        }
    }
    if (accept_pressed()) {
        if (display_row == 0) {
            if (++brightness >= 8) brightness = 0;
            config_changed = 1;
            write_palette(0, 256, shaded_lut);
        } else if (display_row == 1) {
            forcepcorrect = !forcepcorrect;
            config_changed = 1;
        } else {
            close_display();
            return;
        }
    }
    start_frame();
    format = resource_find("DSP_BRGT");
    sprintf(text, format, brightness);
    draw_menu_text(display_row == 0, 31, text);
    draw_menu_text(display_row == 1, 67, resource_find(forcepcorrect ? "DSP_DETH" : "DSP_DETL"));
    draw_menu_text(display_row == 2, 103, resource_find("DSP_QUIT"));
    draw_color_test();
    draw_pointer(pointer_x, pointer_y);
    end_frame();
    finish_frame();
}
