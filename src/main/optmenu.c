#include "menu.h"
#include "mdkmem.h"
#include "3d_snd2.h"
extern int menu_row, lock_controls;
extern byte *saved_palette;




















void write_config(void);

void open_sound(void);





void open_d3d(void);

/* Preserve the source line number of the diagnostic below. */































/* UNRESOLVED: unplaced CONST pool */
void open_options(void)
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

/* UNRESOLVED: unplaced CONST pool */
void close_options(void)
{
    menu_mode = 0;
    if (config_changed) {
        write_config();
        config_changed = 0;
    }
    if (game_state) {
        SOUND_Resume();
        if (game_state == 3)
            resume_game();
    }
    clearVideo();
    if (saved_palette) {
        write_palette(0, 256, saved_palette);









        mem_free(saved_palette, SOURCE, __LINE__);
        saved_palette = 0;
    }
}

/* 00429838 */
void option_row(int row, char *key)
{
    char *text = resource_find(key);
    draw_menu_text(row == menu_row, 31 + 36 * row, text);
}

/* UNRESOLVED: unplaced CONST pool */
void options_menu(void)
{
    int row;
    if (sound_only) {
        open_sound();
        return;
    }
    if (up_pressed()) {
        if (--menu_row < 0) menu_row = 9;
        if (lock_controls && menu_row == 4) menu_row = 1;
    }
    if (down_pressed()) {
        if (++menu_row >= 10) menu_row = 0;
        if (lock_controls && menu_row == 2) menu_row = 5;
    }
    if (mouse_dx || mouse_dy || mouse_button) {
        if (pointer_x > 590) pointer_x = 590;
        if (pointer_y > 350) pointer_y = 350;
        row = (pointer_y - 5) / 36;
        if (row >= 0 && row < 10 && (!lock_controls || row < 2 || row > 4))
            menu_row = row;
    }
    if (escape_key) {
        close_options();
        return;
    }
    if (left_pressed()) {
        switch (menu_row) {
        case 0: open_help(); return;
        case 1: open_sound(); return;
        case 2: if (!lock_controls) open_joystick(); return;
        case 3: if (!lock_controls) open_mouse(); return;
        case 4: if (!lock_controls) open_keyboard(); return;
        case 5: open_performance(); return;
        case 6:
            if (--skill < 0) skill = 2;
            config_changed = 1;
            break;
        case 7: open_display(); return;
        case 8: open_d3d(); return;
        }
    }
    if (right_pressed()) {
        switch (menu_row) {
        case 0: open_help(); return;
        case 1: open_sound(); return;
        case 2: if (!lock_controls) open_joystick(); return;
        case 3: if (!lock_controls) open_mouse(); return;
        case 4: if (!lock_controls) open_keyboard(); return;
        case 5: open_performance(); return;
        case 6:
            if (++skill >= 3) skill = 0;
            config_changed = 1;
            break;
        case 7: open_display(); return;
        case 8: open_d3d(); return;
        }
    }
    if (accept_pressed()) {
        switch (menu_row) {
        case 0: open_help(); return;
        case 1: open_sound(); return;
        case 2: if (!lock_controls) open_joystick(); return;
        case 3: if (!lock_controls) open_mouse(); return;
        case 4: if (!lock_controls) open_keyboard(); return;
        case 5: open_performance(); return;
        case 6:
            if (++skill >= 3) skill = 0;
            config_changed = 1;
            break;
        case 7: open_display(); return;
        case 8: open_d3d(); return;
        case 9: close_options(); return;
        }
    }
    start_frame();
    option_row(0, "OM_HELP");
    option_row(1, "OM_SOUND");
    if (!lock_controls) {
        option_row(2, "OM_JOY");
        option_row(3, "OM_MOUSE");
        option_row(4, "OM_KEY");
    }
    option_row(5, "OM_PERF");
    option_row(6, skill == 0 ? "OM_SK_0" : skill == 1 ? "OM_SK_1" : "OM_SK_2");
    option_row(7, "OM_DISPL");
    draw_menu_text(menu_row == 8, 319, "Direct3D");
    option_row(9, "OM_QUIT");
    draw_pointer(pointer_x, pointer_y);
    end_frame();
    finish_frame();
}
