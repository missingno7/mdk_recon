#include <string.h>
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include "mdkmem.h"
#include "menu.h"
static int last_save;
static unsigned repeat_at;
#include "video.h"
#include "mdkfile.h"
#include "savegame.h"
#include "3d_snd2.h"
#include "state.h"
#include "keys.h"
#include "mouse.h"
#include "fields.h"

#include "game.h"

#pragma pack(1)
struct PreviewSize { int width, height; };
typedef char SaveName[9];
#pragma pack()
int save_row = 0, save_top = 0, save_count = 0;
SaveName *save_names = NULL;
int save_status = 0;

static struct PreviewSize preview_sizes[SAVE_PREVIEW_LEVELS];
static struct { int level, health, deaths, state; } saved;
static int save_mouse_active; /* Preview health and deaths go unused. */
unsigned char *save_luts = NULL;
int bad_save = 0;
typedef unsigned char *PreviewImage;
PreviewImage previews[SAVE_PREVIEW_LEVELS] = { NULL };
int repeat_key = 0;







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
    /* FIELD names the same storage as GAME_STATE through a separate object symbol. */
    if (FIELD(game_state))
        SOUND_Pause();
    FIELD(menu_mode) = SubModeLoad;
    SavePath("*.SAV", pattern);
    save_count = 0;
    if (!_dos_findfirst(pattern, 0, &info)) { /* Watcom DOS directory API. */
        do {
            ++save_count;
        } while (!_dos_findnext(&info));
    }
    _dos_findclose(&info);
    if (!save_count) /* Preserve the early exit before resetting the preview and palettes. */
        return;
