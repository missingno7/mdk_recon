/* Inferred path: main/optsound.c. */
/* Options sound test and volume controls. */
#include "config.h"
#include "state.h"
#include "optsound.h"
#include "mouse.h"

static int sound_rows, sound_selection;
static ssam *sound_song, *sound_button;

void play_sound_song(void)
{
    SOUND_SpotEffectOne(sound_song, 0);
}

void stop_sound_song(void)
{
    SOUND_StopOne(sound_song);
}

void optsound_init(void)
{
    GAME_STATE.menu_mode = 2;
    options_stop_sound();
    sound_load_base0_cd("MISC\\MDKSOUND.SNI");
    sound_song = SOUND_Lookup("OPTSONG");
    sound_button = SOUND_Lookup("OPTBUTT");
    SOUND_SpotEffectOne(sound_song, 0);
    sound_rows = 3;
}

void optsound_finit(void)
{
    GAME_STATE.menu_mode = 11;
    SOUND_StopOne(sound_song);
    sound_unload_free_base0();
    if (!GAME_STATE.game_state)
        options_start_sound();
}

void sound_bar(int row, char *key, int volume)
{
    char *text = gf_text_find(key);
    int width, top, bottom, y = 87 + row * 46;

    options_text_bigleft(row == sound_selection, 4, y, text);
    top = y - 12;
    bottom = y - 1;
    width = volume * 280 / 100;
    gf_fillrect(4, 210, top, 210 + width, bottom);
    gf_text_smallleft(0, 498, y, gf_text_find("SND_100"));
    gf_text_smallleft(0, 175, y, gf_text_find("SND_0"));
}

void sound_item(int row, char *key, char *fallback)
{
    char *text;
    if (!fallback)
        text = gf_text_find(key);
    else
        text = lookup_or_default(key, fallback);
    options_text_bigcen(row == sound_selection, 87 + row * 46, text);
}

void optsound_action(void)
{
    int row;
    if (GAME_STATE.sound_only)
        GAME_STATE.sound_only = 0;
    if (options_up()) {
        SOUND_SpotEffectOne(sound_button, 1);
        if (--sound_selection < 0)
            sound_selection = sound_rows - 1;
    }
    if (options_down()) {
        SOUND_SpotEffectOne(sound_button, 1);
        if (++sound_selection >= sound_rows)
            sound_selection = 0;
    }
    if (mouse.mouse_dx || mouse.mouse_dy || mouse.keys) {
        if (mouse.pointer_x > 590) mouse.pointer_x = 590;
        if (mouse.pointer_y > 350) mouse.pointer_y = 350;
        row = (mouse.pointer_y - 61) / 46;
        if (row >= 0 && row < 3)
            sound_selection = row;
    }
    if (FIELD(escape_key)) {
        optsound_finit();
        return;
    }
    if (options_left()) {
        SOUND_SpotEffectOne(sound_button, 1);
        if (sound_selection == 0) {
            config.soundfx -= 10;
            if (config.soundfx < 0) config.soundfx = 0;
            config.modified = 1;
            SOUND_NewVolume();
        } else if (sound_selection == 1) {
            config.soundmusic -= 10;
            if (config.soundmusic < 0) config.soundmusic = 0;
            config.modified = 1;
            SOUND_NewVolume();
        }
    }
    if (options_right()) {
        SOUND_SpotEffectOne(sound_button, 1);
        if (sound_selection == 0) {
            config.soundfx += 10;
            if (config.soundfx > 100) config.soundfx = 100;
            config.modified = 1;
            SOUND_NewVolume();
        } else if (sound_selection == 1) {
            config.soundmusic += 10;
            if (config.soundmusic > 100) config.soundmusic = 100;
            config.modified = 1;
            SOUND_NewVolume();
        }
    }
    if (options_click()) {
        SOUND_SpotEffectOne(sound_button, 1);
        if (sound_selection == 0 || sound_selection == 1) {
            /* The sliders are adjusted with left and right only. */
        } else {
            optsound_finit();
            return;
        }
    }

    start_frame();
    gf_text_bigcen(0, 31, gf_text_find("SND_TITL"));
    gf_text_bigcen(0, 350, gf_text_find("SND_INFO"));
    sound_bar(0, "SND_FX", config.soundfx);
    sound_bar(1, "SND_MUSI", config.soundmusic);
    sound_item(2, "SND_DONE", 0);
    draw_pointer(mouse.pointer_x, mouse.pointer_y);
    end_frame();
    finish_frame();
}
