/* Select New Game and advance the briefing through the regular input path. */
#include "platform/platform.h"
#include "core/files.h"
#include "game_main.h"
#include "state.h"
#include <SDL3/SDL_events.h>
#define SDL_MAIN_HANDLED
#include <SDL3/SDL_main.h>
#include <stdio.h>

static int briefing, freefall, traversal;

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
    if (held != SDL_SCANCODE_UNKNOWN) {
        if (frame % 30 != 2)
            return;
        event.type = SDL_EVENT_KEY_UP;
        event.key.scancode = held;
        held = SDL_SCANCODE_UNKNOWN;
    } else {
        if (frame == 360)
            held = SDL_SCANCODE_RETURN;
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
    if (argc != 2 || !mdk_files_set_root(argv[1], err, sizeof err)) {
        fprintf(stderr, "%s\n", argc == 2 ? err : "Expected a data directory");
        return 1;
    }
    FILE *cfg = fopen("MDK.CFG", "w");
    if (!cfg)
        return 1;
    fclose(cfg);
    mdk_platform_headless(1);
    mdk_platform_run_options(2200, "traversal.bmp");
    mdk_platform_set_event_source(play);
    int status = mdk_game_main(1, argv);
    printf("Briefing %d, freefall %d, traversal %d\n", briefing, freefall, traversal);
    return status || mdk_platform_result() || !briefing || !freefall || !traversal;
}
