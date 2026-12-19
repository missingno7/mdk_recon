/* Inferred path: main/optsound.c. */
/* Options sound test and volume controls. */
#include "config.h"
#include "state.h"
#include "optsound.h"
#include "mouse.h"

#define SOUND_BAR_WIDTH 280
#define SOUND_BAR_X 210
#define SOUND_ROW_PITCH 46
#define VOLUME_MAX 100
#define VOLUME_STEP 10

/* The original remembers the selected row when reopening the three-row menu. */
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
    GAME_STATE.menu_mode = SubModeSound;
    options_stop_sound();
    sound_load_base0_cd("MISC\\MDKSOUND.SNI");
    sound_song = SOUND_Lookup("OPTSONG");
    sound_button = SOUND_Lookup("OPTBUTT");
    SOUND_SpotEffectOne(sound_song, 0);
    sound_rows = 3;
}

void optsound_finit(void)
{
    GAME_STATE.menu_mode = SubModeOptions;
    SOUND_StopOne(sound_song);
    sound_unload_free_base0();
    if (!GAME_STATE.game_state)
        options_start_sound();
}

void sound_bar(int row, char *key, int volume)
{
    char *text = gf_text_find(key);
    int width, top, bottom, y = 87 + row * SOUND_ROW_PITCH;

    options_text_bigleft(row == sound_selection, 4, y, text);
    top = y - 12;
    bottom = y - 1;
    width = volume * SOUND_BAR_WIDTH / 100;
    gf_fillrect(4, SOUND_BAR_X, top, SOUND_BAR_X + width, bottom);
    gf_text_smallleft(0, 498, y, gf_text_find("SND_100"));
    gf_text_smallleft(0, 175, y, gf_text_find("SND_0"));
}

/* The PC fallback parameter is unused by the only caller, which passes zero. */
void sound_item(int row, char *key, char *fallback)
{
    char *text;
    if (!fallback)
        text = gf_text_find(key);
    else
        text = lookup_or_default(key, fallback);
    options_text_bigcen(row == sound_selection, 87 + row * SOUND_ROW_PITCH, text);
}

void optsound_action(void)
{
    int row;
    if (GAME_STATE.sound_only)
        GAME_STATE.sound_only = 0;
    if (options_up()) {
        /* The original plays a navigation sound in the shared helper and another here. Preserve both. */
        SOUND_SpotEffectOne(sound_button, 1);
        if (--sound_selection < 0)
            sound_selection = sound_rows - 1;
    }
    if (options_down()) {
        SOUND_SpotEffectOne(sound_button, 1);
        if (++sound_selection >= sound_rows)
            sound_selection = 0;
    }
    if (mouse.mouse_dx || mouse.mouse_dy || mouse.buttons) {
        if (mouse.pointer_x > 590) mouse.pointer_x = 590;
        if (mouse.pointer_y > 350) mouse.pointer_y = 350;
        row = (mouse.pointer_y - 61) / SOUND_ROW_PITCH;
        if (row >= 0 && row < 3) /* The literal mouse row limit is the three rows in sound_rows. */
            sound_selection = row;
    }
    if (FIELD(escape_key)) {
        optsound_finit();
        return;
    }
    if (options_left()) {
        SOUND_SpotEffectOne(sound_button, 1);
        if (sound_selection == 0) {
            config.soundfx -= VOLUME_STEP;
            if (config.soundfx < 0) config.soundfx = 0;
            config.modified = 1;
            SOUND_NewVolume();
        } else if (sound_selection == 1) {
            config.soundmusic -= VOLUME_STEP;
            if (config.soundmusic < 0) config.soundmusic = 0;
            config.modified = 1;
            SOUND_NewVolume();
        }
    }
    if (options_right()) {
        SOUND_SpotEffectOne(sound_button, 1);
        if (sound_selection == 0) {
            config.soundfx += VOLUME_STEP;
            if (config.soundfx > VOLUME_MAX) config.soundfx = VOLUME_MAX;
            config.modified = 1;
            SOUND_NewVolume();
        } else if (sound_selection == 1) {
            config.soundmusic += VOLUME_STEP;
            if (config.soundmusic > VOLUME_MAX) config.soundmusic = VOLUME_MAX;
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
