#ifndef MVE_INTERNAL_H
#define MVE_INTERNAL_H

#include "game.h"
typedef unsigned char byte;

typedef void *(__cdecl *MovieAlloc)(unsigned);
typedef void (__cdecl *MovieFree)(void *);
typedef int (__cdecl *MovieRead)(void *stream, void *memory, unsigned bytes);
typedef void (__cdecl *MovieShow)(void *surface, unsigned pitch, unsigned height,
    unsigned x, unsigned y, unsigned width, unsigned rows, int dstX, int dstY);
typedef void (__cdecl *MoviePalette)(const byte *colors, unsigned first, unsigned count);

typedef struct IDirectSound IDirectSound;
typedef struct IDirectDraw IDirectDraw;

#pragma pack(1)
typedef struct MovieBuffer {
    byte *bytes;
    unsigned capacity;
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

void __cdecl movie_memory(MovieAlloc allocate, MovieFree release);
void __cdecl movie_io(MovieRead read);
void __cdecl movie_set_buffer(MovieBuffer *buffer, unsigned size, byte *bytes);
void __cdecl movie_free_buffer(MovieBuffer *buffer);
void __cdecl movie_end_input(void);
void __cdecl movie_program_vga(byte sync, unsigned vTotal, unsigned vDisplay,
    unsigned vRetrace, unsigned doubleScan, unsigned scanLines, unsigned vBlank,
    unsigned vBlankLength);

int __cdecl rmprepmovie(void *stream, int x, int y, unsigned track);
int __cdecl rmstepmovie(void);
void __cdecl rmendmovie(void);

#endif
