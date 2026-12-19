/* GIF sub-blocks and LZW dictionary. */
#include <stdio.h>
#include <string.h>

#include "mdkmem.h"
#include "mdkfile.h"
#define ALLOC(n) MemAlloc((n), SOURCE, __LINE__)
#define FREE(p) mem_free((p), SOURCE, __LINE__)



/* When decoding, b[0] counts consumed bits, b[1] indexes the current
 * byte and b[2] is the length of the sub-block at b + 3. */
int gif_get_code(int bits, FILE *file, byte *b)
{
    int n, mask, code;

    if (b[0] > 8 && b[0] != GIF_REFILL_BITS)
        b[0] = GIF_REFILL_BITS;
    if (b[0] == 8) {
        if (b[1] + 1 >= b[2])
            b[0] = GIF_REFILL_BITS;
        else {
            b[0] = 0;
            b[1]++;
        }
    }

    if (b[0] == 255) {
        b[0] = 0;
        b[1] = 0;
        n = fread(b + 2, 1, 1, file);
        if (n != 1)
            return -1;
        if (b[2] == 0)
            return -1;
        n = fread(b + 3, 1, b[2], file);
        if (n != b[2])
            return -1;
    }

    mask = (1 << bits) - 1;
    code = (b[3 + b[1]] >> b[0]) & mask;
    b[0] += bits;
    if (b[0] <= 8)
        return code;

    b[0] -= 8;
    if (b[1] + 1 >= b[2]) {
        b[1] = 0;
        n = fread(b + 2, 1, 1, file);
        if (n != 1)
            return -1;
        if (b[2] == 0)
            return -1;
        n = fread(b + 3, 1, b[2], file);
        if (n != b[2])
            return -1;
    } else
        b[1]++;

    if (b[0] > 8) {
        code |= b[3 + b[1]] << (bits - b[0]);
        b[0] -= 8;
        if (b[1] + 1 >= b[2]) {
            b[1] = 0;
            n = fread(b + 2, 1, 1, file);
            if (n != 1)
                return -1;
            if (b[2] == 0)
                return -1;
            n = fread(b + 3, 1, b[2], file);
            if (n != b[2])
                return -1;
        } else
            b[1]++;
        code |= (b[3 + b[1]] & ((1 << b[0]) - 1)) << (bits - b[0]);
    } else {
        code |= (b[3 + b[1]] & ((1 << b[0]) - 1)) << (bits - b[0]);
    }
    return code;
}

