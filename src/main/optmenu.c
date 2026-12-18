#include "menu.h"
#include "video.h"
#include "mdkmem.h"
#include "3d_snd2.h"
#include "mouse.h"

/* The mouse column follows the main menu selection in all three retail builds.
   Its placement here is inferred. Only optmouse.c uses the column. */
static int menu_row;
int mouse_column;
extern int lock_controls;
extern byte *saved_palette;













void write_config(void);









/* Preserve the source line number of the diagnostic below. */
































void optmenu_init(void)
{
    if (game_state)
        SOUND_Pause();
    menu_mode = 11;
    menu_row = 9;
    clearVideo();
    if (!saved_palette)
        saved_palette = MemAllocMsg(768, "svlut", SOURCE, __LINE__);
    read_palette(saved_palette);
    write_palette(0, 256, menu_palette);
}


void optmenu_finit(void)
{
    menu_mode = 0;
    if (config_changed) {
        write_config();
        config_changed = 0;
    }
    if (game_state) {
        SOUND_Resume();
        if (game_state == 3)
            traversal_resume();
    }
    clearVideo();
    if (saved_palette) {
        write_palette(0, 256, saved_palette);









        mem_free(saved_palette, SOURCE, __LINE__);
        saved_palette = 0;
    }
}

/* 00429838 */
void optmenu_item(int row, char *key)
{
    char *text = gf_text_find(key);
    options_text_bigcen(row == menu_row, 31 + 36 * row, text);
}


void optmenu_action(void)
{
    int row;
    if (sound_only) {
        optsound_init();
        return;
    }
    if (options_up()) {
        if (--menu_row < 0) menu_row = 9;
        if (lock_controls && menu_row == 4) menu_row = 1;
    }
    if (options_down()) {
        if (++menu_row >= 10) menu_row = 0;
        if (lock_controls && menu_row == 2) menu_row = 5;
    }
    if (mouse.mouse_dx || mouse.mouse_dy || mouse.keys) {
        if (mouse.pointer_x > 590) mouse.pointer_x = 590;
        if (mouse.pointer_y > 350) mouse.pointer_y = 350;
        row = (mouse.pointer_y - 5) / 36;
        if (row >= 0 && row < 10 && (!lock_controls || row < 2 || row > 4))
            menu_row = row;
    }
    if (escape_key) {
        optmenu_finit();
        return;
    }
    if (options_left()) {
        switch (menu_row) {
        case 0: opthelp_init(); return;
        case 1: optsound_init(); return;
        case 2: if (!lock_controls) open_joystick(); return;
        case 3: if (!lock_controls) open_mouse(); return;
        case 4: if (!lock_controls) open_keyboard(); return;
        case 5: optperf_init(); return;
        case 6:
            if (--skill < 0) skill = 2;
            config_changed = 1;
            break;
        case 7: optdispl_init(); return;
        case 8: open_d3d(); return;
        }
    }
    if (options_right()) {
        switch (menu_row) {
        case 0: opthelp_init(); return;
        case 1: optsound_init(); return;
        case 2: if (!lock_controls) open_joystick(); return;
        case 3: if (!lock_controls) open_mouse(); return;
        case 4: if (!lock_controls) open_keyboard(); return;
        case 5: optperf_init(); return;
        case 6:
            if (++skill >= 3) skill = 0;
            config_changed = 1;
            break;
        case 7: optdispl_init(); return;
        case 8: open_d3d(); return;
        }
    }
    if (options_click()) {
        switch (menu_row) {
        case 0: opthelp_init(); return;
        case 1: optsound_init(); return;
        case 2: if (!lock_controls) open_joystick(); return;
        case 3: if (!lock_controls) open_mouse(); return;
        case 4: if (!lock_controls) open_keyboard(); return;
        case 5: optperf_init(); return;
        case 6:
            if (++skill >= 3) skill = 0;
            config_changed = 1;
            break;
        case 7: optdispl_init(); return;
        case 8: open_d3d(); return;
        case 9: optmenu_finit(); return;
        }
    }
    start_frame();
    optmenu_item(0, "OM_HELP");
    optmenu_item(1, "OM_SOUND");
    if (!lock_controls) {
        optmenu_item(2, "OM_JOY");
        optmenu_item(3, "OM_MOUSE");
        optmenu_item(4, "OM_KEY");
    }
    optmenu_item(5, "OM_PERF");
    optmenu_item(6, skill == 0 ? "OM_SK_0" : skill == 1 ? "OM_SK_1" : "OM_SK_2");
    optmenu_item(7, "OM_DISPL");
    options_text_bigcen(menu_row == 8, 319, "Direct3D");
    optmenu_item(9, "OM_QUIT");
    draw_pointer(mouse.pointer_x, mouse.pointer_y);
    end_frame();
    finish_frame();
}
