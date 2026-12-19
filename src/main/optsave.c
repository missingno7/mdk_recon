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
static int editing_name, name_pos, old_menu, selected;
static int save_pending, ask_first, simple_save;

void captureThumbnail(Thumbnail *);
int SAVE_RecordGame(char *, Thumbnail *, int);
void wait_for_load(void);
void gfx_fadeout(int steps);
#include "keys.h"
#include "mouse.h"
#include "alien_views.h"

extern char save_name[9];

static void draw_save_item(int item, char *key)
{
    char *text = gf_text_find(key);

    options_text_bigcen(item == selected ? 1 : 0, item * 36 + 175, text);
}

void optsave_init(int simple)
{
    if (!simple && (GAME_STATE.game_state != 3 || GAME_STATE.menu_mode || damp_loc.cutscene || damp_loc.level_ending))
        return;

    if (!simple) {
        int i, strike;
        arena_struct *arena;
        alien_data *alien;

        wait_for_load();
        strike = find_named_enemy("X_STRIKE");
        for (i = 0; i < 2; ++i) {
            if (i == 0)
                arena = damp_loc.player_arena;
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
    GAME_STATE.menu_mode = 8;
    GAME_STATE.pause_enabled = 0;
    if (simple)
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
        if (mouse.mouse_dx || mouse.mouse_dy || mouse.keys) {
            if (mouse.pointer_x > 590) mouse.pointer_x = 590;
            if (mouse.pointer_y > 350) mouse.pointer_y = 350;
            i = (mouse.pointer_y - 149) / 36;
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
        draw_save_item(-1, "SV_ASK");
        draw_save_item(0, "ABORT2");
        draw_save_item(1, "ABORT3");
    } else {
        if (keys.left1 && name_pos > 0) --name_pos;
        if (keys.right1 && name_pos < strlen(save_name)) ++name_pos;
        key = read_key();
        ch = key_character(key);
        /* Backspace, Delete, Home and End use the raw key code. */
        if (key == 14 && name_pos > 0) {
            DELETE_CHAR(save_name + name_pos - 1);
            --name_pos;
        }
        if (key == 111 && save_name[name_pos])
            DELETE_CHAR(save_name + name_pos);
        if (key == 102) name_pos = 0;
        if (key == 107) name_pos = strlen(save_name);
        if (isalpha(ch) || isdigit(ch) || (ch && strchr("_$", ch))) {
            if (name_pos < 8) {
                if (!save_name[name_pos])
                    save_name[name_pos + 1] = 0;
                save_name[name_pos++] = ch;
            }
        }
        if (keys.enter1 && name_pos > 0 && write_save(save_name)) {
            optsave_finit();
            return;
        }

        start_frame();
        gf_text_bigcen(0, 31, gf_text_find("SV_TITLE"));
        x = 188;
        y = 200;
        for (i = 0, p = save_name; *p; ++i, ++p) {
            letter[0] = *p;
            letter[1] = 0;
            width = gf_text_bigwidth(letter);
            gf_text_bigleft(0, x + i * 28 + 14 - width / 2, y, letter);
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
