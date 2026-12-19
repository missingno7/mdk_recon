#include "render.h"
#include "gl.h"
#include <stdio.h>

static long frame_limit = -1;
static const char *capture;
static int status;
static void (*event_source)(void);

void mdk_platform_set_event_source(void (*source)(void))
{
    event_source = source;
}

void mdk_platform_run_options(long frames, const char *screenshot)
{
    frame_limit = frames;
    capture = screenshot;
    status = 0;
}

int mdk_platform_bounded(void)
{
    return frame_limit > 0;
}

int mdk_platform_result(void)
{
    return status;
}

void *game_instance, *game_window;
int window_active, force_software, force_hel;

int init_window(void *instance, void *previous, char *command, int show)
{
    char error[256];
    (void)previous;
    (void)show;
    force_software = command && SDL_strncasecmp(command, "debug", 5) == 0;
    if (!mdk_platform_open("MDK", error, sizeof error)) {
        mdk_platform_error(error);
        mdk_platform_close();
        return 0;
    }
    if (!init_screen()) {
        mdk_platform_error(SDL_GetError());
        close_window();
        return 0;
    }
    GAME_STATE.double_buffer = 1;
    clearVideo();
    game_instance = instance;
    game_window = mdk_window();
    window_active = 1;
    SDL_HideCursor();
    return 1;
}

static void capture_screen(void)
{
    if (capture) {
        SDL_Surface *surface = gl_enabled ? gl_capture() :
            SDL_CreateSurfaceFrom(640, 480, SDL_PIXELFORMAT_RGB565, screen_pixels(), 1280);
        if (!surface || !SDL_SaveBMP(surface, capture)) {
            mdk_platform_error(SDL_GetError());
            status = 1;
        }
        SDL_DestroySurface(surface);
        capture = NULL;
    }
}

/* The freefall and traversal shutdown paths clear the screen. Capture
 * the requested frame while it is still visible. */
void capture_presented_frame(void)
{
    if (capture && (GAME_STATE.frame_count == frame_limit ||
                    (!mdk_platform_bounded() && GAME_STATE.quit_game)))
        capture_screen();
}

void close_window(void)
{
    shutdown_direct_input();
    SndExit();
    backdrop_release();
    free_all_texture_slots();
    if (mdk_platform_bounded()) {
        printf("Frames %d, game mode %d, intro %d\n", GAME_STATE.frame_count,
               GAME_STATE.game_state, GAME_STATE.intro_active);
        if (GAME_STATE.frame_count != frame_limit)
            status = 1;
    }
    if (capture && gl_enabled)
        gl_compose();
    capture_screen();
    shutdown_screen();
    SDL_ShowCursor();
    window_active = 0;
    game_window = game_instance = NULL;
    mdk_platform_close();
}

void pumpEvents(void)
{
    SDL_Event event;
    /* Input polling precedes the increment. The game tests quit at the end of the loop. */
    if (mdk_platform_bounded() && GAME_STATE.frame_count + 1 >= frame_limit)
        GAME_STATE.quit_game = 1;
    if (event_source)
        event_source();
    while (SDL_PollEvent(&event)) {
        switch (event.type) {
        case SDL_EVENT_QUIT:
        case SDL_EVENT_WINDOW_CLOSE_REQUESTED:
            GAME_STATE.quit_game = 1;
            break;
        case SDL_EVENT_WINDOW_FOCUS_GAINED:
            window_active = 1;
            break;
        case SDL_EVENT_WINDOW_FOCUS_LOST:
            reset_input();
            window_active = 0;
            break;
        case SDL_EVENT_KEY_DOWN:
            /* Alt+Enter switches fullscreen; the game never sees this Enter. */
            if ((event.key.scancode == SDL_SCANCODE_RETURN || event.key.scancode == SDL_SCANCODE_KP_ENTER) &&
                (event.key.mod & SDL_KMOD_ALT)) {
                if (!event.key.repeat)
                    SDL_SetWindowFullscreen(mdk_window(),
                                            !(SDL_GetWindowFlags(mdk_window()) & SDL_WINDOW_FULLSCREEN));
                break;
            }
            keyboard_event(&event.key);
            break;
        case SDL_EVENT_KEY_UP:
            keyboard_event(&event.key);
            break;
        case SDL_EVENT_MOUSE_MOTION:
        case SDL_EVENT_MOUSE_BUTTON_DOWN:
        case SDL_EVENT_MOUSE_BUTTON_UP:
        case SDL_EVENT_MOUSE_WHEEL:
            mouse_event(&event);
            break;
        }
    }
}
