/* Inferred path: share/flic.c. */
#include <string.h>
#include "flic.h"
#include "mdkfile.h"
#include "mdkmem.h"
#include "menu.h"
#include "video.h"

#ifdef MDK_NATIVE
#include "core/bytes.h"
#define FLIC_WORD(p) mdk_u16le(p)
#else
#define FLIC_WORD(p) (*(unsigned short *)(p))
#endif

#define FLIC_THUMB 18
#define FLIC_BLACK 13
#define FLIC_LINES 12
#define FLIC_COPY 16
#define FLIC_RUN 15
#define FLIC_DELTA 7
#define FLIC_PALETTE64 11
#define FLIC_PALETTE256 4

#define FLI_MAGIC    0xaf11
#define FLC_MAGIC    0xaf12
#define FRAME_MAGIC  0xf1fa

#define FLIC_LOOP     1
#define FLIC_MEMORY   2
#define FLIC_LOADING  4
#define BUFFER_SIZE   131072
#define LOAD_BLOCK    65536

#pragma pack(1)
typedef struct {
    unsigned size;
    unsigned short type, frames, width, height, depth, flags;
    unsigned speed;
    byte metadata[60];
    unsigned oframe1, oframe2;
    byte reserved[40];
} FlicHeader;

typedef struct {
    unsigned size;
    unsigned short type, chunks;
    byte reserved[8];
} FrameHeader;

typedef struct {
    unsigned size;
    unsigned short type;
} ChunkHeader;
#pragma pack()

static void flic_palette256(FLIC *, byte *);
static void flic_palette64(FLIC *, byte *);
static void flic_delta(FLIC *, byte *);
static void flic_byte_run(FLIC *, byte *);
static void flic_copy(FLIC *, byte *);

/* This stream pointer can borrow input data or point into either memblock allocation region. */
static byte *flic_buffer = NULL;
static FLICFN handlers[][5] = {
    { flic_palette256, flic_palette64, flic_delta, flic_byte_run, flic_copy }
};


int FLIC_OpenMem(byte *data, FLIC *f, byte mode)
{
    FlicHeader h;
    unsigned flags = FLIC_MEMORY;

    flic_buffer = data;
    memcpy(&h, flic_buffer, sizeof h);
    f->readptr = flic_buffer + sizeof h;
    f->nframes = h.frames;
    f->width = h.width;
    f->height = h.height;
    if (h.type == FLI_MAGIC) {
        f->defspeed = h.speed * 1000 / 70;
        f->speed = f->defspeed;
        f->f1offset = sizeof h;
        f->f2offset = f->f1offset;
    } else if (h.type == FLC_MAGIC) {
        f->defspeed = h.speed;
        f->speed = f->defspeed;
        f->f1offset = h.oframe1;
        f->f2offset = h.oframe2;
        f->readptr = flic_buffer + h.oframe1;
    } else {
        return -2;
    }
    f->loadlengthleft = 0;
    f->flags = flags;
    f->pixels = NULL;
    f->pitch = 0;
    f->curframe = 0;
    /* The single-row handler table assumes the caller requested the supported mode. */
    f->Palette256Handler = handlers[mode][0];
    f->Palette64Handler = handlers[mode][1];
    f->DeltaFLCHandler = handlers[mode][2];
    f->ByteRunHandler = handlers[mode][3];
    f->FLICopyHandler = handlers[mode][4];
    return 0;
}


