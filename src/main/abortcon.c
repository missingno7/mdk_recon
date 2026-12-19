/* Abort confirmation menu. PC-only names are provisional. */
#include "menu.h"
#include "video.h"
#include "mdkmem.h"
#include "3d_snd2.h"
#include "mouse.h"
#include "state.h"
#include "game.h"












static int selection;
static unsigned char *abort_palette = 0;

static void options_item(int item, char *key)
{
    char *text = gf_text_find(key);
    int y = item * 36 + 175;

    if (item == -1)
        gf_text_bigcen(item == selection ? 1 : 0, y, text);
    else
        options_text_bigcen(item == selection ? 1 : 0, y, text);
}

void abortconfirm_init(void)
{
    if (GAME_STATE.suppress_abort && !GAME_STATE.game_state)
        return;

    selection = 0;
    GAME_STATE.menu_mode = SubModeAbort;
    SOUND_Pause();
    mouse_key_read();
    clearVideo();

    abort_palette = MemAllocMsg(256 * 3, "sl", SOURCE, __LINE__);
    read_palette(abort_palette);
    write_palette(0, 64, menu_palette);
}

static void abortconfirm_resetpalette(int restore)
{
    if (abort_palette) {
        if (restore) write_palette(0, 256, abort_palette);
        mem_free(abort_palette, SOURCE, __LINE__);
        abort_palette = 0;
    }
}

extern void finish_finit(void);

/* Options restores its still picture. Traversal releases the saved palette before resuming. */
static void abortconfirm_no(void)
{
    GAME_STATE.menu_mode = SubModeNone;
    SOUND_Resume();
    abortconfirm_resetpalette(1);
    if (GAME_STATE.game_state == 0) {
        options_finit();
        options_init(0);
    } else if (GAME_STATE.game_state == 3) {
        traversal_resume();
    }
}

static void abortconfirm_yes(void)
{
    SOUND_Silence();
    abortconfirm_resetpalette(0);
    GAME_STATE.menu_mode = SubModeNone;
    if (!GAME_STATE.game_state) {
        options_finit();
        GAME_STATE.quit_game = 1;
    } else {
        start_frame();
        end_frame();
        if (GAME_STATE.game_state == 1) intro_finit();
        if (GAME_STATE.game_state == 2) FALL3D_UnInit();
        if (GAME_STATE.game_state == 3) traversal_finit();
        if (GAME_STATE.game_state == 5) STREAM_finit();
        if (GAME_STATE.game_state == 6) stats_finit();
        if (GAME_STATE.game_state == 8) finish_finit();
        options_init(0);
        start_frame();
    }
}

extern void set_stereo_eye(int);

#include "keys.h"


void abortconfirm_action(void)
{
    int i;

    if (options_up()) {
        if (--selection < 0) selection = 1;
    }
    if (options_down()) {
        if (++selection >= 2) selection = 0;
    }
    if (mouse.mouse_dx || mouse.mouse_dy || mouse.buttons) {
        if (mouse.pointer_x > 590) mouse.pointer_x = 590;
        if (mouse.pointer_y > 350) mouse.pointer_y = 350;
        i = (mouse.pointer_y - 149) / 36;
        if (i >= 0 && i < 2) selection = i;
    }
    if (options_click()) {
        if (selection == 0) { abortconfirm_yes(); return; }
        if (selection == 1) { abortconfirm_no(); return; }
    }
    if (keys.values[KEY_YES]) {
        abortconfirm_yes();
        return;
    }
    if (keys.values[KEY_NO] || keys.values[KEY_ESCAPE]) {
        abortconfirm_no();
        return;
    }

    for (i = 0; i < 2; i++) {
        if (GAME_STATE.stereo) {
            if (i == 0) set_stereo_eye(-1);
            else set_stereo_eye(1);
        } else if (i == 1)
            break;
        start_frame();
        options_item(-1, "ABORT1");
        options_item(0, "ABORT2");
        options_item(1, "ABORT3");
        draw_pointer(mouse.pointer_x, mouse.pointer_y);
    }
    end_frame();
    finish_frame();
}
