#ifndef MVE_PLAYER_H
#define MVE_PLAYER_H

/* Win32 ABI declarations for the legacy SDK calls used here. */
typedef unsigned long DWORD;
typedef long HRESULT;
typedef struct MovieRect MovieRect;
typedef struct IDirectDrawSurface IDirectDrawSurface;
typedef struct IDirectSoundBuffer IDirectSoundBuffer;
typedef void (__stdcall *MovieComSlot)(void);

__declspec(dllimport) DWORD __stdcall timeGetTime(void);
__declspec(dllimport) DWORD __stdcall GetLastError(void);
__declspec(dllimport) int __stdcall VirtualProtect(void *, DWORD, DWORD, DWORD *);

typedef struct MovieColorKey {
    DWORD low, high;
} MovieColorKey;

typedef struct MoviePixelFormat {
    DWORD size, flags, fourCC, bitCount;
    DWORD redMask, greenMask, blueMask, alphaMask;
} MoviePixelFormat;

/* The movie library has its own subset of DirectDraw and DirectSound declarations for its compiler and
 * ABI. */
typedef struct DDSURFACEDESC {
    DWORD dwSize, flags, height, width;
    long pitch;
    DWORD backBufferCount, depth, alphaDepth, reserved;
    void *lpSurface;
    MovieColorKey destOverlay, destBlt, srcOverlay, srcBlt;
    MoviePixelFormat format;
    DWORD caps;
} DDSURFACEDESC;

typedef struct MovieSurfaceVtable {
    MovieComSlot QueryInterface, AddRef;
    DWORD (__stdcall *Release)(IDirectDrawSurface *);
    MovieComSlot AddAttachedSurface, AddOverlayDirtyRect, Blt, BltBatch, BltFast;
    MovieComSlot DeleteAttachedSurface, EnumAttachedSurfaces, EnumOverlayZOrders;
    MovieComSlot Flip, GetAttachedSurface, GetBltStatus, GetCaps, GetClipper;
    MovieComSlot GetColorKey, GetDC, GetFlipStatus, GetOverlayPosition, GetPalette;
    MovieComSlot GetPixelFormat, GetSurfaceDesc, Initialize, IsLost;
    HRESULT (__stdcall *Lock)(IDirectDrawSurface *, MovieRect *, DDSURFACEDESC *, DWORD, void *);
    MovieComSlot ReleaseDC, Restore, SetClipper, SetColorKey, SetOverlayPosition, SetPalette;
    HRESULT (__stdcall *Unlock)(IDirectDrawSurface *, void *);
} MovieSurfaceVtable;

struct IDirectDrawSurface {
    const MovieSurfaceVtable *lpVtbl;
};

typedef struct MovieDrawVtable {
    MovieComSlot QueryInterface, AddRef, Release, Compact, CreateClipper, CreatePalette;
    HRESULT (__stdcall *CreateSurface)(IDirectDraw *, DDSURFACEDESC *, IDirectDrawSurface **, void *);
} MovieDrawVtable;

struct IDirectDraw {
    const MovieDrawVtable *lpVtbl;
};

#pragma pack(1)
typedef struct MovieWaveFormat {
    unsigned short formatTag, channels;
    DWORD samplesPerSecond, bytesPerSecond;
    unsigned short blockAlign, bitsPerSample, extraSize;
} MovieWaveFormat;
#pragma pack()

typedef struct MovieSoundDesc {
    DWORD size, flags, bufferBytes, reserved;
    MovieWaveFormat *format;
} MovieSoundDesc;

typedef struct MovieSoundCaps {
    DWORD size, flags, bufferBytes, unlockRate, cpuOverhead;
} MovieSoundCaps;

typedef struct MovieSoundVtable {
    MovieComSlot QueryInterface, AddRef, Release;
    HRESULT (__stdcall *CreateSoundBuffer)(IDirectSound *, MovieSoundDesc *, IDirectSoundBuffer **, void *);
} MovieSoundVtable;

struct IDirectSound {
    const MovieSoundVtable *lpVtbl;
};