int FLIC_Open(char *filename, FLIC *f, byte mode, unsigned flags)
{
    FlicHeader h;
    FILE *fp;

    fp = mdk_fopen_cd(filename, "rb");
    if (!fp)
        return -1;
    fseek(fp, 0, SEEK_END);
    f->length = ftell(fp);
    fseek(fp, 0, SEEK_SET);

    if (flags & FLIC_MEMORY)
        flic_buffer = memblock_overlay(f->length);
    if (!flic_buffer) {
        flic_buffer = memblock_level(BUFFER_SIZE);
        flags &= ~FLIC_MEMORY;
        if (!flic_buffer)
            return -4;
    }

    f->fp = fp;
    strcpy(f->filename, filename);
    fread(&h, sizeof h, 1, fp);
    if (flags & FLIC_MEMORY) {
        memcpy(flic_buffer, &h, sizeof h);
        f->writeptr = f->readptr = flic_buffer + sizeof h;
    } else {
        f->writeptr = f->readptr = flic_buffer;
    }
    f->nframes = h.frames;
    f->width = h.width;
    f->height = h.height;
    if (h.type == FLI_MAGIC) {
        f->defspeed = h.speed * 1000 / 70;
        f->speed = f->defspeed;
        f->f1offset = sizeof h;
        f->f2offset = f->f1offset;
    } else if (h.type == FLC_MAGIC) {
        f->defspeed = h.speed;
        f->speed = f->defspeed;
        f->f1offset = h.oframe1;
        f->f2offset = h.oframe2;
        fseek(fp, h.oframe1, SEEK_SET);
        if (flags & FLIC_MEMORY) {
            f->readptr = flic_buffer + h.oframe1;
            f->writeptr = f->readptr;
        }
    } else {
        fclose(fp);
        return -2;
    }

    if (flags & FLIC_MEMORY) {
        /* The original seeks to the first frame and keeps the full file length as the incremental byte
         * count. */
        f->loadlengthleft = f->length;
        flags |= FLIC_LOADING;
    }
    f->flags = flags;
    f->pixels = NULL;
    f->pitch = 0;
    f->curframe = 0;
    f->Palette256Handler = handlers[mode][0];
    f->Palette64Handler = handlers[mode][1];
    f->DeltaFLCHandler = handlers[mode][2];
    f->ByteRunHandler = handlers[mode][3];
    f->FLICopyHandler = handlers[mode][4];
    return 0;
}

void FLIC_Close(FLIC *f)
{
    if (f->fp)
        fclose(f->fp);
}


void FLIC_FreeTempMemory(void)
{
    flic_buffer = NULL;
}

int FLIC_IsDone(FLIC *f)
{
    if (f->curframe == f->nframes)
        return 1;
    return 0;
}


int FLIC_NextFrame(FLIC *f)
{
    FrameHeader frame;
    ChunkHeader *chunk;

    /* Display the first frame immediately, then fetch one block per call. */
    if (f->flags & FLIC_LOADING) {
        if (f->loadlengthleft != f->length) {
            /* The original tail read requests a full block and advances without validating the byte
             * count. Preserve the refill. */
            fread(f->writeptr, LOAD_BLOCK, 1, f->fp);
            f->writeptr += LOAD_BLOCK;
            f->loadlengthleft -= LOAD_BLOCK;
            if (f->loadlengthleft <= 0) {
                f->loadlengthleft = 0;
                f->flags &= ~FLIC_LOADING;
            }
            return 0;
        } else {
            fread(f->writeptr, sizeof frame, 1, f->fp);
            memcpy(&frame, f->writeptr, sizeof frame);
            if (frame.type != FRAME_MAGIC)
                return -3;
            fread(f->writeptr + sizeof frame, frame.size - sizeof frame, 1, f->fp);
            f->writeptr += frame.size;
            f->loadlengthleft -= frame.size;
        }
    }

    if (f->flags & FLIC_LOOP) {
        /* The ring frame returns to frame one. Resume at frame two. */
        if (f->curframe > f->nframes) {
            if (f->flags & FLIC_MEMORY)
                f->readptr = flic_buffer + f->f2offset;
            else
                fseek(f->fp, f->f2offset, SEEK_SET);
            f->curframe = 1;
        }
    } else if (f->curframe == f->nframes) {
        return 0;
    }

    if (f->flags & FLIC_MEMORY) {
        memcpy(&frame, f->readptr, sizeof frame);
        f->readptr += sizeof frame;
    } else {
        fread(&frame, sizeof frame, 1, f->fp);
    }
    if (frame.type != FRAME_MAGIC)
        return -3;
    if (!(f->flags & FLIC_MEMORY)) {
        if (frame.size > BUFFER_SIZE) {
            fseek(f->fp, -(long)sizeof frame, SEEK_CUR);
            return -1;
        }
    }
    if (!(f->flags & FLIC_MEMORY))
        fread(f->writeptr, frame.size - sizeof frame, 1, f->fp);

    f->curframe++;
    chunk = (ChunkHeader *)f->readptr;
    while (frame.chunks--) {
        byte *data = (byte *)(chunk + 1);
        switch (chunk->type) {
        case FLIC_PALETTE256:  f->Palette256Handler(f, data); break;
        case FLIC_PALETTE64: f->Palette64Handler(f, data); break;
        case FLIC_DELTA:  f->DeltaFLCHandler(f, data); break;
        case FLIC_RUN: f->ByteRunHandler(f, data); break;
        case FLIC_COPY: f->FLICopyHandler(f, data); break;
        case FLIC_LINES: /* FLI line compression */
        case FLIC_BLACK: /* black */
        case FLIC_THUMB: /* thumbnail */
            break;
        default: return -5;
        }
        chunk = (ChunkHeader *)((byte *)chunk + chunk->size);
    }
    if (f->flags & FLIC_MEMORY)
        f->readptr += frame.size - sizeof frame;
    return 0;
}

