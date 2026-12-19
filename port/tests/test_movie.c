/* Play part of the actual ending movie, then leave via SDL input. */
#include "platform/backend.h"
#include "core/files.h"
#include "game/movie/mve_internal.h"
#include "game/movie/mve_player.h"
#define SDL_MAIN_HANDLED
#include <SDL3/SDL_main.h>
#include <stdio.h>

void play_end_movie(void);
static int playing, image;

static void check_playback(void)
{
    DWORD flags;
    if (movie_sound_buffer && !movie_sound_buffer->lpVtbl->GetStatus(movie_sound_buffer, &flags))
        playing |= (flags & DSBSTATUS_PLAYING) != 0;
    if (!image && movie_frames_shown) {
        const unsigned short *pixels = screen_pixels();
        for (int i = 1; i < 640 * 480; ++i) {
            if (pixels[i] != pixels[0]) {
                image = 1;
                break;
            }
        }
    }
    if (movie_frames_shown >= 60) {
        SDL_Event event = {0};
        event.type = SDL_EVENT_KEY_DOWN;
        event.key.scancode = SDL_SCANCODE_ESCAPE;
        event.key.down = true;
        SDL_PushEvent(&event);
    }
}

int main(int argc, char **argv)
{
    char err[1024];
    SDL_SetMainReady();
    mdk_platform_headless(1);
    if (argc != 2 || !mdk_files_set_root(argv[1], err, sizeof err))
        return 1;
    if (!init_window(NULL, NULL, "", 0))
        return 1;
    if (SndInit()) {
        mdk_platform_set_event_source(check_playback);
        play_end_movie();
    }
    close_window();
    printf("Movie frames %u, image %d, audio playback %d\n", movie_frames_shown, image, playing);
    return movie_frames_shown != 60 || !image || !playing || movie_sound_buffer != NULL;
}
