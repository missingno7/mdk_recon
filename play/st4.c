/* Storage for playbuild only. Addresses below refer to MDKD3D. */
#include "geometry.h"
#include "message.h"
#include "../src/movie/mve_internal.h"
#include "../src/movie/mve_player.h"

/* MAIN.CPP has a short here, but event_loop is the sole PC witness. */
unsigned short fp_mode;
/* FISTP scratch lies outside the fall_3d contribution. */
float inasm_fistp_temp;
/* The other x87 slot is outside main despite its use by event_loop. */
unsigned fp_control;

/* The indexed msg-1 fixup prevents a local proof in message.c. */
MESSAGES msg;
/* One PUBLIC in optdispl cannot independently bind its own readers. */
int display_row;
/* The help screen saves this alone, with no second D39 anchor. */
int previous_mode;
/* The stream texture is the only known PUBLIC between state_scale and timer. */
matdef stream_light;

/* Only DAMP_HandleSliding stores the X component. Its identity is provisional. */
float slide_slope_x;
/* The Y component has the same single-function evidence. */
float slide_slope_y;
/* The angle follows both slopes, with no independent owner witness. */
float slide_heading;

void __cdecl movie_setup_noop(void);
void __cdecl movie_write_palette(const byte *, unsigned, unsigned);

/* 499cc8..499f0c precedes the movie signature. Keep the initialized
 * sequence together until the library member boundaries are known. */
/* Setup, player and context share the flags. */
int movie_video_flags = 0;
/* Player chooses the divisor read by the assembly presenter. */
unsigned movie_display_mode = 4;
/* The decoder imports this signed word table, with no C-side reference. */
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
/* Player creates surfaces and context checks the same interface. */
IDirectDraw *movie_direct_draw = 0;
/* Setup and player both query the timer latch. */
int movie_timer_started = 0;
/* Only player uses this provisional frame latch. */
int movie_drop_frame = 0;
/* Only player consumes the previous drop decision. */
int movie_previous_frame_dropped = 0;
/* Setup supplies the interface used by player. */
IDirectSound *movie_direct_sound = 0;
/* Only player refers to the playback buffer. */
IDirectSoundBuffer *movie_sound_buffer = 0;
/* Player and context exchange the current surface. */
IDirectDrawSurface *movie_surface = 0;
/* Both members also exchange the reference surface. */
IDirectDrawSurface *movie_previous_surface = 0;
/* Setup supplies the cdecl no-op invoked by player until registration. */
MovieShow movie_show_callback = (MovieShow)movie_setup_noop;
/* Setup and player both change the mode latch. */
int movie_mode_initialized = 1;
/* The mode number is still a player-only hypothesis. */
int movie_current_mode = 0;
/* Setup can replace the assembly default used by player. */
MoviePalette movie_palette_callback = movie_write_palette;
/* Only player references the hold latch. */
int movie_held = 0;
/* Only player tests the preparation latch. */
int movie_prepared = 0;
/* Only player checks the decoder protection latch. */
int movie_decoder_unprotected = 0;

/* The movie library's uninitialized externals follow CRT storage.
 * The MSVC profile emits COMMONs, which give no defining section. */

/* Setup registers the allocator. Both context and player call it. */
MovieAlloc movie_alloc;
/* Setup and context both release allocations. */
MovieFree movie_free;
/* Setup sets the reader and context switches it. */
MovieRead movie_read;
/* All three library members use this descriptor. */
MovieBuffer movie_input_buffer;
/* Context and player exchange this handle separately from the input buffer. */
void *movie_stream;
/* Player updates this header and context saves it separately. */
MovieChunkHeader movie_chunk;
/* The opcode loop uses a COMMON pointer with no section anchor. */
byte *movie_chunk_data;
/* The opcode loop alone tracks this cursor. */
unsigned movie_chunk_offset;
/* Registration and invocation are both in player, with no local section. */
MovieControl movie_control;
/* Player prepares and presents X without another member witness. */
int movie_dst_x;
/* Player prepares and presents Y without another member witness. */
int movie_dst_y;
/* Only player selects tracks. */
unsigned movie_track_mask;
/* Player alone counts displayed frames. */
unsigned movie_frames_shown;
/* Player alone counts drops. */
unsigned movie_frames_dropped;
/* Player alone uses the timer period. */
unsigned movie_clock_period;
/* Player advances the deadline queried in setup. */
unsigned movie_clock_deadline;