static void flic_palette256(FLIC *f, byte *src)
{
    int packets, i, j, count, pos = 0;

    packets = FLIC_WORD(src);
    src += 2;
    for (i = 0; i < packets; i++) {
        pos += *src++ * 3;
        count = *src++;
        if (count == 0)
            count = 768;
        else
            count *= 3;
        for (j = 0; j < count; j++)
            f->palette[pos++] = *src++;
    }
    write_palette(0, 256, f->palette);
}

static void flic_palette64(FLIC *f, byte *src)
{
    int packets, i, j, count, pos = 0;

    packets = FLIC_WORD(src);
    src += 2;
    for (i = 0; i < packets; i++) {
        pos += *src++ * 3;
        /* This count is in bytes, even when zero. This type updates 64 palette entries. */
        count = *src++;
        for (j = 0; j < count; j++)
            f->palette[pos++] = *src++;
    }
    write_palette(0, 64, f->palette);
}

static void flic_byte_run(FLIC *f, byte *src)
{
    byte *dest = f->pixels;
    unsigned x, y;
    signed char count;
    byte color;

    for (y = 0; y < f->height; y++) {
        src++;  /* Ignore the packet count and decode to the row width. */
        x = 0;
        while (x < f->width) {
            count = *src++;
            if (count > 0) {
                color = *src++;
                while (count-- > 0) {
                    *dest++ = color;
                    x++;
                }
            } else if (count < 0) {
                while (count++) {
                    *dest++ = *src++;
                    x++;
                }
            }
        }
        dest += f->pitch - x;
    }
}


static void flic_delta(FLIC *f, byte *src)
{
    byte *line = f->pixels, *dest;
    int lines, packets;
    byte skip;
    signed char count;
#ifdef MDK_NATIVE
    lines = (int16_t)FLIC_WORD(src);
#else
    unsigned short *out, *in;
    unsigned pair;

    lines = *(short *)src;
#endif
    src += 2;
    while (lines--) {
        packets = FLIC_WORD(src);
        src += 2;
        while (packets & 0xc000) {
            if (packets & 0x4000) {
                line += (-packets & 255) * f->pitch;
                packets = FLIC_WORD(src);
                src += 2;
            } else {
                /* The PC decoder consumes the last-pixel opcode without writing a pixel. */
                packets = FLIC_WORD(src);
                src += 2;
            }
        }
        dest = line;
        while (packets--) {
            skip = *src++;
            if (skip)
                dest += skip;
            /* Byte skips can leave the delta source and destination unaligned for the subsequent word
             * copies. */
#ifdef MDK_NATIVE
            count = *src++;
            if (count > 0) {
                memcpy(dest, src, count * 2);
                dest += count * 2;
                src += count * 2;
            } else {
                while (count++) {
                    memcpy(dest, src, 2);
                    dest += 2;
                }
                src += 2;
            }
#else
            out = (unsigned short *)dest;
            in = (unsigned short *)(src + 1);
            count = *src++;
            /* Positive counts copy pixel pairs, negative counts repeat one. */
            if (count > 0) {
                dest += count * 2;
                src += count * 2;
                while (count--)
                    *out++ = *in++;
            } else {
                pair = *in;
                src += 2;
                while (count++)
                    *out++ = pair;
                dest = (byte *)out;
            }
#endif
        }
        line += f->pitch;
    }
}

static void flic_copy(FLIC *f, byte *src)
{
    unsigned x, y;
    byte *dest = f->pixels;

    for (y = 0; y < f->height; y++) {
        for (x = 0; x < f->width; x++)
            *dest++ = *src++;
        dest += f->pitch - f->width;
    }
}
