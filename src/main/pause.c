/* Inferred path: main/pause.c. */
#include "gf_text.h"
#include "mdkstate.h"

#define PAUSE_PANEL_TOP 120
#define PAUSE_PANEL_BOTTOM 157
#define PAUSE_BORDER_TOP 122
#define PAUSE_BORDER_BOTTOM 155
#define PAUSE_VISIBLE_TICKS 30
#define PAUSE_CYCLE_TICKS 45

static int pause_visible = 0;
static char *pause_text = 0;
static int pause_width = 0;
static int pause_ticks = 0;

static void pause_box(void)
{
    gf_fillrect(0, 300 - pause_width / 2 - 4, PAUSE_PANEL_TOP, 300 + pause_width / 2 + 4, PAUSE_PANEL_BOTTOM);
    gf_rect(1, 300 - pause_width / 2 - 2, PAUSE_BORDER_TOP, 300 + pause_width / 2 + 2, PAUSE_BORDER_BOTTOM);
}

void pause_message(void)
{
    if (!pause_text) {
        pause_text = gf_text_find("PAUSED");
        pause_width = gf_text_bigwidth(pause_text);
    }
    if (pause_ticks < PAUSE_VISIBLE_TICKS && !pause_visible) {
        if (GAME_STATE.stereo) { /* Stereo draws the pause overlay on both pages before returning. */
            pause_box();
            gf_text_bigcen(0, 150, pause_text);
        }
        pause_box();
        gf_text_bigcen(0, 150, pause_text);
        end_frame();
        pause_visible = 1;
    } else if (pause_ticks >= PAUSE_VISIBLE_TICKS && pause_visible) {
        if (GAME_STATE.stereo)
            pause_box();
        pause_box();
        end_frame();
        pause_visible = 0;
    }
    pause_ticks += g_timing.ticks;
    if (pause_ticks >= PAUSE_CYCLE_TICKS)
        pause_ticks -= PAUSE_CYCLE_TICKS;
    timer_frame();
}

/* The original keeps the blink counter across pauses and reloads the text. Preserve the accumulated
 * phase. */
void pause_message_clear(void)
{
    pause_text = 0;
    if (GAME_STATE.stereo)
        pause_box();
    pause_box();
    end_frame();
    pause_visible = 0;
}