/* GetCaps fixes the record size, but only player uses it. */
MovieSoundCaps movie_audio_caps;
/* The format flag has only audio configuration and decode sites in player. */
unsigned movie_audio_stereo;
/* Player selects sample width, with no independent section witness. */
unsigned movie_audio_16bit;
/* Only the audio path in player uses the compression flag. */
unsigned movie_audio_compressed;
/* Only player computes and consumes the audio lead. */
DWORD movie_audio_packet_bytes;
/* Both ends of the 60-entry ring are in player. */
DWORD movie_audio_positions[MOVIE_AUDIO_QUEUE_LENGTH];
/* Player alone advances the ring head. */
unsigned movie_audio_read_index;
/* Player alone advances the ring tail. */
unsigned movie_audio_write_index;
/* Only player tracks the output byte offset. */
DWORD movie_audio_write_pos;

/* Setup writes the width used for presentation by player. */
unsigned movie_screen_width;
/* Setup writes the height used for presentation by player. */
unsigned movie_screen_height;
/* This second width has just one store in setup. */
unsigned movie_display_width;
/* This second height has just one store in setup. */
unsigned movie_display_height;
/* Setup scales the pitch read by the assembly presenter. */
unsigned movie_display_pitch;
/* Setup stores a dword and the presenter reads its low byte. */
unsigned movie_screen_segment;
/* Setup computes the aperture used by the assembly bank code. */
unsigned movie_bank_aperture;
/* The setup argument and the decoder's window lack a shared owner record. */
unsigned movie_bank_window;
/* Setup and the decoder share this overlap count. */
unsigned movie_bank_overlap;
/* Setup supplies the bank size read in assembly. */
unsigned movie_bank_size;
/* Setup computes this quotient for the presenter. */
unsigned movie_banks_per_window;
/* The assembly bank calls use the pointer registered in setup. */
void (__cdecl *movie_bank_callback)(void);
/* Setup registers the switch routine called by player. */
void (__cdecl *movie_bank_switch)(unsigned);
/* Player computes the row remainder used by the assembly presenter. */
unsigned movie_display_59a8c0;

/* Only context saves and restores the opaque allocation. */
void *movie_decoder_buffer;
/* Context and player exchange this byte separately from the height. */
byte movie_blocks_wide;
/* The height in blocks has separate player and context references. */
byte movie_blocks_high;
/* Context saves the byte that controls assembly field stepping. */
byte movie_field_count;
/* Context, player and decoder all use this format flag. */
int movie_high_color;
/* Player computes this stride for context and the decoder. */
unsigned movie_width_bytes;
/* Height in pixels is shared by context and player. */
unsigned movie_height;
/* Context preserves this decoder offset computed by player. */
unsigned movie_last_block_offset;
/* Player, context and decoder share the block row increment. */
unsigned movie_block_rows_bytes;
/* Player, context and decoder share the skip distance. */
unsigned movie_block_skip_bytes;
/* All three frame users reference the current pixel pointer. */
byte *movie_pixels;
/* The previous frame pointer is likewise exchanged with context. */
byte *movie_previous_pixels;

/* Decoder publishes a width for player, without a section definition. */
unsigned movie_change_width_bytes;
/* Player and decoder address the horizontal byte offset independently. */
unsigned movie_change_x_bytes;
/* Player reads the decoder's vertical offset. */
unsigned movie_change_y;
/* Both presentation paths consume the decoder's row count. */
unsigned movie_change_rows;
/* Only assembly lookups index this table by an unsigned byte. */
unsigned short movie_pixel_translation[256];
/* Player and assembly update the same table of RGB triples. */
byte movie_palette_data[256][3];
/* One callback argument in player identifies this second palette. */
byte movie_gradient_palette[256][3];
