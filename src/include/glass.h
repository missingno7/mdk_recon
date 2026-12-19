#ifndef MDK_GLASS_H
#define MDK_GLASS_H

#include "mdk.h"

#pragma pack(1)
typedef struct { byte b, g, r, a; } RenderColor;
typedef struct { byte blue, green, red, alpha; } TestColor;
typedef struct { byte r, g, b, flags; } Colour;
typedef struct { byte rgbBlue, rgbGreen, rgbRed, rgbReserved; } RGBQUAD;
typedef union StreamColour {
    unsigned packed;
    byte rgba[4];
} StreamColour;

/* STREAM_init fills six layers of 64. Traversal uses the first nine entries,
 * freefall generates five glass colours, 24 haze levels and eight white blends. */
/* This scratch table serves level glass, flash overlays, the stream and free-fall with different index
 * layouts. */
typedef union {
    StreamColour stream[6 * 64];
    RenderColor diffuse[6 * 64];
    Colour fall[5 + 24 + 8];
    TestColor test[4];
    struct {
        byte glass[4][4], bones_colours[4][4];
        RGBQUAD overlay_colour;
    };
} GlassColours;
#pragma pack()
extern RGBQUAD palette_effect;
extern GlassColours glass_rgba_or_stream_alpha;

#endif
