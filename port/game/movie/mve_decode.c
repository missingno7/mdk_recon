/* C implementation of the paths in asm/mve_decode.asm used by MDKBZK.MVE. */
#include "mve_internal.h"
#include "mve_player.h"
#include <stdint.h>
#include <string.h>

extern short movie_dpcm_delta[256];

static void sample(byte *out, unsigned value)
{
    out[0] = (byte)value;
    out[1] = (byte)(value >> 8);
}

unsigned movie_decode_dpcm_mono(void *dest, const byte *src, unsigned count, unsigned predictor)
{
    byte *out = dest;
    unsigned value = predictor;
    while (count--) {
        value += movie_dpcm_delta[*src++];
        sample(out, value);
        out += 2;
    }
    return (predictor & 0xffff0000u) | (value & 0xffff);
}

unsigned movie_decode_dpcm_stereo(void *dest, const byte *src, unsigned count, unsigned predictor)
{
    byte *out = dest;
    unsigned left = predictor, right = predictor >> 16;
    while (count--) {
        left += movie_dpcm_delta[*src++];
        right += movie_dpcm_delta[*src++];
        sample(out, left);
        sample(out + 2, right);
        out += 4;
    }
    return (left & 0xffff) | (right << 16);
}

void movie_decode_palette(const byte *src)
{
    for (int i = 0; i < 256; i += 8) {
        unsigned mask = *src++;
        for (int j = 0; j < 8; ++j)
            if (mask & (1u << j)) {
                memcpy(movie_palette_data[i+j], src, 3);
                src += 3;
            }
    }
}

static int row_offsets[256];

void movie_decode_tables(void)
{
    for (int i = 0; i < 256; ++i)
        row_offsets[i] = (int8_t)i * (int)movie_width_bytes;
}

/* The assembly patches selector instructions. Here the low bits select
 * the first pixel or group of pixels, in row order within each region. */
static void selectors(byte *dst, const byte *colours, int bits,
                      int width, int height, int dx, int dy)
{
    const byte *map = colours + (1 << bits);
    int pos = 0;
    for (int y = 0; y < height; y += dy) {
        for (int x = 0; x < width; x += dx, pos += bits) {
            unsigned index = (map[pos / 8] >> (pos % 8)) & ((1 << bits) - 1);
            for (int j = 0; j < dy; ++j)
                memset(dst + (y + j) * movie_width_bytes + x, colours[index], dx);
        }
    }
}

static void split_block(byte *dst, const byte *src, int bits)
{
    int pitch = (int)movie_width_bytes;
    int stride = 4 * bits;
    if (src[0] <= src[1]) {
        /* Four quadrants, down the left column first. */
        for (int i = 0; i < 4; ++i)
            selectors(dst + (i % 2) * 4 * pitch + (i / 2) * 4,
                      src + i * stride, bits, 4, 4, 1, 1);
    } else {
        const byte *second = src + 6 * bits;
        if (second[0] <= second[1]) {
            selectors(dst, src, bits, 4, 8, 1, 1);
            selectors(dst + 4, second, bits, 4, 8, 1, 1);
        } else {
            selectors(dst, src, bits, 8, 4, 1, 1);
            selectors(dst + 4 * pitch, second, bits, 8, 4, 1, 1);
        }
    }
}

static int packed_size(unsigned op, const byte *p, unsigned left)
{
    static const int sizes[16] = {0, 0, 1, 1, 1, 2, 0, 0, 0, 0, 0, 64, 16, 4, 1, 2};
    if (op < 7 || op > 10) return sizes[op];
    if (left < 4) return -1;
    if (op == 7) return p[0] <= p[1] ? 10 : 4;
    if (op == 8) return p[0] <= p[1] ? 16 : 12;
    if (op == 9) return p[0] > p[1] ? 12 : p[2] <= p[3] ? 20 : 8;
    return p[0] <= p[1] ? 32 : 24;
}

static int copy_block(unsigned op, const byte *p, int offset)
{
    int x = 0, y = 0;
    const byte *source = movie_previous_pixels;
    if (op == 2 || op == 3) {
        source = movie_pixels;
        int v = *p;
        if (v < 56) {
            x = 8 + v % 7;
            y = v / 7;
        } else {
            x = (v - 56) % 29 - 14;
            y = (v - 56) / 29 + 8;
        }
        if (op == 3) {
            x = -x;
            y = -y;
        }
    } else if (op == 4) {
        x = (p[0] & 15) - 8;
        y = (p[0] >> 4) - 8;
    } else if (op == 5) {
        x = (int8_t)p[0];
        y = (int8_t)p[1];
    }
    int start = offset + x + row_offsets[(byte)y];
    int pitch = (int)movie_width_bytes;
    if (start < 0 || start + 7 * pitch + 8 > (int)movie_height * pitch)
        return 0;
    for (int i = 0; i < 8; ++i)
        memmove(movie_pixels + offset + i * pitch, source + start + i * pitch, 8);
    return 1;
}

/* Pass payload bounds explicitly. A truncated block fails the opcode. */
int movie_decode_packed(const byte *map, const byte *p, unsigned x, unsigned y,
                        unsigned width, unsigned height, unsigned left)
{
    if (!map || !movie_pixels || !movie_previous_pixels || movie_field_count != 1 ||
        x > movie_blocks_wide || width > movie_blocks_wide - x ||
        y > movie_blocks_high || height > movie_blocks_high - y)
        return 0;
    movie_change_x_bytes = x * 8;
    movie_change_width_bytes = width * 8;
    movie_change_y = y * 8;
    movie_change_rows = height * 8;
    unsigned pitch = movie_width_bytes;
    for (unsigned i = 0; i < width * height; ++i) {
        unsigned op = (map[i / 2] >> ((i % 2) * 4)) & 15;
        int count = packed_size(op, p, left);
        if (count < 0 || (unsigned)count > left) return 0;
        int offset = ((y + i / width) * pitch + x + i % width) * 8;
        byte *dst = movie_pixels + offset;
        switch (op) {
        case 0: case 2: case 3: case 4: case 5:
            if (!copy_block(op, p, offset)) return 0;
            break;
        case 1: break;
        case 6: return 0; /* Legacy pair-skip coding is absent in MDKBZK. */
        case 7: {
            int step = p[0] <= p[1] ? 1 : 2;
            selectors(dst, p, 1, 8, 8, step, step);
            break;
        }
        case 8: split_block(dst, p, 1); break;
        case 9:
            if (p[0] <= p[1]) {
                int step = p[2] <= p[3] ? 1 : 2;
                selectors(dst, p, 2, 8, 8, step, step);
            } else if (p[2] <= p[3])
                selectors(dst, p, 2, 8, 8, 2, 1);
            else
                selectors(dst, p, 2, 8, 8, 1, 2);
            break;
        case 10: split_block(dst, p, 2); break;
        case 11: case 12: case 13: case 14: case 15:
            for (unsigned row = 0; row < 8; ++row)
                for (unsigned col = 0; col < 8; ++col) {
                    unsigned shift = op - 11;
                    unsigned index = op == 15 ? (row ^ col) & 1 :
                        (row >> shift) * (8 >> shift) + (col >> shift);
                    dst[row * pitch + col] = p[index];
                }
            break;
        }
        p += count;
        left -= count;
    }
    return left <= 1; /* Word alignment. */
}
