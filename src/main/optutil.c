/* Inferred path main/optutil.c from the TU map. No retail source path in this range. */
#include "state.h"
#include "gf_text.h"
#include "mouse.h"

void draw_anim(int, int, char *);

static char *arrow = 0;
static int muted = 0;
static int mouse_ready = 0;

static int selected_x, selected_y, old_x, old_y;
static float scale_time;

void draw_pointer(int x, int y)
{
    if (!arrow)
        arrow = gf_text_find("ARROW") + 4;
    /* The arrow resource stores a little-endian 32-bit value at byte four. */
    draw_anim(x, y, arrow + ((int *)arrow)[1]);
}

#include "3d_snd2.h"

#define REPEAT_GUARD 100
#define REPEAT_PERIOD 3
#define REPEAT_DELAY 30
#define ZOOM_CENTRED (-1)

void options_init_fx(void)
{
    /* The font table contains non-text resources too. SND_PUSH names its embedded Wave. */
    SOUND_Load("SND_PUSH", (Wave *)gf_text_find("SND_PUSH"), 32767, 0);
}

/* This entry is unused by the game. The menu helpers below play the navigation sounds directly. */
void mute_push_sound(int mute)
{
    muted = mute;
}

void options_play_fx(void)
{
    if (muted)
        return;
    SOUND_SpotEffectOne(SOUND_Lookup("SND_PUSH"), 1);
}

int options_click(void)
{
    if (!mouse.buttons)
        mouse_ready = 1;
    if (FIELD(accept_key) || (mouse_ready && mouse.buttons)) {
        mouse_ready = 0;
        options_play_fx();
        return 1;
    }
    return 0;
}

/* The four original direction helpers each keep a separate repeat timer and input bit. */
int options_up(void)
{
    static unsigned repeat_up = 0;
    int pressed;

    /* At tick zero the original arms repeat without reporting the initial press. Preserve the strict
     * comparison. */
    if (FIELD(up_key) && GAME_STATE.blink_counter > repeat_up)
        pressed = 1;
    else
        pressed = 0;
    if (FIELD(up_key)) {
        if (!repeat_up)
            repeat_up = GAME_STATE.blink_counter + REPEAT_DELAY;
        else if (GAME_STATE.blink_counter > repeat_up)
            repeat_up = GAME_STATE.blink_counter + REPEAT_PERIOD;
        else if (GAME_STATE.blink_counter + REPEAT_GUARD < repeat_up)
            repeat_up = 0;
    } else {
        repeat_up = 0;
    }
    if (pressed)
        options_play_fx();
    return pressed;
}

int options_down(void)
{
    static unsigned repeat_down = 0;
    int pressed;

    if (FIELD(down_key) && GAME_STATE.blink_counter > repeat_down)
        pressed = 1;
    else
        pressed = 0;
    if (FIELD(down_key)) {
        if (!repeat_down)
            repeat_down = GAME_STATE.blink_counter + REPEAT_DELAY;
        else if (GAME_STATE.blink_counter > repeat_down)
            repeat_down = GAME_STATE.blink_counter + REPEAT_PERIOD;
        else if (GAME_STATE.blink_counter + REPEAT_GUARD < repeat_down)
            repeat_down = 0;
    } else {
        repeat_down = 0;
    }
    if (pressed)
        options_play_fx();
    return pressed;
}

int options_left(void)
{
    static unsigned repeat_left = 0;
    int pressed;

    if (FIELD(left_key) && GAME_STATE.blink_counter > repeat_left)
        pressed = 1;
    else
        pressed = 0;
    if (FIELD(left_key)) {
        if (!repeat_left)
            repeat_left = GAME_STATE.blink_counter + REPEAT_DELAY;
        else if (GAME_STATE.blink_counter > repeat_left)
            repeat_left = GAME_STATE.blink_counter + REPEAT_PERIOD;
        else if (GAME_STATE.blink_counter + REPEAT_GUARD < repeat_left)
            repeat_left = 0;
    } else {
        repeat_left = 0;
    }
    if (pressed)
        options_play_fx();
    return pressed;
}

int options_right(void)
{
    static unsigned repeat_right = 0;
    int pressed;

    if (FIELD(right_key) && GAME_STATE.blink_counter > repeat_right)
        pressed = 1;
    else
        pressed = 0;
    if (FIELD(right_key)) {
        if (!repeat_right)
            repeat_right = GAME_STATE.blink_counter + REPEAT_DELAY;
        else if (GAME_STATE.blink_counter > repeat_right)
            repeat_right = GAME_STATE.blink_counter + REPEAT_PERIOD;
        else if (GAME_STATE.blink_counter + REPEAT_GUARD < repeat_right)
            repeat_right = 0;
    } else {
        repeat_right = 0;
    }
    if (pressed)
        options_play_fx();
    return pressed;
}

int save_heading(int y, char *text)
{
    int lines = 1;
    char *end, saved_char;

    for (;;) {
        end = text;
        /* The resource encodes a break as backslash followed by n. */
        while (*end && (*end != '\\' || end[1] != 'n'))
            end++;
        saved_char = *end;
        /* Layout temporarily writes a terminator into the resource, so the string must live in writable
         * storage. */
        *end = 0;
        gf_text_bigcen(0, y, text);
        y += 36;
        if (!saved_char)
            break;
        *end = saved_char;
        text = end + 2;
        lines++;
    }
    return lines;
}

float options_get_zoom(int active, int x, int y)
{
    if (active) {
        if (x == selected_x && y == selected_y) {
            /* The original advances animation per active draw call. A two-page draw advances it twice. */
            scale_time += g_timing.dt_ticks;
        } else {
            scale_time = 0;
            old_x = selected_x;
            old_y = selected_y;
            selected_x = x;
            selected_y = y;
        }
    }
    if (x == selected_x && y == selected_y) {
        if (scale_time >= 5) /* The selection zoom rises from 65 percent to full size over five ticks. */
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

void options_text_bigleft(int active, int x, int y, char *text)
{
    gf_text_bigleft_zoom(0, x, y, text, options_get_zoom(active, x, y));
}

void options_text_bigcenx(int active, int x, int y, char *text)
{
    int left;
    float scale = options_get_zoom(active, x, y);
    left = x - gf_text_bigwidth(text) * scale * 0.5;
    gf_text_bigleft_zoom(0, left, y, text, scale);
}

void options_text_bigcen(int active, int y, char *text)
{
    gf_text_bigcen_zoom(0, y, text, options_get_zoom(active, ZOOM_CENTRED, y));
}

void draw_scaled_menu_text(int active, int y, char *text, float scale)
{
    float size = options_get_zoom(active, ZOOM_CENTRED, y);
    size *= scale;
    gf_text_bigcen_zoom(0, y, text, size);
}
