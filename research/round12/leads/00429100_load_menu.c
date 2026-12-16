#include <string.h>
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include "mdkmem.h"
#include "menu.h"
#include "video.h"
#include "mdkfile.h"
#include "savegame.h"
#include "3d_snd2.h"









#pragma pack(1)
struct PreviewSize { int width, height; };
typedef char SaveName[9];
#pragma pack()
extern int save_count, save_row, save_status, bad_save, save_mouse_active, last_save;
extern SaveName *save_names;
extern unsigned char *save_luts, *previews[6];

extern struct PreviewSize preview_sizes[6];
extern unsigned repeat_at;
extern int repeat_key;












/* 00428cf0 */
int compare_saves(const void *a, const void *b)
{
    return stricmp(a, b);
}

/* 00428cfc */
void open_load(void)
{
    struct find_t info;
    char pattern[256], filename[256];
    int i, len, result, level;

    if (game_state)
        SOUND_Pause();
    menu_mode = 1;
    SavePath("*.SAV", pattern);
    save_count = 0;
    if (!_dos_findfirst(pattern, 0, &info)) {
        do {
            ++save_count;
        } while (!_dos_findnext(&info));
    }
    _dos_findclose(&info);
    if (!save_count)
        return;
/* Line gap retained for __LINE__ in this function. */





























    save_names = MemAllocMsg(save_count * sizeof(SaveName), "fl", SOURCE, __LINE__);
    memset(save_names, 0, save_count * sizeof(SaveName));
    result = _dos_findfirst(pattern, 0, &info);
    i = 0;
    while (!result && i < save_count) {
        for (len = 0; len < 8; ++len) {
            if (!info.name[len]) break;
            if (info.name[len] == ' ' || info.name[len] == '.') break;
        }

        if (!len) break;
        memcpy(save_names[i], info.name, len);
        ++i;
        result = _dos_findnext(&info);
    }
    _dos_findclose(&info);
    save_count = i;

    save_luts = MemAllocMsg(7 * 768, "lut", SOURCE, __LINE__);
    read_palette(save_luts);
    if (save_count > 0) {
        qsort(save_names, save_count, sizeof(SaveName), compare_saves);
        for (level = 0; level < 6; ++level) {
            sprintf(filename, "MISC\\LOAD_%d.LBB", level_order[level]);
            read_bin_lbm_cd(filename, &preview_sizes[level].width,
                            &preview_sizes[level].height, &previews[level],
                            save_luts + ((level + 1) * 768));
        }
    }
    save_status = 0;
    bad_save = 0;
    save_mouse_active = 0;
    last_save = -1;
    if (save_row >= save_count || save_row < 0)
        save_row = 0;
    clearVideo();
}

/* Preserve the source line number of the diagnostic below. */
















void optload_finit(int cancel)
{
    int i;
    if (save_names)
        mem_free(save_names, SOURCE, __LINE__);
    save_names = NULL;
    save_count = 0;
    clearVideo();
    for (i = 0; i < 6; ++i) {
        if (previews[i]) {



            mem_free(previews[i], SOURCE, __LINE__);
            previews[i] = NULL;
        }
    }
    if (save_luts) {
        setPalette(save_luts);

        mem_free(save_luts, SOURCE, __LINE__);
        save_luts = NULL;
    }
    save_status = 0;
    if (cancel) {
        if (game_state) {
            SOUND_Resume();
            if (game_state == 3)
                traversal_resume();
        } else {
            options_init(0);
        }
    }
    menu_mode = 0;
}

/* 0042908c */
int key_repeat(int key, int pressed)
{
    int fire;
    if (pressed) {
        if (key != repeat_key || blink_counter + 100 < repeat_at)
            repeat_at = 0;
        fire = blink_counter > repeat_at;
        if (fire)
            repeat_at = blink_counter + 7;
        repeat_key = key;
    } else {
        if (key == repeat_key)
            repeat_at = 0;
        fire = 0;
    }
    return fire;
}

extern int page_up, page_down, home_key, end_key, save_top;
extern int save_level, save_info1, save_info2, save_version;
extern Thumbnail save_preview;

int key_character(int);

void draw_picture(int, int, int, int, unsigned char *);