typedef struct MovieSoundBufferVtable {
    MovieComSlot QueryInterface, AddRef;
    DWORD (__stdcall *Release)(IDirectSoundBuffer *);
    HRESULT (__stdcall *GetCaps)(IDirectSoundBuffer *, MovieSoundCaps *);
    HRESULT (__stdcall *GetCurrentPosition)(IDirectSoundBuffer *, DWORD *, DWORD *);
    MovieComSlot GetFormat, GetVolume, GetPan, GetFrequency;
    HRESULT (__stdcall *GetStatus)(IDirectSoundBuffer *, DWORD *);
    MovieComSlot Initialize;
    HRESULT (__stdcall *Lock)(IDirectSoundBuffer *, DWORD, DWORD, void **, DWORD *, void **, DWORD *, DWORD);
    HRESULT (__stdcall *Play)(IDirectSoundBuffer *, DWORD, DWORD, DWORD);
    HRESULT (__stdcall *SetCurrentPosition)(IDirectSoundBuffer *, DWORD);
    MovieComSlot SetFormat, SetVolume, SetPan, SetFrequency;
    HRESULT (__stdcall *Stop)(IDirectSoundBuffer *);
    HRESULT (__stdcall *Unlock)(IDirectSoundBuffer *, void *, DWORD, void *, DWORD);
} MovieSoundBufferVtable;

struct IDirectSoundBuffer {
    const MovieSoundBufferVtable *lpVtbl;
};

#define PAGE_EXECUTE_READWRITE 0x40
#define DD_OK 0
#define DSDESC_PLAYBACK_FLAGS 0xe0
#define DSBSTATUS_PLAYING 1
#define DSBPLAY_LOOPING 1
#define IDirectSoundBuffer_Stop(p) ((p)->lpVtbl->Stop(p))
#define IDirectSoundBuffer_Release(p) ((p)->lpVtbl->Release(p))
#define IDirectDrawSurface_Lock(p, r, d, f, e) ((p)->lpVtbl->Lock(p, r, d, f, e))
#define IDirectDrawSurface_Unlock(p, m) ((p)->lpVtbl->Unlock(p, m))
#define IDirectDrawSurface_Release(p) ((p)->lpVtbl->Release(p))

#include <string.h>

typedef int (__cdecl *MovieControl)(void);
typedef int (__cdecl *MovieOpcodeHandler)(unsigned, unsigned, const byte *);

typedef struct MovieOpcode {
    unsigned short size;
    byte kind, version;
} MovieOpcode;

typedef struct MovieContext {
    MovieOpcodeHandler handle_opcode;
    MovieRead read;
    MovieBuffer input;
    void *stream;
    MovieChunkHeader chunk;
    byte *data;
    unsigned offset;
    IDirectDrawSurface *surface, *previous_surface;
    void *decoder_buffer;
    byte *pixels, *previous_pixels;
    byte blocks_wide, blocks_high, field_count;
    int high_color;
    unsigned width_bytes, height, last_block_offset;
    unsigned block_rows_bytes, block_skip_bytes;
} MovieContext;

enum MovieOpcodeKind {
    MVE_END_STREAM, MVE_END_CHUNK, MVE_CREATE_TIMER, MVE_INIT_AUDIO,
    MVE_START_AUDIO, MVE_INIT_VIDEO, MVE_VIDEO_UNMAPPED, MVE_SHOW_FRAME,
    MVE_SOUND_DATA, MVE_SOUND_SILENCE, MVE_CHANGE_MODE, MVE_GRADIENT,
    MVE_PALETTE, MVE_PACKED_PALETTE, MVE_SKIP_MAP, MVE_DECODE_MAP,
    MVE_VIDEO_WITH_SKIP_MAP, MVE_VIDEO_PACKED
};

enum { MOVIE_AUDIO_QUEUE_LENGTH = 60 };

extern int movie_prepared, movie_held, movie_decoder_unprotected;
extern int movie_dst_x, movie_dst_y;
extern unsigned movie_track_mask;
extern void *movie_stream;
extern MovieChunkHeader movie_chunk;
extern byte *movie_chunk_data;
extern unsigned movie_chunk_offset;
extern unsigned movie_width_bytes, movie_height, movie_change_y, movie_change_width_bytes;
extern unsigned movie_change_x_bytes, movie_display_59a8c0, movie_last_block_offset, movie_change_rows;
extern unsigned movie_block_rows_bytes, movie_block_skip_bytes, movie_display_mode;
extern unsigned movie_screen_width, movie_screen_height;
extern byte movie_blocks_wide, movie_blocks_high, movie_field_count;
extern void (__cdecl *movie_bank_switch)(unsigned);
extern MovieShow movie_show_callback;
extern int movie_drop_frame, movie_previous_frame_dropped;
/* The SetFilePointer thunk marks the end of the decoder range. Only its address is used. */
extern byte set_file_pointer_thunk[];
extern IDirectSoundBuffer *movie_sound_buffer;
extern DWORD movie_audio_packet_bytes;
extern MovieSoundCaps movie_audio_caps;
extern unsigned movie_audio_stereo, movie_audio_16bit, movie_audio_compressed;
extern DWORD movie_audio_positions[MOVIE_AUDIO_QUEUE_LENGTH];
extern unsigned movie_audio_write_index, movie_audio_read_index;
extern DWORD movie_audio_write_pos;
extern IDirectDrawSurface *movie_surface, *movie_previous_surface;
extern byte *movie_pixels, *movie_previous_pixels;
extern void *movie_decoder_buffer;
extern int movie_high_color;
extern byte movie_palette_data[256][3], movie_gradient_palette[256][3];

