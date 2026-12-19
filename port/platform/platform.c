#include "backend.h"
#include "gl.h"
#include <SDL3/SDL_filesystem.h>
#include <SDL3/SDL_messagebox.h>

#include <stdio.h>

static SDL_Window *window;
static SDL_Renderer *renderer;
static int headless;

bool mdk_apply_vsync(void)
{
    int interval = headless ? 0 : video.vsync;
    if (gl_enabled)
        return SDL_GL_SetSwapInterval(interval) || (interval == -1 && SDL_GL_SetSwapInterval(1));
    return SDL_SetRenderVSync(renderer, interval) || (interval == -1 && SDL_SetRenderVSync(renderer, 1));
}

int mdk_platform_open(const char *title, char *err, unsigned err_size)
{
    if (!SDL_Init(SDL_INIT_VIDEO)) {
        snprintf(err, err_size, "SDL_Init: %s", SDL_GetError());
        return 0;
    }
    SDL_WindowFlags flags = SDL_WINDOW_RESIZABLE;
    if (video.fullscreen)
        flags |= SDL_WINDOW_FULLSCREEN;
    if (video.enhanced) {
        window = gl_open(title, flags);
        if (window) {
            mdk_apply_vsync();
            return 1;
        }
        video.enhanced = false;
    }
    if (!SDL_CreateWindowAndRenderer(title, video.width, video.height, flags, &window, &renderer)) {
        snprintf(err, err_size, "SDL_CreateWindowAndRenderer: %s", SDL_GetError());
        return 0;
    }
    mdk_apply_vsync();
    SDL_SetRenderLogicalPresentation(renderer, MDK_SCREEN_WIDTH, MDK_SCREEN_HEIGHT,
                                     SDL_LOGICAL_PRESENTATION_LETTERBOX);
    return 1;
}

void mdk_platform_close(void)
{
    gl_close();
    if (renderer)
        SDL_DestroyRenderer(renderer);
    if (window)
        SDL_DestroyWindow(window);
    renderer = NULL;
    window = NULL;
    SDL_Quit();
}

void mdk_platform_error(const char *message)
{
    fprintf(stderr, "mdk: %s\n", message);
    if (!headless)
        SDL_ShowSimpleMessageBox(SDL_MESSAGEBOX_ERROR, "MDK", message, window);
}

void mdk_platform_headless(int on)
{
    headless = on;
}

const char *mdk_platform_base_dir(void)
{
    return SDL_GetBasePath();
}

const char *mdk_platform_user_dir(void)
{
    static char *dir;
    if (!dir)
        dir = SDL_GetPrefPath("", "mdk");
    return dir;
}

SDL_Window *mdk_window(void)
{
    return window;
}

SDL_Renderer *mdk_renderer(void)
{
    return renderer;
}
