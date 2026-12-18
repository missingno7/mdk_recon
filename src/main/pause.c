/* Inferred path: main/pause.c. */
#include "gf_text.h"
#include "mdkstate.h"

static int pause_visible = 0;
static char *pause_text = 0;
static int pause_width = 0;
static int pause_ticks = 0;

static void pause_box(void)
{
    gf_fillrect(0, 300 - pause_width / 2 - 4, 120, 300 + pause_width / 2 + 4, 157);
    gf_rect(1, 300 - pause_width / 2 - 2, 122, 300 + pause_width / 2 + 2, 155);
}

void pause_message(void)
{
    if (!pause_text) {
        pause_text = gf_text_find("PAUSED");
        pause_width = gf_text_bigwidth(pause_text);
    }
    if (pause_ticks < 30 && !pause_visible) {
        if (GAME_STATE.stereo) {
            pause_box();
            gf_text_bigcen(0, 150, pause_text);
        }
        pause_box();
        gf_text_bigcen(0, 150, pause_text);
        end_frame();
        pause_visible = 1;
    } else if (pause_ticks >= 30 && pause_visible) {
        if (GAME_STATE.stereo)
            pause_box();
        pause_box();
        end_frame();
        pause_visible = 0;
    }
    pause_ticks += g_timing.g_frame_ticks;
    if (pause_ticks >= 45)
        pause_ticks -= 45;
    timer_frame();
}

void pause_message_clear(void)
{
    pause_text = 0;
    if (GAME_STATE.stereo)
        pause_box();
    pause_box();
    end_frame();
    pause_visible = 0;
}