void save_heading(int, char *);
int SAVE_LoadSavedGame(char *name);

/* UNRESOLVED: selection and preview code still differ. */
void load_menu(void)
{
    char path[256], name[32];
    int i, ch;
    if (options_up() && -- save_row < 0)
            save_row = 0;
    if (options_down() && save_count > 0 && ++save_row >= save_count)
        save_row = save_count - 1;
    if (home_key) save_row = 0;
    if (end_key && save_count > 0) save_row = save_count - 1;
    if (key_repeat(1, page_up)) {
        save_row -= 13;
        if (save_row < 0) save_row = 0;
    }
    if (key_repeat(2, page_down) && save_count > 0) {
        save_row += 13;
        if (save_row >= save_count) {
            int last = save_count - 1;
            save_row = last;
        }
    }
    ch = key_character(read_key());
    if (isalpha(ch) || isdigit(ch) || (ch && strchr("_$", ch))) {
        for (save_row = 0; save_row < save_count-1; save_row++)
            if (ch <= save_names[save_row][0])
                break;
    }
    if (mouse_dx || mouse_dy || mouse_button) {
        if (pointer_x > 590) pointer_x = 590;
        if (pointer_y > 350) pointer_y = 350;
        save_mouse_active = 1;
        if (save_count > 0 && pointer_y >= 103 && pointer_y < 311) {
            int count;
            save_row = save_top + (pointer_y - 103)/16;
            count = save_count;
            if (save_row >= save_count)
                save_row = save_count-1;
        }
    }
    if (save_mouse_active && save_count > 0) {
        if (save_row > 0 && pointer_y < 103) --save_row;
        else if (save_row < save_count-1 && pointer_y >= 311) ++save_row;
    }
    if (options_click()) {
        save_mouse_active = 0;
        if (!save_count || bad_save) {
            optload_finit(1);
            return;
        }
        if (game_state == 1) intro_finit();
        if (game_state == 2) FALL3D_UnInit();
        if (game_state == 3) traversal_finit();
        if (game_state == 5) STREAM_finit();
        if (game_state == 6) stats_finit();
        start_frame();
        sprintf(name, "%s.SAV", save_names[save_row]);
        SavePath(name, path);
        optload_finit(0);
        if (!SAVE_LoadSavedGame(path)) options_init(0);
        else menu_mode = 0;
        return;
    }
    {
        int cancel = escape_key;
        if (escape_key) {
            optload_finit(1);
            return;
        }
    }
    if (save_top + 13 <= save_row) save_top = save_row - 12;
    if (save_row < save_top) save_top = save_row;
    if (save_row != last_save) {
        int index = save_row;
        i = index * sizeof(SaveName);
        sprintf(name, "%s.SAV", (char *) save_names + i);
        SavePath(name, path);
        save_status = previewSave(path, &save_preview, &save_level, &save_info1,
                                   &save_info2, &save_version);
        bad_save = !save_status;
        last_save = save_row;
        if (save_status) {
            if (save_version >= 1000)
                setPalette(save_preview.palette);
            else
                setPalette(save_luts + (save_level+1)*768);
        }
    }
    start_frame();
    if (bad_save)
        gf_text_smallleft(0, 10, 354, gf_text_find("SVBAD"));
    else if (save_version < 1000) {
        if (previews[save_level])
            draw_picture((double)(450 - (preview_sizes[save_level].width >> 1)), 103,
                         preview_sizes[save_level].width, preview_sizes[save_level].height, previews[save_level]);
    } else {
        draw_picture(418, 103, 64, 45, save_preview.image[0]);
    }
    if (!save_count) {
        save_heading(100, gf_text_find("SVOPT3"));
    } else {
        save_heading(31, gf_text_find("SVOPT1"));
        for (i = 0; i < 13; ++i) {
            int selected;
            int top = save_top;
            if (top + i >= save_count)
                break;
            if (save_top + i == save_row)
                selected = 1;
            else
                selected = 0;
            gf_text_smallleft(selected, 98, 103 + i*16, save_names[save_top+i]);
        }
    }
    draw_pointer(pointer_x, pointer_y);
    end_frame();
    finish_frame();
}
