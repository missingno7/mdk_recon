#include "render.h"
#include "gl.h"

int scene_count;
/* The game refuses to enter its event loop for Direct3D's HEL device. */
int is_software_device;
/* Original non-P8 defaults. read_config replaces these with the user's settings. */
unsigned renderer_options = 0x40020063u;
unsigned device_caps = 0x30067;

void begin_scene(void)
{
    if (gl_enabled)
        gl_begin_scene();
    restore_scene_state();
}

void restore_scene_state(void)
{
    SDL_Rect view = {video_left, video_top, 600, 360};
    ++scene_count;
    if (gl_enabled) {
        /* Also ignore the old sprite texture bit from an imported MDK.CFG. */
        renderer_options &= ~0x10000u;
        return;
    }
    SDL_SetRenderClipRect(scene_renderer, &view);
    SDL_SetRenderDrawBlendMode(scene_renderer, SDL_BLENDMODE_BLEND);
#if SDL_VERSION_ATLEAST(3, 4, 0)
    SDL_SetRenderTextureAddressMode(scene_renderer, SDL_TEXTURE_ADDRESS_WRAP, SDL_TEXTURE_ADDRESS_WRAP);
#endif
}

void end_scene(void)
{
    if (gl_enabled)
        return;
    SDL_SetRenderClipRect(scene_renderer, NULL);
    SDL_FlushRenderer(scene_renderer);
}
