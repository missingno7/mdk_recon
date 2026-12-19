/* Inferred path main/gfx_rle.c from the PC function group. */
#include <string.h>
#include "gfx_rle.h"
#include "video.h"

byte *screen;

byte *memblock_game(int size);
void start_screen_display(void);
void stop_screen_display(void);

/* Store the low byte of colour in the indexed screen. PC callers pass the colour
 * in EBX. Default argument promotion can account for the register width. */
void screen_plot(int x, int y, int colour)
{
    *(screen + y * SCREEN_WIDTH + x) = colour;
}

/* The indexed screen has 's' and 'e' guard rows. The PC frame path does not present it. */
void alloc_screen(void)
{
    screen = memblock_game(SCREEN_WIDTH * (SCREEN_HEIGHT + 2));
    memset(screen, 's', SCREEN_WIDTH);
    memset(screen + SCREEN_WIDTH * (SCREEN_HEIGHT + 1), 'e', SCREEN_WIDTH);
    screen += SCREEN_WIDTH;
    start_screen_display();
}

void gfx_finit(void)
{
    screen -= SCREEN_WIDTH;
    stop_screen_display();
}

/* A run is literal (00..7f), repeated (80..fd), end of line (fe)
 * or end of sprite (ff). Palette entry zero is transparent. */
enum { RUN_REPEAT = 0x80, RUN_LINE_END = 0xfe, RUN_END = 0xff };

void rle_blit(int x, int y, const RleSize *size, const byte *runs)
{
/* The native renderer gets the first chance to draw the RLE data before the retained PC decoder. */
#ifdef MDK_NATIVE
    if (native2d_rle(x, y, size->width, size->height, runs, 0, 0)) return;
#endif
    int pitch;
    unsigned short *pixels, *row, *dest;
    int code, count, colour, column, room, pixel;

    if (x >= SCREEN_WIDTH || y >= SCREEN_HEIGHT || x <= -size->width || y <= -size->height)
        return;

    lockFrame(&pixels, &pitch);
    pitch >>= 1;
    row = pixels + y * pitch + x;
    if (y < 0) {
        for (;;) {
            code = *runs++;
            if (code == RUN_END) {
                unlockFrame();
                return;
            }
            if (code == RUN_LINE_END) {
                row += pitch;
                if (++y >= 0)
                    break;
            } else if (code < RUN_REPEAT) {
                count = code + 1;
                runs += count;
            } else {
                ++runs;
            }
        }
    }

    dest = row;
    if (x < 0) {
        column = x;
        for (;;) {
            code = *runs++;
            if (code == RUN_END) {
                unlockFrame();
                return;
            }
            if (code == RUN_LINE_END) {
                column = x;
                row += pitch;
                dest = row;
                if (++y >= SCREEN_HEIGHT) {
                    unlockFrame();
                    return;
                }
            } else if (code < RUN_REPEAT) {
                count = code + 1;
                if (column < 0) {
                    if (column + count > 0) {
                        runs += -column;
                        count += column;
                        dest += -column;
                        column = 0;
                    } else {
                        runs += count;
                        dest += count;
                        column += count;
                        count = 0;
                    }
                }
                while (count-- > 0) {
                    pixel = *runs++;
                    if (pixel)
                        *dest = palette_remap[pixel];
                    ++dest;
                }
            } else {
                count = code - (RUN_REPEAT - 4);
                colour = *runs++;
                if (column < 0) {
                    if (column + count > 0) {
                        count += column;
                        dest += -column;
                        column = 0;
                    } else {
                        dest += count;
                        column += count;
                        count = 0;
                    }
                }
                if (colour) {
                    while (count-- > 0)
                        *dest++ = palette_remap[colour];
                } else {
                    dest += count;
                }
            }
        }
    }
    if (x + size->width >= SCREEN_WIDTH) {
        room = SCREEN_WIDTH - x;
        for (;;) {
            code = *runs++;
            if (code == RUN_END) {
                unlockFrame();
                return;
            }
            if (code == RUN_LINE_END) {
                room = SCREEN_WIDTH - x;
                row += pitch;
                dest = row;
                if (++y >= SCREEN_HEIGHT) {
                    unlockFrame();
                    return;
                }
            } else if (code < RUN_REPEAT) {
                count = code + 1;
                while (room > 0 && count > 0) {
                    --count;
                    pixel = *runs++;
                    if (pixel)
                        *dest = palette_remap[pixel];
                    --room;
                    ++dest;
                }
                runs += count;
            } else {
                count = code - (RUN_REPEAT - 4);
                colour = *runs++;
                if (room <= 0 || !colour) {
                    dest += count;
                    room -= count;
                } else if (room < count) {
                    while (room > 0) {
                        *dest++ = palette_remap[colour];
                        --count;
                        --room;
                    }
                    dest += count;
                } else {
                    room -= count;
                    while (count-- > 0)
                        *dest++ = palette_remap[colour];
                }
            }
        }
    } else {
        for (;;) {
            code = *runs++;
            if (code == RUN_END) {
                unlockFrame();
                return;
            }
            if (code == RUN_LINE_END) {
                row += pitch;
                dest = row;
                if (++y >= SCREEN_HEIGHT) {
                    unlockFrame();
                    return;
                }
            } else if (code < RUN_REPEAT) {
                count = code + 1;
                while (count-- > 0) {
                    pixel = *runs++;
                    if (pixel)
                        *dest = palette_remap[pixel];
                    ++dest;
                }
            } else {
                count = code - (RUN_REPEAT - 4);
                colour = *runs++;
                if (colour) {
                    while (count-- > 0)
                        *dest++ = palette_remap[colour];
                } else {
                    dest += count;
                }
            }
        }
    }
}

