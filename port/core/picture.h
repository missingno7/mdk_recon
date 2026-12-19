/* Paletted pictures stored raw in an archive, such as MDKOPT, the menu background in MISC\OPTIONS.BNI.
 *
 * From mdk_recon src/main/options.c (options_setup_display): the entry starts with the 256-colour palette,
 * 768 bytes of 8-bit red, green and blue; then a 16-bit width and height and the pixels, row by row
 * (option_pixels = option_image + 772). showBitmap draws a 600x360 picture at (20, 60) of the 640x480 screen. */
#ifndef MDK_CORE_PICTURE_H
#define MDK_CORE_PICTURE_H

#include <stddef.h>
#include <stdint.h>

typedef struct {
    const uint8_t *palette;  /* 768 bytes */
    unsigned width, height;
    const uint8_t *pixels;   /* width * height */
} MdkPicture;

int mdk_picture_parse(MdkPicture *picture, const uint8_t *data, size_t size);

#endif
