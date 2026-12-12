/* Inferred path: main/optsound.c. */
/* Options sound test and volume controls. */
#include "optsound.h"

static int sound_rows, sound_selection;
static ssam *sound_song, *sound_button;

void play_sound_song(void)
{
    sound_play_2d_ex(sound_song, 0);
}

void stop_sound_song(void)
{
    sound_stop(sound_song);
}

void open_sound(void)
{
    menu_mode = 2;
    stop_song();
    load_misc_sounds("MISC\\MDKSOUND.SNI");
    sound_song = sound_find("OPTSONG");
    sound_button = sound_find("OPTBUTT");
    sound_play_2d_ex(sound_song, 0);
    sound_rows = 3;
}

void optsound_finit(void)
{
    menu_mode = 11;
    sound_stop(sound_song);
    free_misc_sounds();
    if (!game_state)
        start_song();
}

void sound_bar(int row, char *key, int volume)
{
    char *text = resource_find(key);
    int width, top, bottom, y = 87 + row * 46;

    menu_label(row == sound_selection, 4, y, text);
    top = y - 12;
    bottom = y - 1;
    width = volume * 280 / 100;
    fill_box(4, 210, top, 210 + width, bottom);
    draw_text(0, 498, y, resource_find("SND_100"));
    draw_text(0, 175, y, resource_find("SND_0"));
}

void sound_item(int row, char *key, char *fallback)
{
    char *text;
    if (!fallback)
        text = resource_find(key);
    else
        text = lookup_or_default(key, fallback);
    draw_menu_text(row == sound_selection, 87 + row * 46, text);
}

void optsound_action(void)
{
    int row;
    if (sound_only)
        sound_only = 0;
    if (up_pressed()) {
        sound_play_2d_ex(sound_button, 1);
        if (--sound_selection < 0)
            sound_selection = sound_rows - 1;
    }
    if (down_pressed()) {
        sound_play_2d_ex(sound_button, 1);
        if (++sound_selection >= sound_rows)
            sound_selection = 0;
    }
    if (mouse_dx || mouse_dy || mouse_button) {
        if (pointer_x > 590) pointer_x = 590;
        if (pointer_y > 350) pointer_y = 350;
        row = (pointer_y - 61) / 46;
        if (row >= 0 && row < 3)
            sound_selection = row;
    }
    if (escape_key) {
        optsound_finit();
        return;
    }
    if (left_pressed()) {
        sound_play_2d_ex(sound_button, 1);
        if (sound_selection == 0) {
            soundfx -= 10;
            if (soundfx < 0) soundfx = 0;
            config_changed = 1;
            SOUND_NewVolume();
        } else if (sound_selection == 1) {
            soundmusic -= 10;
            if (soundmusic < 0) soundmusic = 0;
            config_changed = 1;
            SOUND_NewVolume();
        }
    }
    if (right_pressed()) {
        sound_play_2d_ex(sound_button, 1);
        if (sound_selection == 0) {
            soundfx += 10;
            if (soundfx > 100) soundfx = 100;
            config_changed = 1;
            SOUND_NewVolume();
        } else if (sound_selection == 1) {
            soundmusic += 10;
            if (soundmusic > 100) soundmusic = 100;
            config_changed = 1;
            SOUND_NewVolume();
        }
    }
    if (accept_pressed()) {
        sound_play_2d_ex(sound_button, 1);
        if (sound_selection == 0 || sound_selection == 1) {
            /* The sliders are adjusted with left and right only. */
        } else {
            optsound_finit();
            return;
        }
    }

    start_frame();
    gf_text_bigcen(0, 31, resource_find("SND_TITL"));
    gf_text_bigcen(0, 350, resource_find("SND_INFO"));
    sound_bar(0, "SND_FX", soundfx);
    sound_bar(1, "SND_MUSI", soundmusic);
    sound_item(2, "SND_DONE", 0);
    draw_pointer(pointer_x, pointer_y);
    end_frame();
    finish_frame();
}