/* The mirrored decoder builds the run stream backwards into one scanline.
 * Only the completed, clipped scanline is copied to the indexed screen. */
#define BLIT_MIRRORED_ROWS(DIRECTION) \
    byte line[256]; /* The reverse-row scratch buffer assumes sprites are at most 256 pixels wide. */ \
    byte *row, *write, *dest; \
    int room, code, count, colour, skip; \
    if (x >= SCREEN_WIDTH || y >= SCREEN_HEIGHT || \
        x <= -size->width || y <= -size->height) \
        return; \
    if ((DIRECTION) < 0) \
        y += size->height - 1; \
    row = screen + y * SCREEN_WIDTH + x; \
    if ((DIRECTION) > 0 ? y < 0 : y >= SCREEN_HEIGHT) { \
        for (;;) { \
            code = *runs++; \
            if (code == RUN_END) \
                return; \
            if (code == RUN_LINE_END) { \
                y += (DIRECTION); \
                row += (DIRECTION) * SCREEN_WIDTH; \
                if ((DIRECTION) > 0 ? y >= 0 : y < SCREEN_HEIGHT) \
                    break; \
            } else if (code < RUN_REPEAT) { \
                count = code + 1; \
                runs += count; \
            } else { \
                ++runs; \
            } \
        } \
    } \
    room = SCREEN_WIDTH - x; \
    if (room > size->width) \
        room = size->width; \
    write = line + sizeof(line); \
    for (;;) { \
        code = *runs++; \
        if (code == RUN_END) \
            return; \
        if (code == RUN_LINE_END) { \
            skip = size->width - (line + sizeof(line) - write); \
            dest = row + skip; \
            count = room - skip; \
            if (x + skip < 0) { \
                int clipped = -x - skip; \
                count -= clipped; \
                dest += clipped; \
                write += clipped; \
            } \
            while (count-- > 0) { \
                code = *write++; \
                if (code) \
                    *dest = code; \
                ++dest; \
            } \
            y += (DIRECTION); \
            row += (DIRECTION) * SCREEN_WIDTH; \
            if ((DIRECTION) > 0 ? y >= SCREEN_HEIGHT : y < 0) \
                return; \
            write = line + sizeof(line); \
        } else if (code < RUN_REPEAT) { \
            count = code + 1; \
            while (count-- > 0) \
                *--write = *runs++; \
        } else { \
            count = code - (RUN_REPEAT - 4); \
            colour = *runs++; \
            while (count-- > 0) \
                *--write = colour; \
        } \
    }

/* Native mirrored sprites draw on the view. The PC versions write into the separate indexed screen. */
void rle_blit_indexed(int x, int y, const RleSize *size, const byte *runs)
{
#ifdef MDK_NATIVE
    if (native2d_rle(x, y, size->width, size->height, runs, 1, 0)) return;
#endif
    BLIT_MIRRORED_ROWS(1)
}

