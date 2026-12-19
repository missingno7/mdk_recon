/* Select New Game and advance the briefing through the regular input path. */
#include "platform/platform.h"
#include "core/files.h"
#include "game_main.h"
#include "state.h"
#include <SDL3/SDL_events.h>
#define SDL_MAIN_HANDLED
#include <SDL3/SDL_main.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int briefing, freefall, traversal;
static int advance, timeout;
static SDL_Scancode action;

static void play(void)
{
    static int last = -1;
    static SDL_Scancode held = SDL_SCANCODE_UNKNOWN;
    int frame = GAME_STATE.frame_count;
    if (frame == last)
        return;
    last = frame;
    briefing |= GAME_STATE.game_state == ModeStats;
    freefall |= GAME_STATE.game_state == ModeFreefall;
    traversal |= GAME_STATE.game_state == ModeTraversal;

    SDL_Event event = {0};
    /* Expiring the town timer triggers the ordinary shake and message. */
    if (timeout && frame == 2100 && GAME_STATE.game_state == ModeTraversal)
        GAME_STATE.town_ticks = 1;
    if (advance && (frame == 1700 || frame == 1870)) {
        event.type = SDL_EVENT_KEY_DOWN;
        event.key.scancode = frame == 1700 ? SDL_SCANCODE_UP : SDL_SCANCODE_LCTRL;
        event.key.down = true;
        SDL_PushEvent(&event);
        return;
    }
    if (held != SDL_SCANCODE_UNKNOWN) {
        if (frame % 30 != 2)
            return;
        event.type = SDL_EVENT_KEY_UP;
        event.key.scancode = held;
        held = SDL_SCANCODE_UNKNOWN;
    } else {
        if (frame == 360)
            held = SDL_SCANCODE_RETURN;
        else if (frame == 2100 && action)
            held = action;
        else if (GAME_STATE.game_state == ModeStats && frame % 30 == 0)
            held = SDL_SCANCODE_ESCAPE;
        else
            return;
        event.type = SDL_EVENT_KEY_DOWN;
        event.key.scancode = held;
        event.key.down = true;
    }
    SDL_PushEvent(&event);
}

int main(int argc, char **argv)
{
    char err[1024];
    SDL_SetMainReady();
    if (argc < 2 || !mdk_files_set_root(argv[1], err, sizeof err)) {
        fprintf(stderr, "%s\n", argc >= 2 ? err : "Expected a data directory");
        return 1;
    }
    /* Optional bounded desktop comparisons use the same event sequence as CTest. */
    long frames = 2200;
    const char *screenshot = "traversal.bmp";
    for (int i = 2; i < argc; ++i) {
        if (!strcmp(argv[i], "--advance")) {
            advance = 1;
            continue;
        }
        if (!strcmp(argv[i], "--timeout")) {
            timeout = 1;
            continue;
        }
        if (!strcmp(argv[i], "--sniper") || !strcmp(argv[i], "--abort") || !strcmp(argv[i], "--pause")) {
            action = !strcmp(argv[i], "--sniper") ? SDL_SCANCODE_SPACE :
                     !strcmp(argv[i], "--abort") ? SDL_SCANCODE_ESCAPE : SDL_SCANCODE_P;
            continue;
        }
        if (strncmp(argv[i], "--", 2) || i + 1 == argc)
            return 1;
        const char *name = argv[i] + 2;
        const char *value = argv[++i];
        if (!strcmp(name, "frames")) {
            char *end;
            frames = strtol(value, &end, 10);
            if (*end || frames < 1 || frames > 100000)
                return 1;
        } else if (!strcmp(name, "screenshot"))
            screenshot = value;
        else
            mdk_video_option(name, value);
    }
    FILE *cfg = fopen("MDK.CFG", "w");
    if (!cfg)
        return 1;
    fclose(cfg);
    mdk_platform_headless(1);
    mdk_platform_run_options(frames, screenshot);
    mdk_platform_set_event_source(play);
    int status = mdk_game_main(1, argv);
    printf("Briefing %d, freefall %d, traversal %d\n", briefing, freefall, traversal);
    return status || mdk_platform_result() || (frames >= 2200 && (!briefing || !freefall || !traversal));
}
