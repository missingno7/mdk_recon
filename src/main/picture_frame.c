/* Inferred path: main/picture_frame.c. */
#include <string.h>
#include "materials.h"

static void apply_texture_delta(byte *pixels, byte *control, byte *data);

/* The pixels are followed by a float frame number, then relative offsets for the control streams and
 * data streams. */
void texture_set_frame(matdef *material, int relative, float frame)
{
    int frames = material->opts >> 16;
    byte *bitmap = material->bitmap;
    int changed = 0;
    int pixels = material->xsize * material->ysize;
    byte *offsets = bitmap + pixels + sizeof(float);
    long *table = (long *)offsets;
    float current = ((float *)offsets)[-1];
    int index, data_index;

    if (relative)
        frame += current;
    while (frame < 0)
        frame += frames;
    while (frame >= frames)
        frame -= frames;

    while ((int)frame != (int)current) {
        byte *control, *data;

        index = (int)current;
        control = offsets + table[index];
        data_index = index + frames;
        data = offsets + table[data_index];
        apply_texture_delta(bitmap, control, data);
        current += 1.0f;
        if (current >= frames)
            current -= frames;
        changed = 1;
    }
    ((float *)offsets)[-1] = frame;
    if (changed) {
        release_texture(material);
        create_texture(material);
    }
}

static void apply_texture_delta(byte *pixels, byte *control, byte *data)
{
    int runs;
    int bytes;

    /* The stream begins with a 16-bit skip and run count. Each run has an 8-bit copy count and skip,
     * measured in four-byte units. */
    pixels += *(unsigned short *)control * 4;
    control += sizeof(unsigned short);
    runs = *(unsigned short *)control;
    control += sizeof(unsigned short);
    while (runs-- > 0) {
        bytes = *control++ * 4;
        memcpy(pixels, data, bytes);
        data += bytes;
        pixels += bytes;
        if (!runs)
            break;
        pixels += *control++ * 4;
    }
}
