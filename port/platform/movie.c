/* Native movie surfaces hold palette indices. The decoder owns the
 * current/previous pair and presents the changed rows through this callback. */
#include "game/movie/mve_internal.h"
#include "game/movie/mve_player.h"
#include "state.h"
#include "keys.h"
#include "mdkfile.h"
#include "menu.h"
#include <stdlib.h>

IDirectSound *movie_audio_device(void);
unsigned short *screen_pixels(void);
void present_screen(void);
void clearVideo(void);
void expand_video_pixels(unsigned short *, const byte *, unsigned);
void set_movie_palette(const byte *, unsigned, unsigned);
void *alloc_movie(unsigned);
void free_movie(void *);
int read_movie(FILE *, void *, unsigned);

typedef struct {
    IDirectDrawSurface base;
    DDSURFACEDESC desc;
} MovieSurface;

static DWORD release(IDirectDrawSurface *surface)
{
    free(((MovieSurface *)surface)->desc.lpSurface);
    free(surface);
    return 0;
}

static HRESULT lock(IDirectDrawSurface *surface, MovieRect *rect, DDSURFACEDESC *desc,
                    DWORD flags, void *event)
{
    (void)rect;
    (void)flags;
    (void)event;
    *desc = ((MovieSurface *)surface)->desc;
    return 0;
}

static HRESULT unlock(IDirectDrawSurface *surface, void *pixels)
{
    (void)surface;
    (void)pixels;
    return 0;
}

static HRESULT create(IDirectDraw *draw, DDSURFACEDESC *desc, IDirectDrawSurface **out, void *owner)
{
    static const MovieSurfaceVtable ops = {.Release = release, .Lock = lock, .Unlock = unlock};
    (void)draw;
    (void)owner;
    if (!desc->width || !desc->height || desc->width > 640 || desc->height > 480)
        return -1;
    MovieSurface *surface = calloc(1, sizeof *surface);
    if (!surface)
        return -1;
    surface->base.lpVtbl = &ops;
    surface->desc = *desc;
    surface->desc.pitch = desc->width;
    surface->desc.lpSurface = calloc(desc->height, desc->width);
    if (!surface->desc.lpSurface) {
        free(surface);
        return -1;
    }
    *out = &surface->base;
    return 0;
}

static void show(void *surface, unsigned pitch, unsigned height, unsigned sx, unsigned sy,
                 unsigned w, unsigned h, int x, int y)
{
    const MovieSurface *frame = surface;
    const byte *pixels = frame->desc.lpSurface;
    if (sx > pitch || sy > height || w > pitch - sx || h > height - sy ||
        x < 0 || y < 0 || x + w > 640 || y + h > 480)
        return;
    unsigned short *screen = screen_pixels();
    for (unsigned row = 0; row < h; ++row)
        expand_video_pixels(screen + (y + row) * 640 + x, pixels + (sy + row) * pitch + sx, w);
    present_screen();
}

static int read_data(void *stream, void *buffer, unsigned size)
{
    return read_movie(stream, buffer, size);
}

void play_end_movie(void)
{
    static const MovieDrawVtable ops = {.CreateSurface = create};
    static IDirectDraw draw = {&ops};
    FILE *file = mdk_fopen_cd("MISC\\FLIC\\MDKBZK.MVE", "rb");
    if (!file) {
        debug_error("Cannot open movie file");
        return;
    }
    clearVideo();
    movie_memory(alloc_movie, free_movie);
    movie_frame(show);
    movie_io(read_data);
    movie_palette(set_movie_palette);
    movie_mode(640, 480, 640, 0, 0, 0, 0, NULL, NULL);
    movie_sound(movie_audio_device());
    movie_video(&draw);
    if (!rmprepmovie(file, -1, -1, 0)) {
        while (!GAME_STATE.quit_game) {
            pumpEvents();
            if ((key_bits->down[0] & 2) || rmstepmovie())
                break;
        }
    }
    fclose(file);
    rmendmovie();
    clearVideo();
    resetPalette();
}
