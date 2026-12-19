#include "menu.h"
#include "video.h"
#include "mdkmem.h"
#include "3d_snd2.h"
#include "mouse.h"

/* The mouse column follows the main menu selection in all three retail builds.
   Its placement here is inferred. Only optmouse.c uses the column. */
static int menu_row;
int mouse_column;

byte *saved_palette = 0;
/* The retail menu supplies the literal Direct3D label. The native menu uses Video for its renderer. */
#ifdef MDK_NATIVE
#define VIDEO_LABEL "Video"
#else
#define VIDEO_LABEL "Direct3D"
#endif







void write_config(void);









/* Keep the allocation and release diagnostics at lines 77 and 107. */
































void optmenu_init(void)
{
    if (GAME_STATE.game_state)
        SOUND_Pause();
    GAME_STATE.menu_mode = 11;
    menu_row = OPTIONS_ROW_RETURN;
    clearVideo();
    if (!saved_palette)
        saved_palette = MemAllocMsg(768, "svlut", SOURCE, __LINE__);
    read_palette(saved_palette);
    write_palette(0, 256, menu_palette);
}


void optmenu_finit(void)
{
    GAME_STATE.menu_mode = 0;
    if (config.modified) {
        write_config();
        config.modified = 0;
    }
    if (GAME_STATE.game_state) {
        SOUND_Resume();
        if (GAME_STATE.game_state == 3)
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
    if (GAME_STATE.sound_only) {
        optsound_init();
        return;
    }
    if (options_up()) {
        if (--menu_row < 0) menu_row = OPTIONS_ROW_RETURN;
        if (GAME_STATE.lock_controls && menu_row == OPTIONS_ROW_KEYBOARD) menu_row = OPTIONS_ROW_SOUND;
    }
    if (options_down()) {
        if (++menu_row >= OPTIONS_ROW_COUNT) menu_row = OPTIONS_ROW_HELP;
        if (GAME_STATE.lock_controls && menu_row == OPTIONS_ROW_JOYSTICK) menu_row = OPTIONS_ROW_PERF;
    }
    if (mouse.mouse_dx || mouse.mouse_dy || mouse.buttons) {
        if (mouse.pointer_x > 590) mouse.pointer_x = 590;
        if (mouse.pointer_y > 350) mouse.pointer_y = 350;
        row = (mouse.pointer_y - 5) / 36;
        if (row >= 0 && row < 10 && (!GAME_STATE.lock_controls || row < 2 || row > 4))
            menu_row = row;
    }
    if (FIELD(escape_key)) {
        optmenu_finit();
        return;
    }
    if (options_left()) { /* Left, right and click have separate switches. Skill and the last row differ. */
        switch (menu_row) {
        case OPTIONS_ROW_HELP: opthelp_init(); return;
        case OPTIONS_ROW_SOUND: optsound_init(); return;
        case OPTIONS_ROW_JOYSTICK: if (!GAME_STATE.lock_controls) open_joystick(); return;
        case OPTIONS_ROW_MOUSE: if (!GAME_STATE.lock_controls) open_mouse(); return;
        case OPTIONS_ROW_KEYBOARD: if (!GAME_STATE.lock_controls) open_keyboard(); return;
        case OPTIONS_ROW_PERF: optperf_init(); return;
        case OPTIONS_ROW_SKILL:
            if (--config.skill < 0) config.skill = 2;
            config.modified = 1;
            break;
        case OPTIONS_ROW_DISPLAY: optdispl_init(); return;
        case OPTIONS_ROW_D3D: open_d3d(); return;
        }
    }
    if (options_right()) {
        switch (menu_row) {
        case OPTIONS_ROW_HELP: opthelp_init(); return;
        case OPTIONS_ROW_SOUND: optsound_init(); return;
        case OPTIONS_ROW_JOYSTICK: if (!GAME_STATE.lock_controls) open_joystick(); return;
        case OPTIONS_ROW_MOUSE: if (!GAME_STATE.lock_controls) open_mouse(); return;
        case OPTIONS_ROW_KEYBOARD: if (!GAME_STATE.lock_controls) open_keyboard(); return;
        case OPTIONS_ROW_PERF: optperf_init(); return;
        case OPTIONS_ROW_SKILL:
            if (++config.skill >= SKILL_LEVELS) config.skill = 0;
            config.modified = 1;
            break;
        case OPTIONS_ROW_DISPLAY: optdispl_init(); return;
        case OPTIONS_ROW_D3D: open_d3d(); return;
        }
    }
    if (options_click()) {
        switch (menu_row) {
        case OPTIONS_ROW_HELP: opthelp_init(); return;
        case OPTIONS_ROW_SOUND: optsound_init(); return;
        case OPTIONS_ROW_JOYSTICK: if (!GAME_STATE.lock_controls) open_joystick(); return;
        case OPTIONS_ROW_MOUSE: if (!GAME_STATE.lock_controls) open_mouse(); return;
        case OPTIONS_ROW_KEYBOARD: if (!GAME_STATE.lock_controls) open_keyboard(); return;
        case OPTIONS_ROW_PERF: optperf_init(); return;
        case OPTIONS_ROW_SKILL:
            if (++config.skill >= SKILL_LEVELS) config.skill = 0;
            config.modified = 1;
            break;
        case OPTIONS_ROW_DISPLAY: optdispl_init(); return;
        case OPTIONS_ROW_D3D: open_d3d(); return;
        case OPTIONS_ROW_RETURN: optmenu_finit(); return;
        }
    }
    start_frame();
    optmenu_item(OPTIONS_ROW_HELP, "OM_HELP");
    optmenu_item(OPTIONS_ROW_SOUND, "OM_SOUND");
    if (!GAME_STATE.lock_controls) {
        optmenu_item(OPTIONS_ROW_JOYSTICK, "OM_JOY");
        optmenu_item(OPTIONS_ROW_MOUSE, "OM_MOUSE");
        optmenu_item(OPTIONS_ROW_KEYBOARD, "OM_KEY");
    }
    optmenu_item(OPTIONS_ROW_PERF, "OM_PERF");
    optmenu_item(OPTIONS_ROW_SKILL, config.skill == 0 ? "OM_SK_0" : config.skill == 1 ? "OM_SK_1" : "OM_SK_2");
    optmenu_item(OPTIONS_ROW_DISPLAY, "OM_DISPL");
    options_text_bigcen(menu_row == OPTIONS_ROW_D3D, 31 + 36 * 8, VIDEO_LABEL);
    optmenu_item(OPTIONS_ROW_RETURN, "OM_QUIT");
    draw_pointer(mouse.pointer_x, mouse.pointer_y);
    end_frame();
    finish_frame();
}