int gif_read(FILE *file, int *x, int *y, int *w, int *h,
             byte **colors, byte **image)
{
    byte buf[260];
    int n, exponent, code;
    int global_count;
    int left, top;
    int local_count, minimum;
    int source, index, bits, clear, next;

    int has_global, sorted;
    byte screen_palette[768];
    byte **start;
    int *length;
    byte *palette, *pixels, *end, *out;

    int width, height, has_local, interlaced;
    /* The demo also decodes screen and extension metadata. */
    int screen_width, screen_height, resolution;
    float aspect;
    int background, disposal, user_input, transparent;
    int delay, transparent_color;



    /* The file wrapper owns the stream. */
    pixels = NULL;

    n = fread(buf, 1, 6, file);
    if (n != 6)
        goto read_error;

    buf[6] = 0;
    if (memcmp(buf, "GIF", 3)) /* Either version suffix is accepted. */
        goto bad_signature;





    start = ALLOC(GIF_CODE_COUNT * sizeof(byte *));
    length = ALLOC(GIF_CODE_COUNT * sizeof(int));
    palette = ALLOC(768);
    if (!start || !length || !palette)
        goto no_memory;

    n = fread(buf, 1, 7, file);
    if (n != 7)
        goto read_error;

    screen_width = *(unsigned short *)buf;
    screen_height = *(unsigned short *)(buf + 2);
    has_global = (buf[4] & 0x80) ? 1 : 0;
    resolution = ((buf[4] & 0x70) >> 4) + 1;
    sorted = (buf[4] & 8) ? 1 : 0;
    exponent = buf[4] & 7;
    global_count = 2;
    while (exponent-- > 0)
        global_count <<= 1;

    background = buf[5];
    aspect = buf[6] == 0 ? 1.0 : (buf[6] + 15) / 64.0;
    memset(screen_palette, 0, sizeof(screen_palette));
    if (has_global)
    {
        n = fread(screen_palette, 3, global_count, file);
        if (n != global_count)
            goto read_error;
    }

    /* Each extension contains length-prefixed sub-blocks. The zero
     * terminator belongs to the extension, not the next block. */
    for (;;)
    {
        n = fread(buf, 1, 1, file);
        if (n != 1)
            goto read_error;

        if (buf[0] == '!')
        {
            n = fread(buf, 1, 1, file);
            if (n != 1)
                goto read_error;

            if (buf[0] == 0xf9)
            {
                /* Graphic control */
                for (;;)
                {
                    n = fread(buf, 1, 1, file);
                    if (n != 1)
                        goto read_error;

                    if (!buf[0])
                        break;

                    n = fread(buf + 1, 1, buf[0], file);
                    if (n != buf[0])
                        goto read_error;

                    disposal = (buf[1] & 0x1c) >> 2;
                    user_input = (buf[1] & 2) ? 1 : 0;
                    transparent = (buf[1] & 1) ? 1 : 0; /* Read transparency metadata without using it. */
                    delay = *(unsigned short *)(buf + 2);
                    transparent_color = buf[4];
                }

            }
            else if (buf[0] == 0xfe)
            {
                /* Comment */
                for (;;)
                {
                    n = fread(buf, 1, 1, file);
                    if (n != 1)
                        goto read_error;

                    if (!buf[0])
                        break;

                    n = fread(buf + 1, 1, buf[0], file);
                    if (n != buf[0])
                        goto read_error;

                    buf[1 + buf[0]] = 0;
                }

            }
            else if (buf[0] == 1)
            {
                /* Plain text */
                n = fread(buf, 1, 1, file);
                if (n != 1)
                    goto read_error;
                n = fread(buf + 1, 1, buf[0], file);
                if (n != buf[0])
                    goto read_error;

                for (;;)
                {
                    n = fread(buf, 1, 1, file);
                    if (n != 1)
                        goto read_error;

                    if (!buf[0])
                        break;

                    n = fread(buf + 1, 1, buf[0], file);
                    if (n != buf[0])
                        goto read_error;

                    buf[1 + buf[0]] = 0;
                }

            }
            else if (buf[0] == 0xff)
            {
                /* Application */
                n = fread(buf, 1, 1, file);
                if (n != 1)
                    goto read_error;
                n = fread(buf + 1, 1, buf[0], file);
                if (n != buf[0])
                    goto read_error;
                buf[9] = 0;

                for (;;)
                {
                    n = fread(buf, 1, 1, file);
                    if (n != 1)
                        goto read_error;

                    if (!buf[0])
                        break;

                    n = fread(buf + 1, 1, buf[0], file);
                    if (n != buf[0])
                        goto read_error;
                }
            }
        }
        else if (buf[0] == ',')
        {
            /* Image descriptor */
            n = fread(buf + 1, 1, 9, file);
            if (n != 9)
                goto read_error;
            /* The little-endian descriptor words may be unaligned in the file buffer. */
            left = *(unsigned short *)(buf + 1);
            top = *(unsigned short *)(buf + 3);
            width = *(unsigned short *)(buf + 5);
            height = *(unsigned short *)(buf + 7);

            has_local = (buf[9] & 0x80) ? 1 : 0;
            interlaced = (buf[9] & 0x40) ? 1 : 0; /* Interlaced rows stay in stream order. */
            sorted = (buf[9] & 0x20) ? 1 : 0;

            exponent = buf[9] & 7;
            local_count = 2;
            while (exponent-- > 0)
                local_count <<= 1;

            /* The image has its own bounds and can replace the screen
             * palette. The routine returns the last image it reads. */

            /* Blank lines retain the file and line annotations of the retail build. */




            /* Each descriptor replaces the output pointer. Early returns can leak allocations. */
            pixels = ALLOC(width * height);
            if (!pixels || !start || !length)
            {
                goto no_memory;
            }

            memcpy(palette, screen_palette, 768);
            if (has_local)
            {
                n = fread(palette, 3, local_count, file);
                if (n != local_count)
                {
                    goto read_error;
                }
            }

            out = pixels;
            end = pixels + width * height;
            n = fread(buf, 1, 1, file);
            if (n != 1)
            {
                goto read_error;
            }

            /* Clear and end-of-information follow the literal codes.
             * The first dictionary entry is clear + 2. */
            minimum = buf[0];
            bits = minimum + 1;

            buf[0] = GIF_REFILL_BITS;
            buf[1] = buf[2] = 0;

            clear = 1 << minimum;
            next = clear + 2;

            for (;;)
            {
                code = gif_get_code(bits, file, buf);
                if (code < 0)
                {
                    break;
                }

                if (code == clear)
                {
                    next = clear + 2;
                    bits = minimum + 1;
                }
                else if (code == clear + 1)
                {
                    break;
                }
                else if (code < next)
                {
                    /* Each dictionary entry points into the output
                     * and includes one byte from the next expansion. */
                    if (next < GIF_CODE_COUNT)
                    {
                        if (bits < GIF_MAX_BITS && (1 << bits) <= next)
                        {
                            bits++;
                        }

                        index = next - (clear + 2);
                        start[index] = out;
                        next++;
                    }

                    if (code < clear)
                    {
                        if (out >= end)
                        {
                            break;
                        }
                        *out++ = code;
                        length[index] = 2;
                    }
                    else if (next - 2 == code)
                    {
                        /* The prior expansion lacks its last byte.
                         * Preserve the original last-byte repeat. */
                        source = code - (clear + 2);
                        if (out + length[source] > end)
                        {
                            break;
                        }
                        /* The PC repeats the last byte for an incomplete entry. */
                        memcpy(out, start[source], length[source] - 1);
                        out += length[source];
                        out[-1] = out[-2];
                        length[index] = length[source] + 1;
                    }
                    else
                    {
                        source = code - (clear + 2);
                        if (out + length[source] > end)
                        {
                            break;
                        }

                        memcpy(out, start[source], length[source]);
                        out += length[source];
                        length[index] = length[source] + 1;
                    }
                }
            }

            /* Consume the remaining codes through the sub-block terminator. */
            while (code >= 0)
            {
                code = gif_get_code(bits, file, buf);
            }
        }
        else if (buf[0] == ';')
        {
            break;
        }
    }

    /* Blank lines retain the file and line annotations of the retail build. */















    FREE(start);
    FREE(length);
    if (!pixels)
        return -1;
    *x = left;
    *y = top;
    *w = width;
    *h = height;
    *colors = palette;
    *image = pixels;
    return 0;

read_error:
    return 1;
bad_signature:
    return 2;
no_memory:
    return 4;
}

int gif_load(char *name, int *x, int *y, int *w, int *h,
             byte **colors, byte **image)
{
    FILE *file;
    int result;

    file = fopen(name, "rb");
    if (!file)
        return -1;
    result = gif_read(file, x, y, w, h, colors, image);
    fclose(file);
    return result;
}