/* Keep allocation diagnostics at 99 and 117 and release diagnostics at 158, 167 and 174. */





























    save_names = MemAllocMsg(save_count * sizeof(SaveName), "fl", SOURCE, __LINE__);
    memset(save_names, 0, save_count * sizeof(SaveName));
    result = _dos_findfirst(pattern, 0, &info);
    i = 0;
    while (!result && i < save_count) {
        for (len = 0; len < 8; ++len) {
            if (!info.name[len]) break;
            if (info.name[len] == ' ' || info.name[len] == '.') break;
        }
        /* An empty base name terminates the original enumeration. */
        if (!len) break;
        memcpy(save_names[i], info.name, len);
        ++i;
        result = _dos_findnext(&info);
    }
    _dos_findclose(&info);
    save_count = i;

    save_luts = MemAllocMsg((SAVE_PREVIEW_LEVELS + 1) * SAVE_PALETTE_BYTES, "lut", SOURCE, __LINE__);
    read_palette(save_luts);
    if (save_count > 0) {
        qsort(save_names, save_count, sizeof(SaveName), compare_saves);
        for (level = 0; level < SAVE_PREVIEW_LEVELS; ++level) {
            sprintf(filename, "MISC\\LOAD_%d.LBB", level_order[level]);
            read_bin_lbm_cd(filename, &preview_sizes[level].width,
                            &preview_sizes[level].height, &previews[level],
                            save_luts + ((level + 1) * SAVE_PALETTE_BYTES));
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
    for (i = 0; i < SAVE_PREVIEW_LEVELS; ++i) {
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
        if (GAME_STATE.game_state) {
            SOUND_Resume();
            if (GAME_STATE.game_state == 3)
                traversal_resume();
        } else {
            options_init(0);
        }
    }
    GAME_STATE.menu_mode = SubModeNone;
}

/* 0042908c */
int key_repeat(int key, int pressed)
{
    int fire;
    if (pressed) {
        if (key != repeat_key || GAME_STATE.blink_counter + PAGE_REPEAT_GUARD < repeat_at)
            repeat_at = 0;
        fire = GAME_STATE.blink_counter > repeat_at;
        if (fire)
            repeat_at = GAME_STATE.blink_counter + PAGE_REPEAT_TICKS;
        repeat_key = key;
    } else {
        if (key == repeat_key)
            repeat_at = 0;
        fire = 0;
    }
    return fire;
}

extern Thumbnail save_preview;

int key_character(int);

void draw_picture(int, int, int, int, unsigned char *);

void save_heading(int, char *);
int SAVE_LoadSavedGame(char *name);

void optload_action(void)
{
    char path[256], name[32];
    int i, ch;

    if (options_up() && --save_row < 0)
        save_row = 0;
    if (options_down() && save_count > 0 && ++save_row >= save_count)
        save_row = save_count - 1;
    if (keys.home) save_row = 0;
    if (keys.end && save_count > 0) save_row = save_count - 1;
    if (key_repeat(PAGE_UP_REPEAT, keys.pageup)) {
        save_row -= SAVE_LIST_ROWS;
        if (save_row < 0) save_row = 0;
    }
    if (key_repeat(PAGE_DOWN_REPEAT, keys.pagedown) && save_count > 0) {
        save_row += SAVE_LIST_ROWS;
        if (save_row >= save_count) {
            save_row = save_count - 1;
        }
    }

    ch = key_character(read_key());
    if (isalpha(ch) || isdigit(ch) || (ch && strchr("_$", ch))) { /* key_character cannot produce '$'. */
        for (save_row = 0; save_row < save_count-1; save_row++)
            if (ch <= save_names[save_row][0]) /* High bytes depend on plain-char signedness. */
                break;
    }

    if (mouse.mouse_dx || mouse.mouse_dy || mouse.buttons) {
        if (mouse.pointer_x > 590) mouse.pointer_x = 590;
        if (mouse.pointer_y > 350) mouse.pointer_y = 350;
        save_mouse_active = 1;
        if (save_count > 0 && mouse.pointer_y >= SAVE_LIST_TOP && mouse.pointer_y < SAVE_LIST_TOP + SAVE_LIST_ROWS * SAVE_LIST_ROW_HEIGHT) {
            save_row = save_top + (mouse.pointer_y - SAVE_LIST_TOP)/SAVE_LIST_ROW_HEIGHT;
            if (save_row >= save_count) save_row = save_count - 1;
        }
    }
    if (save_mouse_active && save_count > 0) {
        if (save_row > 0 && mouse.pointer_y < SAVE_LIST_TOP) --save_row;
        else if (save_row < save_count-1 && mouse.pointer_y >= 311) ++save_row;
    }

    if (options_click()) {
        save_mouse_active = 0;
        if (!save_count || bad_save) {
            optload_finit(1);
            return;
        }
        if (GAME_STATE.game_state == ModeIntro) intro_finit(); /* The retail path omits ModeFinish. */
        if (GAME_STATE.game_state == ModeFreefall) FALL3D_UnInit();
        if (GAME_STATE.game_state == ModeTraversal) traversal_finit();
        if (GAME_STATE.game_state == ModeStream) STREAM_finit();
        if (GAME_STATE.game_state == ModeStats) stats_finit();
        start_frame();
        sprintf(name, "%s.SAV", save_names[save_row]);
        SavePath(name, path);
        optload_finit(0);
        if (!SAVE_LoadSavedGame(path)) {
            options_init(0);
            return;
        }
        GAME_STATE.menu_mode = SubModeNone;
        return;
    }
    if (keys.escape_key) {
        optload_finit(1);
        return;
    }

    if (save_top + SAVE_LIST_ROWS <= save_row) save_top = save_row - (SAVE_LIST_ROWS - 1);
    if (save_row < save_top) save_top = save_row;
    if (save_row != last_save) {
        sprintf(name, "%s.SAV", save_names[save_row]);
        SavePath(name, path);
        save_status = previewSave(path, &save_preview, &saved.level, &saved.health,
                                 &saved.deaths, &saved.state);
        bad_save = !save_status; /* Cache a failed preview for this list entry. */
        last_save = save_row;
        if (save_status) {
            if (saved.state >= SAVE_STATE_FULL)
                setPalette(save_preview.palette);
            else
                setPalette(save_luts + (saved.level+1)*SAVE_PALETTE_BYTES); /* Trust the level index. */
        }
    }

    start_frame();
    if (bad_save)
        gf_text_smallleft(0, 10, 354, gf_text_find("SVBAD"));
    else if (saved.state < SAVE_STATE_FULL) {
        if (previews[saved.level])
            draw_picture(450 - (preview_sizes[saved.level].width >> 1), 103,
                         preview_sizes[saved.level].width, preview_sizes[saved.level].height, previews[saved.level]);
    } else {
        draw_picture(418, 103, sizeof(save_preview.image[0]), sizeof(save_preview.image) / sizeof(save_preview.image[0]), save_preview.image[0]);
    }

    if (!save_count) {
        save_heading(100, gf_text_find("SVOPT3"));
    } else {
        save_heading(31, gf_text_find("SVOPT1"));
        for (i = 0; i < SAVE_LIST_ROWS; ++i) {
            int selected;
            if (save_top + i >= save_count)
                break;
            if (save_top + i == save_row)
                selected = 1;
            else
                selected = 0;
            gf_text_smallleft(selected, 98, SAVE_LIST_TOP + i*SAVE_LIST_ROW_HEIGHT, save_names[save_top+i]);
        }
    }
    draw_pointer(mouse.pointer_x, mouse.pointer_y);
    end_frame();
    finish_frame();
}
