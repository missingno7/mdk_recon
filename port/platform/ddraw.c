#include "backend.h"
#include "gl.h"
#include <string.h>
#ifdef _WIN32
#include "ddraw_pc.h"
/* The original performance page asks about dedicated DirectDraw memory. */
DrawCaps dd_hardware_caps = {.dwSize = sizeof(DrawCaps)};
HRESULT WINAPI DirectDrawEnumerateA_thunk(DrawEnumerateProc visit, void *context)
{
    visit(NULL, "SDL3 renderer", "SDL3", context);
    return 0;
}
#endif

/* SDL geometry and the game's CPU blitters share one RGB565 surface.
 * Flush queued draws before handing the pixels back to the CPU. */
static unsigned short frame[640 * 480];
static SDL_Surface *surface;
static SDL_Texture *display;
SDL_Renderer *scene_renderer;
unsigned red_mask_16 = 0xf800, green_mask_16 = 0x07e0;

bool init_screen(void)
{
    if (gl_enabled) {
        gl_cpu_access(frame);
    } else {
        surface = SDL_CreateSurfaceFrom(640, 480, SDL_PIXELFORMAT_RGB565, frame, 1280);
        if (surface)
            scene_renderer = SDL_CreateSoftwareRenderer(surface);
        display = SDL_CreateTexture(mdk_renderer(), SDL_PIXELFORMAT_RGB565,
                                    SDL_TEXTUREACCESS_STREAMING, 640, 480);
    }
    video_left = previous_video_left = 20;
    video_top = previous_video_top = 60;
    return gl_enabled || (scene_renderer && display);
}

void shutdown_screen(void)
{
    if (scene_renderer)
        SDL_DestroyRenderer(scene_renderer);
    if (surface)
        SDL_DestroySurface(surface);
    if (display)
        SDL_DestroyTexture(display);
    scene_renderer = NULL;
    surface = NULL;
    display = NULL;
}

void start_screen_display(void)
{
}

void stop_screen_display(void)
{
}

unsigned short *screen_pixels(void)
{
    if (scene_renderer)
        SDL_FlushRenderer(scene_renderer);
    if (gl_enabled)
        gl_cpu_access(frame);
    return frame;
}

void lockFrame(unsigned short **pixels, int *pitch)
{
    /* Freefall passes the address of Landscape.frame, a packed pointer. */
    unsigned short *start = screen_pixels() + video_top * 640 + video_left;
    memcpy(pixels, &start, sizeof start);
    *pitch = 1280;
    if (gl_enabled && video.fill)
        gl_frame_lock(true);
}

void unlockFrame(void)
{
    /* The CPU surface stays mapped for the lifetime of the window. */
    if (gl_enabled && video.fill)
        gl_frame_lock(false);
}

void present_screen(void)
{
    if (gl_enabled) {
        gl_present();
        return;
    }
    if (!display)
        return;
    SDL_UpdateTexture(display, NULL, screen_pixels(), 1280);
    SDL_SetRenderDrawColor(mdk_renderer(), 0, 0, 0, 255);
    SDL_RenderClear(mdk_renderer());
    SDL_RenderTexture(mdk_renderer(), display, NULL, NULL);
    SDL_RenderPresent(mdk_renderer());
    capture_presented_frame();
}
