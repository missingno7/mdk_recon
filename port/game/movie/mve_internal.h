#ifndef MVE_INTERNAL_H
#define MVE_INTERNAL_H

#include "mdk.h"

typedef void *(*MovieAlloc)(unsigned);
typedef void (*MovieFree)(void *);
typedef int (*MovieRead)(void *stream, void *memory, unsigned bytes);
typedef void (*MovieShow)(void *surface, unsigned pitch, unsigned height,
    unsigned x, unsigned y, unsigned width, unsigned rows, int dstX, int dstY);
typedef void (*MoviePalette)(const byte *colors, unsigned first, unsigned count);

typedef struct IDirectSound IDirectSound;
typedef struct IDirectDraw IDirectDraw;

#pragma pack(1)
typedef struct MovieBuffer {
    byte *bytes;
    unsigned capacity, chunk_size;
    int owned;
} MovieBuffer;

typedef struct MovieChunkHeader {
    unsigned short size;
    unsigned short type;
} MovieChunkHeader;

typedef struct MovieFileHeader {
    char magic[20];
    unsigned short marker, version, check;
    MovieChunkHeader firstChunk;
} MovieFileHeader;
#pragma pack()

extern MovieAlloc movie_alloc;
extern MovieFree movie_free;
extern MovieRead movie_read;
extern MovieBuffer movie_input_buffer;
extern IDirectSound *movie_direct_sound;
extern IDirectDraw *movie_direct_draw;
extern int movie_video_flags;
extern int movie_mode_initialized;
extern unsigned movie_clock_period, movie_clock_deadline;
extern int movie_timer_started;
extern unsigned movie_frames_shown, movie_frames_dropped;
extern MoviePalette movie_palette_callback;

void movie_memory(MovieAlloc allocate, MovieFree release);
void movie_io(MovieRead read);
void movie_set_buffer(MovieBuffer *buffer, unsigned size, byte *bytes);
void movie_free_buffer(MovieBuffer *buffer);
void movie_end_input(void);
void movie_sound(IDirectSound *);
void movie_video(IDirectDraw *);
void movie_frame(MovieShow);
void movie_palette(MoviePalette);
void movie_mode(unsigned, unsigned, unsigned, unsigned, unsigned, unsigned, unsigned,
                void (*)(void), void (*)(unsigned));

int rmprepmovie(void *stream, int x, int y, unsigned track);
int rmstepmovie(void);
void rmendmovie(void);

#endif
