#ifndef MDK_DDRAW_SURFACE_H
#define MDK_DDRAW_SURFACE_H

#include "win_api.h"

#include "ddraw_types.h"
typedef struct { DWORD low, high; } ColorKey;
typedef struct { DWORD caps; } SurfaceCaps;
typedef struct Surface Surface;


/* Original DirectDraw surface interface, with slots reserved for unused methods. */
typedef struct {
    DWORD size, effects, rop, dd_rop, rotation;
    DWORD z_op, z_low, z_high, z_base, z_dest_bits, z_dest;
    DWORD z_src_bits, z_src, alpha_edge_bits, alpha_edge, reserved;
    DWORD alpha_dest_bits, alpha_dest, alpha_src_bits, alpha_src;
    DWORD fill_color;
    ColorKey dest_key, src_key;
} BltFx;



typedef struct {
    void (WINAPI *before_release[2])(void);
    DWORD (WINAPI *Release)(Surface *);
    void (WINAPI *before_blt[2])(void);
    HRESULT (WINAPI *Blt)(Surface *, RECT *, Surface *, RECT *, DWORD, BltFx *);
    void (WINAPI *before_flip[5])(void);
    HRESULT (WINAPI *Flip)(Surface *, Surface *, DWORD);
    HRESULT (WINAPI *GetAttachedSurface)(Surface *, SurfaceCaps *, Surface **);
    void (WINAPI *before_pixel_format[8])(void);
    HRESULT (WINAPI *GetPixelFormat)(Surface *, PixelFormat *);
    void (WINAPI *before_is_lost[2])(void);
    HRESULT (WINAPI *IsLost)(Surface *);
    HRESULT (WINAPI *Lock)(Surface *, RECT *, SurfaceDesc *, DWORD, void *);
    void (WINAPI *release_dc)(void);
    HRESULT (WINAPI *Restore)(Surface *);
    void (WINAPI *before_unlock[4])(void);
    HRESULT (WINAPI *Unlock)(Surface *, void *);
} SurfaceVtbl;

struct Surface {
    const SurfaceVtbl *lpVtbl;
};

#define DDERR_SURFACELOST 0x887601c2L
#define DDBLT_WAIT 0x01000000UL
#define DDBLT_COLORFILL 0x00000400UL
#define DDLOCK_WAIT 1
#define DDFLIP_WAIT 1

#endif
