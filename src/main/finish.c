#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "win_api.h"

#include "3d_snd2.h"
#include "mdkmem.h"
#include "mdkfile.h"
#include "menu.h"
#include "video.h"
#include "flic.h"
#include "game.h"
/* DirectDraw surface interface used by the 8-bit movie callback. */
typedef struct Surface Surface;
typedef struct {
    DWORD dwSize, dwFlags, dwHeight, dwWidth;
    long lPitch;
    DWORD dwBackBufferCount, dwMipMapCount, dwAlphaBitDepth, dwReserved;
    void *lpSurface;
    DWORD colorKeys[8], pixelFormat[8], caps;
} SurfaceDesc;
typedef struct {
    void *methods[25];
    long (WINAPI *Lock)(Surface *, RECT *, SurfaceDesc *, DWORD, void *);
    void *otherMethods[6];
    long (WINAPI *Unlock)(Surface *, void *);
} SurfaceOps;
struct Surface { SurfaceOps *lpVtbl; };

extern HWND game_window;
extern Surface *primary_surface;
extern void *direct_sound, *direct_draw;


extern void gfx_fadeout(int steps);

typedef void (__cdecl *PaletteProc)(const byte *, unsigned, unsigned);
typedef void (__cdecl *FrameProc)(Surface *, unsigned, unsigned, int,
                                 int, unsigned, unsigned, int, int);
extern void __cdecl movie_memory(void *(__cdecl *)(unsigned), void (__cdecl *)(void *));
extern void __cdecl movie_frame(FrameProc);
extern void __cdecl movie_io(int (__cdecl *)(FILE *, void *, unsigned));
extern void __cdecl movie_palette(PaletteProc);
extern void __cdecl movie_mode(int, int, int, int, int, int, int, int, int);
extern void __cdecl movie_sound(void *);
extern void __cdecl movie_video(void *);
extern int __cdecl rmprepmovie(FILE *, int, int, int);
extern int __cdecl rmstepmovie(void);
extern void __cdecl rmendmovie(void);

void finish_start_flic(void);
int finish_run_flic(void);
void finish_end_flic(void);
void play_end_movie(void);

static int finish_pending = 0;
static byte *finish_pixels = NULL;
static byte *fliclut = NULL;
enum { EXPLODE, DROP, FLYBY, ENDEXP, DOGSHIP, SOUND_COUNT };
static struct Movie finish_flic;
static ssam *end_sounds[SOUND_COUNT];
static int skip_flic, pause_time, flic_frame;

#include "archive.h"

void __cdecl set_movie_palette(const byte *palette, unsigned start, unsigned count)
{
    byte rgb[768];
    int i;
    palette += start * 3;
    for (i = 0; i < count; i++) {
        rgb[i*3] = (palette[0] << 2) | (palette[0] >> 4);
        rgb[i*3+1] = (palette[1] << 2) | (palette[1] >> 4);
        rgb[i*3+2] = (palette[2] << 2) | (palette[2] >> 4);
        palette += 3;
    }
    write_palette(start, count, rgb);
}

#ifndef MDK_NATIVE  /* SDL presents movie surfaces in platform/movie.c. */
void __cdecl show_movie_frame(Surface *source, unsigned frame_width, unsigned frame_height,
                              int sx, int sy, unsigned w, unsigned h, int x, int y)
{
    SurfaceDesc dst, src;
    unsigned short *out;
    byte *in;
    POINT pt;
    RECT from, to;
    unsigned i;

    from.left = sx;
    from.top = sy;
    from.right = sx + w;
    from.bottom = sy + h;
    to.top = to.left = 0;
    to.right = to.left + w;
    to.bottom = to.top + h;
    pt.x = x;
    pt.y = y;
    ClientToScreen(game_window, &pt);
    OffsetRect(&to, pt.x, pt.y);

    memset(&src, 0, sizeof src);
    memset(&dst, 0, sizeof dst);
    src.dwSize = dst.dwSize = sizeof src;
    if (primary_surface->lpVtbl->Lock(primary_surface, &to, &dst, 1, NULL))
        return;
    if (source->lpVtbl->Lock(source, &from, &src, 1, NULL)) {
        primary_surface->lpVtbl->Unlock(primary_surface, dst.lpSurface);
        return;
    }
    out = dst.lpSurface;
    in = src.lpSurface;
    for (i = 0; i < h; i++) {
        expand_video_pixels(out, in, w);
        out += dst.lPitch >> 1;
        in += src.lPitch;
    }
    source->lpVtbl->Unlock(source, src.lpSurface);
    primary_surface->lpVtbl->Unlock(primary_surface, dst.lpSurface);
}
#endif
int __cdecl read_movie(FILE *file, void *buffer, unsigned size)
{
    if (size == fread(buffer, 1, size, file))
        return 1;
    return 0;
}

