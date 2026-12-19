#ifndef MDK_RENDER_TEXTURE_H
#define MDK_RENDER_TEXTURE_H

#include "materials.h"
#include "win_api.h"

#include "ddraw_types.h"

typedef struct {
    DWORD size, effects, rop, dd_rop, rotation, z_op, z_low, z_high, z_base;
    DWORD z_dest_bits, z_dest, z_src_bits, z_src;
    DWORD alpha_edge_bits, alpha_edge, reserved;
    DWORD alpha_dest_bits, alpha_dest, alpha_src_bits, alpha_src;
    DWORD fill;
    DWORD dest_low, dest_high, src_low, src_high;
} BlitEffects;

typedef struct {
    unsigned long first;
    unsigned short second, third;
    byte tail[8];
} RenderGuid;

typedef struct {
    byte red, green, blue, flags;
} PaletteColor;
typedef struct RenderSurface RenderSurface;
typedef struct RenderDDraw RenderDDraw;
typedef struct RenderTexture RenderTexture;
typedef struct RenderPalette RenderPalette;

typedef void (WINAPI *UnusedMethod)(void);
typedef struct {
    long (WINAPI *QueryInterface)(RenderSurface *, const RenderGuid *, void **);
    UnusedMethod AddRef;
    unsigned long (WINAPI *Release)(RenderSurface *);
    UnusedMethod AddAttachedSurface, AddOverlayDirtyRect;
    long (WINAPI *Blt)(RenderSurface *, RECT *, RenderSurface *, RECT *, DWORD, BlitEffects *);
    UnusedMethod BltBatch, BltFast, DeleteAttachedSurface, EnumAttachedSurfaces;
    UnusedMethod EnumOverlayZOrders, Flip, GetAttachedSurface, GetBltStatus;
    UnusedMethod GetCaps, GetClipper, GetColorKey, GetDC, GetFlipStatus;
    UnusedMethod GetOverlayPosition, GetPalette, GetPixelFormat, GetSurfaceDesc;
    UnusedMethod Initialize, IsLost;
    long (WINAPI *Lock)(RenderSurface *, RECT *, SurfaceDesc *, DWORD, void *);
    UnusedMethod ReleaseDC, Restore, SetClipper;
    long (WINAPI *SetColorKey)(RenderSurface *, DWORD, void *);
    UnusedMethod SetOverlayPosition;
    long (WINAPI *SetPalette)(RenderSurface *, RenderPalette *);
    long (WINAPI *Unlock)(RenderSurface *, void *);
} RenderSurfaceMethods;
struct RenderSurface { const RenderSurfaceMethods *methods; };

typedef struct {
    UnusedMethod QueryInterface, AddRef, Release, Compact, CreateClipper;
    long (WINAPI *CreatePalette)(RenderDDraw *, DWORD, void *, RenderPalette **, void *);
    long (WINAPI *CreateSurface)(RenderDDraw *, SurfaceDesc *, RenderSurface **, void *);
    UnusedMethod DuplicateSurface, EnumDisplayModes, EnumSurfaces, FlipToGDISurface;
    UnusedMethod GetCaps, GetDisplayMode, GetFourCCCodes, GetGDISurface, GetMonitorFrequency;
    UnusedMethod GetScanLine, GetVerticalBlankStatus, Initialize, RestoreDisplayMode;
    UnusedMethod SetCooperativeLevel, SetDisplayMode, WaitForVerticalBlank;
    long (WINAPI *GetAvailableVidMem)(RenderDDraw *, DWORD *, DWORD *, DWORD *);
} RenderDDrawMethods;
struct RenderDDraw { const RenderDDrawMethods *methods; };

typedef struct {
    UnusedMethod QueryInterface, AddRef;
    unsigned long (WINAPI *Release)(RenderTexture *);
    UnusedMethod Initialize;
    long (WINAPI *GetHandle)(RenderTexture *, void *, DWORD *);
    UnusedMethod PaletteChanged;
    long (WINAPI *Load)(RenderTexture *, RenderTexture *);
    long (WINAPI *Unload)(RenderTexture *);
} RenderTextureMethods;
struct RenderTexture { const RenderTextureMethods *methods; };

typedef struct {
    UnusedMethod QueryInterface, AddRef;
    unsigned long (WINAPI *Release)(RenderPalette *);
} RenderPaletteMethods;
struct RenderPalette { const RenderPaletteMethods *methods; };

#pragma pack(1)
typedef struct TextureSlot {
    struct TextureSlot *next, *prev;
    int width, height, options, stride;
    const byte *pixels, *palette;
    float inv_width, inv_height;
    SurfaceDesc desc;
    DWORD handle;
    RenderSurface *surface;
    /* This private COM view uses interface as a field name. SDK headers that define it as a macro cannot
     * be included here. */
    RenderTexture *interface;
    RenderPalette *surface_palette;
    int used_in_scene;
} TextureSlot;
#pragma pack()

extern RenderDDraw *direct_draw;
extern byte texture_palette[256 * 3];
extern int g_sky_wrap_width, g_sky_height;
extern byte *g_sky_pixels;
void convert_palette_rgb32(void *, int, int, const byte *);
void palette_555(void *, int, int, const byte *);
void palette_565(void *, int, int, const byte *);
void palette_444(void *, int, int, const byte *);
const char *d3d_error_string(long);

#endif
