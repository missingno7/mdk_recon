#include "mve_internal.h"

extern unsigned movie_screen_width, movie_screen_height;
extern unsigned movie_display_width, movie_display_height, movie_display_pitch;
extern unsigned movie_screen_segment, movie_bank_aperture, movie_bank_overlap;
extern unsigned movie_bank_window, movie_bank_size;
extern void (__cdecl *movie_bank_callback)(void);
extern unsigned movie_banks_per_window;
extern void (__cdecl *movie_bank_switch)(unsigned);
extern MovieShow movie_show_callback;
extern void __cdecl movie_write_vga(byte sync, const byte *registers);
__declspec(dllimport) unsigned long __stdcall timeGetTime(void);

void __cdecl movie_memory(MovieAlloc allocate, MovieFree release)
{
    movie_alloc = allocate;
    movie_free = release;
}

unsigned __cdecl movie_timer_elapsed(void)
{
    if (movie_timer_started)
        return timeGetTime() + movie_clock_deadline;
    return 0;
}

void __cdecl movie_timer_noop(void)
{
}

void __cdecl movie_io(MovieRead read)
{
    movie_read = read;
}

void __cdecl movie_io_buffer(byte *bytes, unsigned size)
{
    movie_set_buffer(&movie_input_buffer, size, bytes);
}

void __cdecl movie_set_buffer(MovieBuffer *buffer, unsigned size, byte *bytes)
{
    if (bytes != 0) {
        movie_free_buffer(buffer);
        buffer->bytes = bytes;
        buffer->capacity = size;
        buffer->owned = 0;
    }
}

void __cdecl movie_free_buffer(MovieBuffer *buffer)
{
    if (buffer->owned && movie_free != 0) {
        movie_free(buffer->bytes);
        buffer->owned = 0;
    }
    buffer->capacity = 0;
}

void __cdecl movie_sound(IDirectSound *sound)
{
    movie_direct_sound = sound;
}

void __cdecl movie_mode(unsigned width, unsigned height, unsigned pitch,
    unsigned segment, unsigned overlap, unsigned window, unsigned bankSize,
    void (__cdecl *bankCallback)(void), void (__cdecl *switchBank)(unsigned))
{
    movie_screen_width = width;
    movie_screen_height = height;
    movie_display_width = width;
    movie_display_height = height;
    movie_display_pitch = pitch;
    if (movie_video_flags & 4)
        movie_display_pitch *= 2;

    movie_screen_segment = segment;
    movie_bank_window = window;
    movie_bank_overlap = overlap;
    movie_bank_aperture = overlap + window;
    movie_bank_size = bankSize;
    movie_bank_callback = bankCallback;
    if (bankSize != 0)
        movie_banks_per_window = window / bankSize;
    else
        movie_banks_per_window = 1;

    movie_mode_initialized = 0;
    movie_bank_switch = switchBank;
}

void __cdecl movie_frame(MovieShow show)
{
    movie_show_callback = show;
}

void __cdecl movie_setup_noop(void)
{
}

void __cdecl movie_palette(MoviePalette palette)
{
    movie_palette_callback = palette;
}

/* These entries program DOS VGA timing. The Windows playback path does not call them. */
void __cdecl movie_set_default_vga_timing(void)
{
    movie_program_vga(0xa7, 420, 350, 370, 0, 0, 0, 0);
}

void __cdecl movie_program_vga(byte sync, unsigned vTotal, unsigned vDisplay,
    unsigned vRetrace, unsigned doubleScan, unsigned scanLines, unsigned vBlank,
    unsigned vBlankLength)
{
    enum { CRTC_REGISTER_COUNT = 28 };
    byte crtc[CRTC_REGISTER_COUNT];
    unsigned displayEnd = vDisplay - 1;
    unsigned blankStart = vBlank + displayEnd;

    crtc[6] = (byte)(vTotal - 2);
    crtc[7] = (byte)((((vTotal - 2) >> 8) & 1) | ((displayEnd >> 7) & 2) |
        ((vRetrace >> 6) & 4) | ((blankStart >> 5) & 8) |
        (((vTotal - 2) >> 4) & 0x20) | ((displayEnd >> 3) & 0x40) | ((vRetrace >> 2) & 0x80));
    crtc[9] = (byte)(((blankStart >> 4) & 0x20) | (doubleScan << 7) | scanLines);
    crtc[0x10] = (byte)vRetrace;
    crtc[0x11] = (byte)((vRetrace + 2) & 0xf);
    crtc[0x12] = (byte)displayEnd;
    crtc[0x15] = (byte)blankStart;
    crtc[0x16] = (byte)(vTotal - vBlankLength - 2);
    movie_write_vga(sync, crtc);
}

typedef struct IDirectDrawSurface IDirectDrawSurface;
typedef struct IDirectSoundBuffer IDirectSoundBuffer;
void __cdecl movie_write_palette(const byte *colors, unsigned first, unsigned count);

IDirectDraw *movie_direct_draw = 0;
int movie_timer_started = 0;
int movie_drop_frame = 0, movie_previous_frame_dropped = 0;
IDirectSound *movie_direct_sound = 0;
IDirectSoundBuffer *movie_sound_buffer = 0;
IDirectDrawSurface *movie_surface = 0, *movie_previous_surface = 0;
MovieShow movie_show_callback = (MovieShow)movie_setup_noop;
int movie_mode_initialized = 1;
int movie_current_mode = 0;
MoviePalette movie_palette_callback = movie_write_palette;
int movie_held = 0, movie_prepared = 0, movie_decoder_unprotected = 0;
