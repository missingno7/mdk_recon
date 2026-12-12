#ifndef MDK_PALETTE_WIN32_H
#define MDK_PALETTE_WIN32_H

#include "mdk.h"
#include "win32_abi.h"

/* The DirectDraw 1 COM slots used by this unit. */
typedef struct DirectDraw DirectDraw;
typedef struct DirectDrawSurface DirectDrawSurface;
typedef struct DirectDrawPalette DirectDrawPalette;
typedef DirectDraw *LPDIRECTDRAW;
typedef DirectDrawSurface *LPDIRECTDRAWSURFACE;
typedef DirectDrawPalette *LPDIRECTDRAWPALETTE;
typedef void (__stdcall *ComMethod)(void);

typedef struct {
    byte rgbBlue, rgbGreen, rgbRed, rgbReserved;
} RGBQUAD;
typedef struct {
    byte peRed, peGreen, peBlue, peFlags;
} PALETTEENTRY;

typedef struct {
    ComMethod through_CreateClipper[5];
    long (__stdcall *CreatePalette)(LPDIRECTDRAW, unsigned long, PALETTEENTRY *,
                                    LPDIRECTDRAWPALETTE *, void *);
} DirectDrawVtbl;
typedef struct {
    ComMethod through_SetOverlayPosition[31];
    long (__stdcall *SetPalette)(LPDIRECTDRAWSURFACE, LPDIRECTDRAWPALETTE);
} DirectDrawSurfaceVtbl;
typedef struct {
    ComMethod through_Initialize[6];
    long (__stdcall *SetEntries)(LPDIRECTDRAWPALETTE, unsigned long,
                                 unsigned long, unsigned long, PALETTEENTRY *);
} DirectDrawPaletteVtbl;

struct DirectDraw { const DirectDrawVtbl *lpVtbl; };
struct DirectDrawSurface { const DirectDrawSurfaceVtbl *lpVtbl; };
struct DirectDrawPalette { const DirectDrawPaletteVtbl *lpVtbl; };

WINIMPORT HDC WINAPI GetDC(HWND);
WINIMPORT int WINAPI GetDeviceCaps(HDC, int);
WINIMPORT int WINAPI ReleaseDC(HWND, HDC);

enum {
    RASTERCAPS = 38,
    RC_PALETTE = 0x100,
    DDPCAPS_8BIT = 4,
    DDPCAPS_ALLOW256 = 0x40,
    DD_OK = 0
};

#endif
