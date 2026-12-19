/* Shared movie state from mdk_recon play/st4.c. */
#include "mve_internal.h"
#include "mve_player.h"


int movie_video_flags = 0;
unsigned movie_display_mode = 4;
short movie_dpcm_delta[256] = {
    0, 1, 2, 3, 4, 5, 6, 7,
    8, 9, 10, 11, 12, 13, 14, 15,
    16, 17, 18, 19, 20, 21, 22, 23,
    24, 25, 26, 27, 28, 29, 30, 31,
    32, 33, 34, 35, 36, 37, 38, 39,
    40, 41, 42, 43, 47, 51, 56, 61,
    66, 72, 79, 86, 94, 102, 112, 122,
    133, 145, 158, 173, 189, 206, 225, 245,
    267, 292, 318, 348, 379, 414, 452, 493,
    538, 587, 640, 699, 763, 832, 908, 991,
    1081, 1180, 1288, 1405, 1534, 1673, 1826, 1993,
    2175, 2373, 2590, 2826, 3084, 3365, 3672, 4008,
    4373, 4772, 5208, 5683, 6202, 6767, 7385, 8059,
    8794, 9597, 10472, 11428, 12471, 13609, 14851, 16206,
    17685, 19298, 21060, 22981, 25078, 27367, 29864, 32589,
    -29973, -26728, -23186, -19322, -15105, -10503, -5481, -1,
    1, 1, 5481, 10503, 15105, 19322, 23186, 26728,
    29973, -32589, -29864, -27367, -25078, -22981, -21060, -19298,
    -17685, -16206, -14851, -13609, -12471, -11428, -10472, -9597,
    -8794, -8059, -7385, -6767, -6202, -5683, -5208, -4772,
    -4373, -4008, -3672, -3365, -3084, -2826, -2590, -2373,
    -2175, -1993, -1826, -1673, -1534, -1405, -1288, -1180,
    -1081, -991, -908, -832, -763, -699, -640, -587,
    -538, -493, -452, -414, -379, -348, -318, -292,
    -267, -245, -225, -206, -189, -173, -158, -145,
    -133, -122, -112, -102, -94, -86, -79, -72,
    -66, -61, -56, -51, -47, -43, -42, -41,
    -40, -39, -38, -37, -36, -35, -34, -33,
    -32, -31, -30, -29, -28, -27, -26, -25,
    -24, -23, -22, -21, -20, -19, -18, -17,
    -16, -15, -14, -13, -12, -11, -10, -9,
    -8, -7, -6, -5, -4, -3, -2, -1,
};
IDirectDraw *movie_direct_draw = 0;
int movie_timer_started = 0;
int movie_drop_frame = 0;
int movie_previous_frame_dropped = 0;
IDirectSound *movie_direct_sound = 0;
IDirectSoundBuffer *movie_sound_buffer = 0;
IDirectDrawSurface *movie_surface = 0;
IDirectDrawSurface *movie_previous_surface = 0;
MovieShow movie_show_callback;
int movie_mode_initialized = 1;
int movie_current_mode = 0;
MoviePalette movie_palette_callback;
int movie_held = 0;
int movie_prepared = 0;

MovieAlloc movie_alloc;
MovieFree movie_free;
MovieRead movie_read;
MovieBuffer movie_input_buffer;
void *movie_stream;
MovieChunkHeader movie_chunk;
byte *movie_chunk_data;
unsigned movie_chunk_offset;
MovieControl movie_control;
int movie_dst_x;
int movie_dst_y;
unsigned movie_track_mask;
unsigned movie_frames_shown;
unsigned movie_frames_dropped;
unsigned movie_clock_period;
unsigned movie_clock_deadline;

MovieSoundCaps movie_audio_caps;
unsigned movie_audio_stereo;
unsigned movie_audio_16bit;
unsigned movie_audio_compressed;
DWORD movie_audio_packet_bytes;
DWORD movie_audio_positions[MOVIE_AUDIO_QUEUE_LENGTH];
unsigned movie_audio_read_index;
unsigned movie_audio_write_index;
DWORD movie_audio_write_pos;

unsigned movie_screen_width;
unsigned movie_screen_height;
unsigned movie_display_width;
unsigned movie_display_height;
unsigned movie_display_pitch;
unsigned movie_screen_segment;
unsigned movie_bank_aperture;
unsigned movie_bank_window;
unsigned movie_bank_overlap;
unsigned movie_bank_size;
unsigned movie_banks_per_window;
void (*movie_bank_callback)(void);
void (*movie_bank_switch)(unsigned);
unsigned movie_display_59a8c0;

void *movie_decoder_buffer;
byte movie_blocks_wide;
byte movie_blocks_high;
byte movie_field_count;
int movie_high_color;
unsigned movie_width_bytes;
unsigned movie_height;
unsigned movie_last_block_offset;
unsigned movie_block_rows_bytes;
unsigned movie_block_skip_bytes;
byte *movie_pixels;
byte *movie_previous_pixels;

unsigned movie_change_width_bytes;
unsigned movie_change_x_bytes;
unsigned movie_change_y;
unsigned movie_change_rows;
unsigned short movie_pixel_translation[256];
byte movie_palette_data[256][3];
byte movie_gradient_palette[256][3];
