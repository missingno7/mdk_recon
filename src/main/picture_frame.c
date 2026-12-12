/* Inferred path: main/picture_frame.c. */
#include <string.h>
#include "materials.h"

static void apply_texture_delta(byte *pixels, byte *control, byte *data);

/* UNRESOLVED: extent 268 != 284 */
void texture_set_frame(matdef *material, int relative, float frame)
{
    int frames = material->opts >> 16;
    byte *bitmap = material->bitmap;
    byte *offsets = bitmap + material->xsize * material->ysize + sizeof(float);
    float current = ((float *)offsets)[-1];
    int changed = 0;
    int target, index;

    if (relative)
        frame += current;
    while (frame < 0)
        frame += frames;
    while (frame >= frames)
        frame -= frames;

    while ((target = (int)frame) != (index = (int)current)) {
        byte *control, *data;

        control = offsets + *(long *)(offsets + index * 4);
        data = offsets + *(long *)(offsets + (index + frames) * 4);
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