void *__cdecl alloc_movie(unsigned size)
{
    return malloc(size);
}

void __cdecl free_movie(void *ptr)
{
    free(ptr);
}

void finish_init(int show_flic)
{
    GAME_STATE.game_state = 8;
    finish_pending = 1;
    skip_flic = !show_flic;
}

void finish_action(void)
{
    if (finish_pending) {
        finish_pending = 0;
        traversal_finit();
        if (!skip_flic)
            finish_start_flic();
    }
    if (skip_flic || finish_run_flic()) {
        if (!skip_flic)
            finish_end_flic();
        play_end_movie();
        skip_flic = 1;
        options_init(1);
    }
}

void finish_finit(void)
{
    if (!skip_flic)
        finish_end_flic();
    memblock_reset_level();
}

/* Preserve the original source lines for the allocation diagnostics. */





























































































void finish_start_flic(void)
{
    FILE *f;
    byte *data, *p;
    int remaining, n, progress;
    byte *sample;

    f = mdk_fopen_cd("MISC\\FLIC\\MDKEND.FLC", "rb");
    if (!f)
        return;
    memset(&finish_flic, 0, sizeof finish_flic);
    fseek(f, 0, SEEK_END);
    finish_flic.length = ftell(f);
    fseek(f, 0, SEEK_SET);
    data = memblock_level(finish_flic.length);
    p = data;
    remaining = finish_flic.length;
    while (remaining > 0) {
        n = remaining;
        if (n > END_FLIC_BLOCK_BYTES)
            n = END_FLIC_BLOCK_BYTES;
        fread(p, n, 1, f); /* Even a short read advances progress by the requested count. */
        p += n;
        remaining -= n;
        progress = (finish_flic.length - remaining) * 400.0f / finish_flic.length + 100;
        gf_fillrect(3, 100, 340, progress, 350);
        gf_rect(4, 100, 340, 500, 350);
        end_frame();
    }
    fclose(f);
    binfile_init_level("MISC\\FINISH.BNI");
    binfile_get_raw("EXPLODE1", &sample);
    end_sounds[EXPLODE] = SOUND_Load("EXPLODE1", (Wave *)sample, 32767, 0);
    binfile_get_raw("DROP", &sample);
    end_sounds[DROP] = SOUND_Load("DROP", (Wave *)sample, 32767, 0);
    binfile_get_raw("FLYBY", &sample);
    end_sounds[FLYBY] = SOUND_Load("FLYBY", (Wave *)sample, 32767, 0);
    binfile_get_raw("ENDEXP", &sample);
    end_sounds[ENDEXP] = SOUND_Load("", (Wave *)sample, 32767, 0);
    binfile_get_raw("DOGSHIP", &sample);
    end_sounds[DOGSHIP] = SOUND_Load("DOGSHIP", (Wave *)sample, 32767, 1);

    flic_frame = 0;
    if (FLIC_OpenMem(data, &finish_flic, 0) >= 0) {
        finish_pixels = memblock_level(600 * 360);
        memset(finish_pixels, 0, 600 * 360);
        finish_flic.pixels = finish_pixels;
        finish_flic.pitch = 600;
        gfx_fadeout(4);
        start_frame();
        end_frame();
        fliclut = MemAllocMsg(768, "fliclut", SOURCE, __LINE__);
    } else {
        finish_pixels = NULL;
    }
}

