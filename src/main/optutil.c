/* Inferred path main/optutil.c from the TU map. No retail source path in this range. */
#include "gf_text.h"
#include "3d_snd2.h"

void rle_draw_hotspot(int, int, char *);

static char *arrow = 0;
static int muted = 0;
static int mouse_ready = 0;

static int selected_x, selected_y, old_x, old_y;
static float scale_time;

void draw_pointer(int x, int y)
{
    if (!arrow)
        arrow = resource_find("ARROW") + 4;
    rle_draw_hotspot(x, y, arrow + ((int *)arrow)[1]);
}

void load_push_sound(void)
{
    snd_load("SND_PUSH", (Wave *)resource_find("SND_PUSH"), 32767, 0);
}

void mute_push_sound(int mute)
{
    muted = mute;
}

void play_push_sound(void)
{
    if (muted)
        return;
    sound_play_2d_ex(sound_find("SND_PUSH"), 1);
}

int accept_pressed(void)
{
    if (!mouse_button)
        mouse_ready = 1;
    if (accept_key || (mouse_ready && mouse_button)) {
        mouse_ready = 0;
        play_push_sound();
        return 1;
    }
    return 0;
}

int up_pressed(void)
{
    static unsigned repeat_up = 0;
    int pressed;

    if (up_key && blink_counter > repeat_up)
        pressed = 1;
    else
        pressed = 0;
    if (up_key) {
        if (!repeat_up)
            repeat_up = blink_counter + 30;
        else if (blink_counter > repeat_up)
            repeat_up = blink_counter + 3;
        else if (blink_counter + 100 < repeat_up)
            repeat_up = 0;
    } else {
        repeat_up = 0;
    }
    if (pressed)
        play_push_sound();
    return pressed;
}

int down_pressed(void)
{
    static unsigned repeat_down = 0;
    int pressed;

    if (down_key && blink_counter > repeat_down)
        pressed = 1;
    else
        pressed = 0;
    if (down_key) {
        if (!repeat_down)
            repeat_down = blink_counter + 30;
        else if (blink_counter > repeat_down)
            repeat_down = blink_counter + 3;
        else if (blink_counter + 100 < repeat_down)
            repeat_down = 0;
    } else {
        repeat_down = 0;
    }
    if (pressed)
        play_push_sound();
    return pressed;
}

int left_pressed(void)
{
    static unsigned repeat_left = 0;
    int pressed;

    if (left_key && blink_counter > repeat_left)
        pressed = 1;
    else
        pressed = 0;
    if (left_key) {
        if (!repeat_left)
            repeat_left = blink_counter + 30;
        else if (blink_counter > repeat_left)
            repeat_left = blink_counter + 3;
        else if (blink_counter + 100 < repeat_left)
            repeat_left = 0;
    } else {
        repeat_left = 0;
    }
    if (pressed)
        play_push_sound();
    return pressed;
}

int right_pressed(void)
{
    static unsigned repeat_right = 0;
    int pressed;

    if (right_key && blink_counter > repeat_right)
        pressed = 1;
    else
        pressed = 0;
    if (right_key) {
        if (!repeat_right)
            repeat_right = blink_counter + 30;
        else if (blink_counter > repeat_right)
            repeat_right = blink_counter + 3;
        else if (blink_counter + 100 < repeat_right)
            repeat_right = 0;
    } else {
        repeat_right = 0;
    }
    if (pressed)
        play_push_sound();
    return pressed;
}

int save_heading(int y, char *text)
{
    int lines = 1;
    char *end, save;

    for (;;) {
        end = text;
        while (*end && (*end != '\\' || end[1] != 'n'))
            end++;
        save = *end;
        *end = 0;
        gf_text_bigcen(0, y, text);
        y += 36;
        if (!save)
            break;
        *end = save;
        text = end + 2;
        lines++;
    }
    return lines;
}

float menu_scale(int active, int x, int y)
{
    if (active) {
        if (x == selected_x && y == selected_y) {
            scale_time += g_timing.g_frame_dt_ticks;
        } else {
            scale_time = 0;
            old_x = selected_x;
            old_y = selected_y;
            selected_x = x;
            selected_y = y;
        }
    }
    if (x == selected_x && y == selected_y) {
        if (scale_time >= 5)
            return 1;
        return scale_time * 0.35 * 0.2 + 0.65;
    }
    if (x == old_x && y == old_y) {
        if (scale_time >= 5)
            return 0.65;
        return 1 - scale_time * 0.35 * 0.2;
    }
    return 0.65;
}

void menu_label(int active, int x, int y, char *text)
{
    large_scaled(0, x, y, text, menu_scale(active, x, y));
}

void front_label(int active, int x, int y, char *text)
{
    int left;
    float scale = menu_scale(active, x, y);
    left = x - large_width(text) * scale * 0.5;
    large_scaled(0, left, y, text, scale);
}

void draw_menu_text(int active, int y, char *text)
{
    center_scaled(0, y, text, menu_scale(active, -1, y));
}

void draw_scaled_menu_text(int active, int y, char *text, float scale)
{
    float size = menu_scale(active, -1, y);
    size *= scale;
    center_scaled(0, y, text, size);
}
