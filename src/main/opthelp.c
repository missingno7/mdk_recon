/* Display help menu (Mac unit opthelp). */
#include <stdio.h>
#include "menu.h"
#include "keys.h"
#include "mouse.h"
#include "video.h"
#include "3d_snd2.h"

#define HELP_BODY_RIGHT 150
#define HELP_BODY_LEFT 4
#define HELP_VISIBLE_LINES 18

int previous_mode;

/* 00425e70 */
void opthelp_init(void)
{
    if (GAME_STATE.game_state && !GAME_STATE.menu_mode)
        SOUND_Pause();
    previous_mode = GAME_STATE.menu_mode; /* Sign-extend the saved submode byte. */
    GAME_STATE.menu_mode = SubModeHelp;
    clearVideo();
}

/* 00425eac */
void opthelp_finit(void)
{
    GAME_STATE.menu_mode = previous_mode;
    if (GAME_STATE.game_state && !GAME_STATE.menu_mode) {
        SOUND_Resume();
        if (GAME_STATE.game_state == 3)
            traversal_resume();
    }
}

/* 00425ee4 */
void help_item(int row, char *key)
{
    char *text = gf_text_find(key);
    char *p = text;
    while (*p) {
        if (*p == '\t') break;
        ++p;
    }
    if (*p != '\t') {
        gf_text_smallleft(0, HELP_BODY_LEFT, 60 + row * 16, text);
    } else {
        *p = 0;
        gf_text_smallleft(0, HELP_BODY_LEFT, 60 + row * 16, text);
        gf_text_smallleft(0, HELP_BODY_RIGHT, 60 + row * 16, p + 1);
        *p = '\t';
    }
}

/* 00425f60 */
void opthelp_action(void)
{
    int i;
    char key[12];
    if (keys.escape_key || options_click() || options_up() || options_down() ||
        options_left() || options_right()) {
        opthelp_finit();
        return;
    }
    start_frame();
    gf_text_bigcen(0, 31, gf_text_find("HELP_TOP"));
    for (i = 1; i <= HELP_VISIBLE_LINES; ++i) {
        sprintf(key, "HELP_%2.2d", i);
        help_item(i - 1, key);
    }
    gf_text_smallcen(0, 354, gf_text_find("HELP_BOT"));
    draw_pointer(mouse.pointer_x, mouse.pointer_y);
    end_frame();
    finish_frame();
}
