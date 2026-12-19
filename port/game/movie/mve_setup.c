#include "mve_internal.h"

extern unsigned movie_screen_width, movie_screen_height;
extern unsigned movie_display_width, movie_display_height, movie_display_pitch;
extern unsigned movie_screen_segment, movie_bank_aperture, movie_bank_overlap;
extern unsigned movie_bank_window, movie_bank_size;
extern void (*movie_bank_callback)(void);
extern unsigned movie_banks_per_window;
extern void (*movie_bank_switch)(unsigned);
extern MovieShow movie_show_callback;
unsigned time_ms(void);

void movie_memory(MovieAlloc allocate, MovieFree release)
{
    movie_alloc = allocate;
    movie_free = release;
}

unsigned movie_timer_elapsed(void)
{
    if (movie_timer_started)
        return time_ms() + movie_clock_deadline;
    return 0;
}

void movie_timer_noop(void)
{
}

void movie_io(MovieRead read)
{
    movie_read = read;
}

void movie_io_buffer(byte *bytes, unsigned size)
{
    movie_set_buffer(&movie_input_buffer, size, bytes);
}

void movie_set_buffer(MovieBuffer *buffer, unsigned size, byte *bytes)
{
    if (bytes != 0) {
        movie_free_buffer(buffer);
        buffer->bytes = bytes;
        buffer->capacity = size;
        buffer->owned = 0;
    }
}

void movie_free_buffer(MovieBuffer *buffer)
{
    if (buffer->owned && movie_free != 0) {
        movie_free(buffer->bytes);
        buffer->owned = 0;
    }
    buffer->capacity = 0;
}

void movie_sound(IDirectSound *sound)
{
    movie_direct_sound = sound;
}

void movie_mode(unsigned width, unsigned height, unsigned pitch,
    unsigned segment, unsigned overlap, unsigned window, unsigned bankSize,
    void (*bankCallback)(void), void (*switchBank)(unsigned))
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

void movie_frame(MovieShow show)
{
    movie_show_callback = show;
}

void movie_setup_noop(void)
{
}

void movie_palette(MoviePalette palette)
{
    movie_palette_callback = palette;
}
