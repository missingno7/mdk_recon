#ifndef MDK_DDRAW_TYPES_H
#define MDK_DDRAW_TYPES_H

#include "win_api.h"

typedef long HRESULT;

/* Formats reported in texture_formats by the Direct3D device. */
#define FORMAT_PALETTE8 1
#define FORMAT_RGB565 2
#define FORMAT_RGB555 4
#define FORMAT_ARGB1555 8
#define FORMAT_ARGB4444 16

/* Renderer options used when creating and submitting textures. */
#define OPT_BILINEAR 1
#define OPT_SMOOTH_STREAM 2
#define OPT_TEXTURE_ALPHA 4
#define OPT_D3D_ERRORS 8
#define OPT_STIPPLED_ALPHA 0x10
#define OPT_BLENDED_ALPHA 0x20
#define OPT_SUBPIXEL 0x40
#define OPT_KURT_TEXTURE 0x10000
#define OPT_SCREEN_FADES 0x20000

typedef struct {
    DWORD size, flags, four_cc, bits, red_mask, green_mask, blue_mask, alpha_mask;
} PixelFormat;
typedef struct {
    DWORD size, flags, height, width;
    long pitch;
    DWORD back_buffers, mipmaps, alpha_bits, reserved;
    void *pixels;
    DWORD color_keys[8];
    PixelFormat pixel_format;
    DWORD caps;
} SurfaceDesc;

#endif
