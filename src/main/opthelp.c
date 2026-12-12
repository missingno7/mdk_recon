/* Provisional filename. Help screen between display and options. */
#include <stdio.h>
#include "menu.h"
#include "3d_snd2.h"
extern int previous_mode;

/* 00425e70 */
void open_help(void)
{
    if (game_state && !menu_mode)
        SOUND_Pause();
    previous_mode = menu_mode;
    menu_mode = 10;
    clearVideo();
}

/* 00425eac */
void close_help(void)
{
    menu_mode = previous_mode;
    if (game_state && !menu_mode) {
        SOUND_Resume();
        if (game_state == 3)
            resume_game();
    }
}

/* 00425ee4 */
void help_line(int row, char *key)
{
    char *text = resource_find(key);
    char *p = text;
    while (*p) {
        if (*p == '\t') break;
        ++p;
    }
    if (*p != '\t') {
        draw_text(0, 4, 60 + row * 16, text);
    } else {
        *p = 0;
        draw_text(0, 4, 60 + row * 16, text);
        draw_text(0, 150, 60 + row * 16, p + 1);
        *p = '\t';
    }
}

/* UNRESOLVED: byte mismatch at +82 */
void show_help(void)
{
    int row, i;
    char key[12];
    if (escape_key || accept_pressed() || up_pressed() || down_pressed() ||
        left_pressed() || right_pressed()) {
        close_help();
        return;
    }
    start_frame();
    gf_text_bigcen(0, 31, resource_find("HELP_TOP"));
    for (row = 0, i = 1; i <= 18; ++i) {
        sprintf(key, "HELP_%2.2d", i);
        help_line(row++, key);
    }
    draw_centered(0, 354, resource_find("HELP_BOT"));
    draw_pointer(pointer_x, pointer_y);
    end_frame();
    finish_frame();
}