extern void __cdecl movie_decode_tables(void);
extern void __cdecl movie_decode_unmapped(const byte *, unsigned, unsigned, unsigned, unsigned);
extern void __cdecl movie_decode_with_skip_map(const byte *, const byte *, const byte *,
    unsigned, unsigned, unsigned, unsigned);
extern void __cdecl movie_decode_packed(const byte *, const byte *, unsigned, unsigned, unsigned, unsigned);
extern void __cdecl movie_decode_packed_scaled(const byte *, const byte *, unsigned, unsigned, unsigned, unsigned);
extern void __cdecl movie_decode_packed_hicolor(const byte *, const byte *, unsigned, unsigned, unsigned, unsigned);
extern void __cdecl movie_decode_palette(const byte *);
extern void __cdecl movie_present_mapped(byte *, unsigned, unsigned, unsigned, unsigned, unsigned,
    unsigned, int, int, unsigned);
extern unsigned __cdecl movie_decode_dpcm_mono(void *, const byte *, unsigned, unsigned);
extern unsigned __cdecl movie_decode_dpcm_stereo(void *, const byte *, unsigned, unsigned);

int __cdecl movie_set_graphics_mode(short mode);
int __cdecl movie_read_header(void *stream);
byte *__cdecl movie_read_bytes(unsigned size);
byte *__cdecl movie_reserve_buffer(MovieBuffer *buffer, unsigned size);
byte *__cdecl movie_next_chunk(void);
void __cdecl movie_make_decoder_writable(void);
int __cdecl movie_hold(void);
int __cdecl movie_timer_tick(void);
void __cdecl movie_stop_audio(void);
void __cdecl movie_start_timer(unsigned period);
void __cdecl movie_release_audio(void);
void __cdecl movie_end_timer(void);
void __cdecl movie_end_audio(void);
void __cdecl movie_release_surfaces(void);
void __cdecl movie_finish_playback(void);
int __cdecl movie_configure_timer(unsigned rate, unsigned subdivision);
int __cdecl movie_configure_audio(unsigned lead, unsigned bufferBytes, unsigned stereo,
    unsigned rate, unsigned sixteenBit, unsigned compressed);
void __cdecl movie_sample_clock(void);
void __cdecl movie_sync_audio(void);
int __cdecl movie_wait_for_clock(unsigned adjustment);
void __cdecl movie_queue_audio(const byte *data, DWORD size);
unsigned __cdecl movie_write_audio(byte *output, const byte **source, unsigned size,
    unsigned predictor, int first);
void __cdecl movie_resume_noop(void);
int __cdecl movie_configure_video(unsigned blocksWide, unsigned blocksHigh, unsigned fields, int highColor);
int __cdecl movie_lock_surfaces(void);
void __cdecl movie_unlock_surfaces(void);
void __cdecl movie_swap_surfaces(void);
void __cdecl movie_present(int x, int y, unsigned field);
void __cdecl movie_present_noop(int x, int y, const byte *skipMap);
void __cdecl movie_apply_palette(unsigned first, unsigned count);
void __cdecl movie_apply_gradient(unsigned first, unsigned count);
void __cdecl movie_build_gradient(int baseRed, int rowsRed, int colsRed,
    int baseGreen, int rowsGreen, int colsGreen);
void __cdecl movie_load_palette(const byte *colors, unsigned first, unsigned count);
void __cdecl movie_load_context(const MovieContext *context);
void __cdecl movie_save_context(MovieContext *context);
void __cdecl movie_close_context(MovieContext *context);

#endif
