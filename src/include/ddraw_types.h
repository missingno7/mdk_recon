#ifndef MDK_DDRAW_TYPES_H
#define MDK_DDRAW_TYPES_H

#include "win_api.h"

typedef long HRESULT;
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