void flash_palette(byte *palette, float amount)
{
    byte rgb[768], *out = rgb;
    int i, add = amount * 255;
    for (i = 0; i < 768; i++) {
        if (*palette + add > 255)
            *out = 255;
        else
            *out = *palette + add;
        out++;
        palette++;
    }
    write_palette(0, 256, rgb);
}

int finish_run_flic(void)
{
    float amount;
    if (!finish_pixels || FLIC_IsDone(&finish_flic))
        return 1;
    if (flic_frame == FLASH_START_FRAME) {
        read_palette(fliclut);
        pause_time = 0;
    }
    if (flic_frame >= FLASH_START_FRAME && flic_frame < FLASH_PEAK_FRAME) {
        amount = (flic_frame - FLASH_START_FRAME) * (1.0f / 23);
        flash_palette(fliclut, amount);
    }
    if (flic_frame == FLASH_PEAK_FRAME) {
        if (!pause_time) {
            pause_time = 30;
            flash_palette(fliclut, 1);
        }
        pause_time -= g_timing.ticks;
        if (pause_time > 0) {
            timer_frame();
            return 0;
        }
        pause_time = 0;
    }
    if (flic_frame >= FLASH_PEAK_FRAME && flic_frame <= FLASH_END_FRAME) {
        amount = (FLASH_END_FRAME - flic_frame) * (1.0f / 28);
        flash_palette(fliclut, amount);
    }
    if (flic_frame == 1)
        SOUND_SpotEffectDup(end_sounds[DOGSHIP]);
    if (flic_frame == 186 || flic_frame == 196)
        SOUND_SpotEffectDup(end_sounds[EXPLODE]);
    if (flic_frame == 129)
        SOUND_SpotEffectDup(end_sounds[DROP]);
    if (flic_frame == 133)
        SOUND_SpotEffectDup(end_sounds[FLYBY]);
    if (flic_frame == 194)
        SOUND_SpotEffectDup(end_sounds[ENDEXP]);
    if (flic_frame == 188)
        SOUND_StopOne(end_sounds[DOGSHIP]);
    FLIC_NextFrame(&finish_flic);
    flic_frame++;
    showBitmap(finish_pixels);
    end_frame();
    timer_frame();
    return 0;
}

void finish_movie_only(void)
{
    play_end_movie();
}



























void finish_end_flic(void)
{
    if (finish_pixels) {
        FLIC_Close(&finish_flic);
        FLIC_FreeTempMemory();
        finish_pixels = NULL;
        gfx_fadeout(4);
        if (fliclut)
            mem_free(fliclut, SOURCE, __LINE__);
        fliclut = NULL;
    }
    binfile_finit();
    memblock_reset_level();
}
#ifndef MDK_NATIVE  /* The original movie loop dispatches Win32 messages. */
void play_end_movie(void)
{
    MSG msg;
    FILE *file = mdk_fopen_cd("MISC\\FLIC\\MDKBZK.MVE", "rb");
    if (!file) {
        debug_error("Cannot open movie file");
        return;
    }
    clearVideo();
    movie_memory(alloc_movie, free_movie);
    movie_frame(show_movie_frame);
    movie_io(read_movie);
    movie_palette(set_movie_palette);
    movie_mode(640, 480, 640, 0, 0, 0, 0, 0, 0);
    movie_sound(direct_sound);
    movie_video(direct_draw);
    rmprepmovie(file, -1, -1, 0);
    for (;;) {
        if (!PeekMessageA(&msg, NULL, 0, 0, 0)) {
            if (rmstepmovie())
                PostQuitMessage(0);
        } else {
            if (!GetMessageA(&msg, NULL, 0, 0))
                break;
            TranslateMessage(&msg);
            DispatchMessageA(&msg);
        }
    }
    fclose(file);
    rmendmovie();
    clearVideo();
    resetPalette();
}
#endif