/* Vertical mirror walks screen rows backwards while the stream stays forward. */
void rle_blit_flipped(int x, int y, const RleSize *size, const byte *runs)
{
#ifdef MDK_NATIVE
    if (native2d_rle(x, y, size->width, size->height, runs, 0, 1)) return;
#endif
    byte *row, *dest;
    int code, count, colour, column, room;

    if (x >= SCREEN_WIDTH || y >= SCREEN_HEIGHT || x <= -size->width || y <= -size->height)
        return;

    y += size->height - 1;
    row = screen + y * SCREEN_WIDTH + x;
    if (y >= SCREEN_HEIGHT) {
        for (;;) {
            code = *runs++;
            if (code == RUN_END)
                return;
            if (code == RUN_LINE_END) {
                row -= SCREEN_WIDTH;
                if (--y < SCREEN_HEIGHT)
                    break;
            } else if (code < RUN_REPEAT) {
                count = code + 1;
                runs += count;
            } else {
                ++runs;
            }
        }
    }

    dest = row;
    if (x < 0) {
        column = x;
        for (;;) {
            code = *runs++;
            if (code == RUN_END)
                break;
            if (code == RUN_LINE_END) {
                column = x;
                row -= SCREEN_WIDTH;
                dest = row;
                if (--y < 0)
                    break;
            } else if (code < RUN_REPEAT) {
                count = code + 1;
                if (column < 0) {
                    if (column + count > 0) {
                        runs += -column;
                        dest += -column;
                        count += column;
                        column = 0;
                    } else {
                        runs += count;
                        dest += count;
                        column += count;
                        count = 0;
                    }
                }
                while (count-- > 0) {
                    code = *runs++;
                    if (code)
                        *dest = code;
                    ++dest;
                }
            } else {
                count = code - (RUN_REPEAT - 4);
                colour = *runs++;
                if (column < 0) {
                    if (column + count > 0) {
                        count += column;
                        dest += -column;
                        column = 0;
                    } else {
                        dest += count;
                        column += count;
                        count = 0;
                    }
                }
                if (colour) {
                    while (count-- > 0)
                        *dest++ = colour;
                } else {
                    dest += count;
                }
            }
        }
        return;
    }
    if (x + size->width >= SCREEN_WIDTH) {
        room = SCREEN_WIDTH - x;
        for (;;) {
            code = *runs++;
            if (code == RUN_END)
                break;
            if (code == RUN_LINE_END) {
                room = SCREEN_WIDTH - x;
                row -= SCREEN_WIDTH;
                dest = row;
                if (--y < 0)
                    break;
            } else if (code < RUN_REPEAT) {
                count = code + 1;
                while (room > 0 && count > 0) {
                    --count;
                    code = *runs++;
                    if (code)
                        *dest = code;
                    --room;
                    ++dest;
                }
                runs += count;
            } else {
                count = code - (RUN_REPEAT - 4);
                colour = *runs++;
                if (room <= 0 || !colour) {
                    dest += count;
                    room -= count;
                } else if (room < count) {
                    while (room > 0) {
                        *dest++ = colour;
                        --count;
                        --room;
                    }
                    dest += count;
                } else {
                    room -= count;
                    while (count-- > 0)
                        *dest++ = colour;
                }
            }
        }
    } else {
        for (;;) {
            code = *runs++;
            if (code == RUN_END)
                break;
            if (code == RUN_LINE_END) {
                row -= SCREEN_WIDTH;
                dest = row;
                if (--y < 0)
                    break;
            } else if (code < RUN_REPEAT) {
                count = code + 1;
                while (count-- > 0) {
                    code = *runs++;
                    if (code)
                        *dest = code;
                    ++dest;
                }
            } else {
                count = code - (RUN_REPEAT - 4);
                colour = *runs++;
                if (colour) {
                    while (count-- > 0)
                        *dest++ = colour;
                } else {
                    dest += count;
                }
            }
        }
    }
}

void rle_blit_indexed_flipped(int x, int y, const RleSize *size, const byte *runs)
{
#ifdef MDK_NATIVE
    if (native2d_rle(x, y, size->width, size->height, runs, 1, 1)) return;
#endif
    BLIT_MIRRORED_ROWS(-1)
}
