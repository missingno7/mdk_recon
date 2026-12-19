/* Inferred path: main/optsave.c. */
#include <string.h>
#include <ctype.h>
#include "gf_text.h"
#include "video.h"
#include "mdkfile.h"
#include "savegame.h"
#include "3d_snd2.h"
#include "traverse.h"
#include "world.h"
#include "state.h"

extern Thumbnail save_preview;
/* ask_first and simple_save receive the same input. selected is the confirmation row and old_menu is the
 * return mode. */
static int editing_name, name_pos, old_menu, selected;
static int save_pending, ask_first, simple_save;

void captureThumbnail(Thumbnail *);
int SAVE_RecordGame(char *, Thumbnail *, int);
void wait_for_load(void);
void gfx_fadeout(int steps);
#include "keys.h"
#include "mouse.h"
#include "alien_views.h"

#define SAVE_QUESTION_HIT_TOP 149
#define SAVE_QUESTION_BASELINE 175
#define SAVE_QUESTION_ROW_HEIGHT 36
#define SAVE_CURSOR_PITCH 28
#define SAVE_EDITOR_Y 200
#define SC_END 107
#define SC_HOME 102
#define SC_DELETE 111
#define SC_BACKSPACE 14
#define SAVE_NAME_LENGTH 8
#define SAVE_EDITOR_X 188

extern char save_name[9];

static void draw_save_item(int item, char *key)
{
    char *text = gf_text_find(key);

    options_text_bigcen(item == selected, item * SAVE_QUESTION_ROW_HEIGHT + SAVE_QUESTION_BASELINE, text);
}

void optsave_init(int simple)
{
    if (!simple && (GAME_STATE.game_state != 3 || GAME_STATE.menu_mode || damp_loc.muse_action || damp_loc.level_ending))
        return;

    if (!simple) {
        int i, strike;
        arena_struct *arena;
        alien_data *alien;

        wait_for_load();
        /* Wait for loading before checking the two active arenas for strike aircraft that prevent
         * saving. */
        strike = find_named_enemy("X_STRIKE");
        for (i = 0; i < 2; ++i) {
            if (i == 0)
                arena = damp_loc.arena;
            else {
                if (!damp_loc.arenashow || damp_loc.mat_loading)
                    break;
                arena = damp_loc.arenashow;
            }
            for (alien = arena->alive_alien; alien; alien = alien->next) {
                /* Only the low word at alien offset 4 is the type. */
                if ((unsigned short)alien->type == strike)
                    return;
            }
        }
    }

    ask_first = simple;
    simple_save = simple;
    save_pending = 0;
    if (GAME_STATE.game_state && !GAME_STATE.menu_mode)
        SOUND_Pause();
    old_menu = GAME_STATE.menu_mode;
    GAME_STATE.menu_mode = SubModeSave;
    GAME_STATE.pause_enabled = 0;
    if (simple)
        /* Between-level saves default to the displayed, one-based level number. */
        sprintf(save_name, "%d", GAME_STATE.level_index + 1);
    name_pos = strlen(save_name);
    mouse_key_read();
    captureThumbnail(&save_preview);
    clearVideo();
    write_palette(0, 256, menu_palette);
    editing_name = !simple;
    selected = 0;
}

static void optsave_finit(void)
{
    if (ask_first)
        gfx_fadeout(30);
    clearVideo();
    GAME_STATE.menu_mode = old_menu;
    GAME_STATE.pause_enabled = 1;
    clear_history();
    if (GAME_STATE.game_state && !GAME_STATE.menu_mode) {
        SOUND_Resume();
        if (GAME_STATE.game_state == 3)
            traversal_resume();
    }
}

static int write_save(char *name)
{
    char path[256];
    SavePath(name, path);
    strcat(path, ".SAV");
    return SAVE_RecordGame(path, &save_preview, simple_save);
}

/* Deleting a character slides the rest of the same string left by one. */
/* The native delete uses memmove because the PC delete copies overlapping source and destination with
 * strcpy. */
#ifdef MDK_NATIVE
#define DELETE_CHAR(p) memmove((p), (p) + 1, strlen(p))
#else
#define DELETE_CHAR(p) strcpy((p), (p) + 1)
#endif

void optsave_action(void)
{
    int i, key, ch, x, y, width;
    char letter[2], *p;

    if (keys.escape_key) {
        optsave_finit();
        return;
    }
    if (!editing_name) {
        if (options_up() && --selected < 0)
            selected = 1;
        if (options_down() && ++selected >= 2)
            selected = 0;
        if (mouse.mouse_dx || mouse.mouse_dy || mouse.buttons) {
            if (mouse.pointer_x > 590) mouse.pointer_x = 590;
            if (mouse.pointer_y > 350) mouse.pointer_y = 350;
            i = (mouse.pointer_y - SAVE_QUESTION_HIT_TOP) / SAVE_QUESTION_ROW_HEIGHT;
            if (i >= 0 && i < 2)
                selected = i;
        }
        if (options_click()) {
            if (selected == 0) {
                editing_name = 1;
                return;
            }
            if (selected == 1) {
                optsave_finit();
                return;
            }
        }
        start_frame();
        draw_save_item(-1, "SV_ASK"); /* The confirmation reuses ABORT2 and ABORT3 for its two answers. */
        draw_save_item(0, "ABORT2");
        draw_save_item(1, "ABORT3");
    } else {
        if (keys.left1 && name_pos > 0) --name_pos;
        if (keys.right1 && name_pos < strlen(save_name)) ++name_pos;
        key = read_key();
        ch = key_character(key);
        /* Backspace, Delete, Home and End use the raw key code. */
        if (key == SC_BACKSPACE && name_pos > 0) {
            DELETE_CHAR(save_name + name_pos - 1);
            --name_pos;
        }
        if (key == SC_DELETE && save_name[name_pos])
            DELETE_CHAR(save_name + name_pos);
        if (key == SC_HOME) name_pos = 0;
        if (key == 107) name_pos = strlen(save_name);
        if (isalpha(ch) || isdigit(ch) || (ch && strchr("_$", ch))) {
            if (name_pos < SAVE_NAME_LENGTH) {
                if (!save_name[name_pos])
                    save_name[name_pos + 1] = 0;
                save_name[name_pos++] = ch;
            }
        }
        /* The original requires a nonzero cursor position for Enter, and a failed write leaves the
         * editor open. */
        if (keys.enter1 && name_pos > 0 && write_save(save_name)) {
            optsave_finit();
            return;
        }

        start_frame();
        gf_text_bigcen(0, 31, gf_text_find("SV_TITLE"));
        x = SAVE_EDITOR_X;
        y = SAVE_EDITOR_Y;
        for (i = 0, p = save_name; *p; ++i, ++p) {
            letter[0] = *p;
            letter[1] = 0;
            width = gf_text_bigwidth(letter);
            gf_text_bigleft(0, x + i * SAVE_CURSOR_PITCH + 14 - width / 2, y, letter);
        }
        if (GAME_STATE.blink_counter & 8) {
            letter[0] = '_';
            letter[1] = 0;
            width = gf_text_bigwidth(letter);
            gf_text_bigleft(0, x + name_pos * 28 + 14 - width / 2,
                            y + 2, letter);
        }
    }
    draw_pointer(mouse.pointer_x, mouse.pointer_y);
    end_frame();
    finish_frame();
}
