/* Abort confirmation menu. PC-only names are provisional. */
#include "menu.h"
#include "mdkmem.h"
#include "3d_snd2.h"







extern int suppress_abort;








static int selection;
static unsigned char *abort_palette = 0;

static void draw_abort_item(int item, char *key)
{
    char *text = resource_find(key);
    int y = item * 36 + 175;

    if (item == -1)
        gf_text_bigcen(item == selection ? 1 : 0, y, text);
    else
        draw_menu_text(item == selection ? 1 : 0, y, text);
}
/* UNRESOLVED: unplaced _abort_palette, CONST pool */
void abort_init(void)
{
    if (suppress_abort && !game_state)
        return;

    selection = 0;
    menu_mode = 9;
    SOUND_Pause();
    update_clock();
    clearVideo();

    abort_palette = MemAllocMsg(256 * 3, "sl", SOURCE, __LINE__);
    read_palette(abort_palette);
    write_palette(0, 64, menu_palette);
}
/* UNRESOLVED: unplaced _abort_palette, CONST pool */
static void abort_restore(int restore)
{
    if (abort_palette) {
        if (restore) write_palette(0, 256, abort_palette);
        mem_free(abort_palette, SOURCE, __LINE__);
        abort_palette = 0;
    }
}

extern void mode8_uninit(void);

/* UNRESOLVED: needs abort_restore_ */
static void abort_cancel(void)
{
    menu_mode = 0;
    SOUND_Resume();
    abort_restore(1);
    if (game_state == 0) {
        end_options();
        init_options(0);
    } else if (game_state == 3) {
        resume_game();
    }
}
/* UNRESOLVED: needs abort_restore_ */
static void abort_confirm(void)
{
    SOUND_Silence();
    abort_restore(0);
    menu_mode = 0;
    if (!game_state) {
        end_options();
        quit_game = 1;
    } else {
        start_frame();
        end_frame();
        if (game_state == 1) intro_finit();
        if (game_state == 2) FALL3D_UnInit();
        if (game_state == 3) traversal_finit();
        if (game_state == 5) STREAM_finit();
        if (game_state == 6) stats_finit();
        if (game_state == 8) mode8_uninit();
        init_options(0);
        start_frame();
    }
}

extern void set_stereo_eye(int);

extern int keys[], stereo;
enum { KEY_BACK = 8, KEY_NO = 17, KEY_YES = 23 };
/* UNRESOLVED: unplaced CONST pool */
void abort_control(void)
{
    int i;

    if (up_pressed()) {
        if (--selection < 0) selection = 1;
    }
    if (down_pressed()) {
        if (++selection >= 2) selection = 0;
    }
    if (mouse_dx || mouse_dy || mouse_button) {
        if (pointer_x > 590) pointer_x = 590;
        if (pointer_y > 350) pointer_y = 350;
        i = (pointer_y - 149) / 36;
        if (i >= 0 && i < 2) selection = i;
    }
    if (accept_pressed()) {
        if (selection == 0) { abort_confirm(); return; }
        if (selection == 1) { abort_cancel(); return; }
    }
    if (keys[KEY_YES]) {
        abort_confirm();
        return;
    }
    if (keys[KEY_NO] || keys[KEY_BACK]) {
        abort_cancel();
        return;
    }

    for (i = 0; i < 2; i++) {
        if (stereo) {
            if (i == 0) set_stereo_eye(-1);
            else set_stereo_eye(1);
        } else if (i == 1)
            break;
        start_frame();
        draw_abort_item(-1, "ABORT1");
        draw_abort_item(0, "ABORT2");
        draw_abort_item(1, "ABORT3");
        draw_pointer(pointer_x, pointer_y);
    }
    end_frame();
    finish_frame();
}
