#ifndef MDK_DDRAW_PC_H
#define MDK_DDRAW_PC_H

#include "win_api.h"

#include "ddraw_surface.h"
typedef struct DirectDraw DirectDraw;
typedef struct DirectDraw2 DirectDraw2;

typedef struct DrawPalette DrawPalette;
typedef struct { DWORD part1; unsigned short part2, part3; unsigned char part4[8]; } DrawGUID;



/* DirectX 3 capabilities record. */
#pragma pack(1)
typedef struct {
    DWORD dwSize, dwCaps;
    DWORD before_video_memory[13];
    DWORD dwVidMemTotal, dwVidMemFree;
    DWORD remaining_caps[62];
} DrawCaps;
#pragma pack()

typedef int (WINAPI *DrawEnumerateProc)(DrawGUID *, char *, char *, void *);

typedef struct {
    HRESULT (WINAPI *QueryInterface)(DirectDraw *, const DrawGUID *, void **);
    DWORD (WINAPI *AddRef)(DirectDraw *);
    DWORD (WINAPI *Release)(DirectDraw *);
    void (WINAPI *before_create_surface[3])(void);
    HRESULT (WINAPI *CreateSurface)(DirectDraw *, SurfaceDesc *, Surface **, void *);
    void (WINAPI *before_flip_to_gdi[3])(void);
    HRESULT (WINAPI *FlipToGDISurface)(DirectDraw *);
    HRESULT (WINAPI *GetCaps)(DirectDraw *, DrawCaps *, DrawCaps *);
    void (WINAPI *before_set_cooperative_level[8])(void);
    HRESULT (WINAPI *SetCooperativeLevel)(DirectDraw *, HWND, DWORD);
    HRESULT (WINAPI *SetDisplayMode)(DirectDraw *, DWORD, DWORD, DWORD);
} DirectDrawVtbl;

typedef struct {
    void (WINAPI *before_release[2])(void);
    DWORD (WINAPI *Release)(DirectDraw2 *);
} DirectDraw2Vtbl;

typedef struct {
    void (WINAPI *before_release[2])(void);
    DWORD (WINAPI *Release)(DrawPalette *);
} DrawPaletteVtbl;



struct DirectDraw { const DirectDrawVtbl *lpVtbl; };
struct DirectDraw2 { const DirectDraw2Vtbl *lpVtbl; };

struct DrawPalette { const DrawPaletteVtbl *lpVtbl; };

HRESULT WINAPI DirectDrawCreate(DrawGUID *, DirectDraw **, void *);
HRESULT WINAPI DirectDrawEnumerateA_thunk(DrawEnumerateProc, void *);
WINIMPORT void *WINAPI CreateFontA(int, int, int, int, int, DWORD, DWORD,
    DWORD, DWORD, DWORD, DWORD, DWORD, DWORD, const char *);

#define DDCAPS_NOHARDWARE 0x02000000UL
#define DDSCL_FULLSCREEN 1
#define DDSCL_NORMAL 8
#define DDSCL_EXCLUSIVE 0x10
#define DDSCL_NOWINDOWCHANGES 0x04
#define DDSCL_ALLOWMODEX 0x40
#define DDSD_CAPS 1
#define DDSD_BACKBUFFERCOUNT 0x20
#define DDSCAPS_BACKBUFFER 4
#define DDSCAPS_COMPLEX 8
#define DDSCAPS_FLIP 0x10
#define DDSCAPS_PRIMARYSURFACE 0x200
#define DDSCAPS_SYSTEMMEMORY 0x800
#define DDSCAPS_VIDEOMEMORY 0x4000
#define DDSCAPS_3DDEVICE 0x2000

/* Display driver capability used by the performance test. */
#define DDCAPS_BANKSWITCHED 0x08000000

#endif
