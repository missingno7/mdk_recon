/* Inferred path share/gifwrite.c from the TU map. No retail source path in this range. */
/* GIF87a output for indexed frame buffers. */
#include "mdkfile.h"
#include <stdlib.h>
#include <string.h>

#define HSIZE 5003
#define MAX_CODES 4096U
#define MAXCODE(bits) ((1 << (bits)) - 1)

typedef int code_int;
__inline void gif_write_bytes(int, void *);
__inline void gif_write_word(int);
__inline void gif_write_byte(int);
__inline void gif_init_block(void);
void gif_flush_block(void);
void gif_buffer_byte(int);
void gif_output(code_int);
void gif_clear_hash(void);
void gif_clear_dictionary(void);
void gif_compress(byte *, byte *);
void gif_write(FILE *, int, int, byte *, byte *);
void save_screenshot(char *, int, int, byte *, byte *);

static int masks[] = {
    MAXCODE(0), MAXCODE(1), MAXCODE(2), MAXCODE(3),
    MAXCODE(4), MAXCODE(5), MAXCODE(6), MAXCODE(7),
    MAXCODE(8), MAXCODE(9), MAXCODE(10), MAXCODE(11),
    MAXCODE(12), MAXCODE(13), MAXCODE(14), MAXCODE(15), MAXCODE(16)
};

static int htab[HSIZE], codetab[HSIZE];
static code_int ClearCode, EOFCode;
static int in_count;
static FILE *file;
static byte accum[256];
static int a_count;
static int n_bits, maxbits, maxcode, free_ent, clear_flg;
static int cur_accum, cur_bits, out_count;

/* UNRESOLVED: boundary needs review */
__inline void gif_write_bytes(int count, void *data)
{
    fwrite(data, 1, count, file);
}

/* UNRESOLVED: object references unproved */
__inline void gif_write_word(int value)
{
    int word = value;
    gif_write_bytes(2, &word);
}

/* UNRESOLVED: object references unproved */
__inline void gif_write_byte(int value)
{
    byte c = value;
    gif_write_bytes(1, &c);
}

/* UNRESOLVED: object references unproved */
__inline void gif_init_block(void)
{
    a_count = 0;
}

/* UNRESOLVED: object references unproved */
void gif_flush_block(void)
{
    if (a_count > 0) {
        gif_write_byte(a_count);
        gif_write_bytes(a_count, accum);
        a_count = 0;
    }
}

/* UNRESOLVED: object references unproved */
void gif_buffer_byte(int c)
{
    accum[a_count++] = c;
    if (a_count >= 254)
        gif_flush_block();
}

/* UNRESOLVED: object references unproved */
void gif_output(code_int code)
{
    cur_accum &= masks[cur_bits];
    if (cur_bits > 0)
        cur_accum |= code << cur_bits;
    else
        cur_accum = code;
    cur_bits += n_bits;
    while (cur_bits >= 8) {
        gif_buffer_byte(cur_accum & 255);
        cur_accum >>= 8;
        cur_bits -= 8;
    }

    if (free_ent > maxcode || clear_flg) {
        if (clear_flg) {
            n_bits = 9;
            maxcode = MAXCODE(n_bits);
            clear_flg = 0;
        } else {
            ++n_bits;
            if (n_bits == maxbits)
                maxcode = MAX_CODES;
            else
                maxcode = MAXCODE(n_bits);
        }
    }

    if (code == EOFCode) {
        while (cur_bits > 0) {
            gif_buffer_byte(cur_accum & 255);
            cur_accum >>= 8;
            cur_bits -= 8;
        }
        gif_flush_block();
    }
}

/* UNRESOLVED: object references unproved */
void gif_clear_hash(void)
{
    int *p = htab + HSIZE;
    int empty = -1;
    int i = HSIZE - 16;

    do {
        p[-16] = empty;
        p[-15] = empty;
        p[-14] = empty;
        p[-13] = empty;
        p[-12] = empty;
        p[-11] = empty;
        p[-10] = empty;
        p[-9] = empty;
        p[-8] = empty;
        p[-7] = empty;
        p[-6] = empty;
        p[-5] = empty;
        p[-4] = empty;
        p[-3] = empty;
        p[-2] = empty;
        p[-1] = empty;
        p -= 16;
    } while ((i -= 16) >= 0);
    for (i += 16; i > 0; i--)
        *--p = empty;
}

/* UNRESOLVED: object references unproved */
void gif_clear_dictionary(void)
{
    gif_clear_hash();
    free_ent = ClearCode + 2;
    clear_flg = 1;
    gif_output(ClearCode);
}

/* UNRESOLVED: object references unproved */
void gif_compress(byte *image, byte *end)
{
    int fcode, i, c, ent, disp, hshift;

    clear_flg = 0;
    in_count = 1;
    n_bits = 9;
    maxcode = MAXCODE(n_bits);
    gif_init_block();
    ClearCode = 256;
    EOFCode = ClearCode + 1;
    free_ent = ClearCode + 2;
    out_count = 0;

    ent = *image++;
    hshift = 0;
    for (fcode = HSIZE; fcode < 65536; fcode <<= 1)
        ++hshift;
    hshift = 8 - hshift;
    gif_clear_hash();
    gif_output(ClearCode);

    while (image < end) {
        c = *image++;
        ++in_count;
        fcode = (c << maxbits) + ent;
        i = (c << hshift) ^ ent;
        if (htab[i] == fcode) {
            ent = codetab[i];
            continue;
        }
        if (htab[i] < 0)
            goto insert;
        disp = HSIZE - i;
        if (i == 0)
            disp = 1;
probe:
        if ((i -= disp) < 0)
            i += HSIZE;
        if (htab[i] == fcode) {
            ent = codetab[i];
            continue;
        }
        if (htab[i] > 0)
            goto probe;
insert:
        gif_output(ent);
        ++out_count;
        ent = c;
        if (free_ent < MAX_CODES) {
            codetab[i] = free_ent++;
            htab[i] = fcode;
        } else
            gif_clear_dictionary();
    }
    gif_output(ent);
    ++out_count;
    gif_output(EOFCode);
}

/* UNRESOLVED: extent 528 != 536 */
void gif_write(FILE *fp, int xsize, int ysize, byte *pal, byte *image)
{
    in_count = 1;
    out_count = 0;
    maxbits = 12;
    clear_flg = 0;
    free_ent = 0;
    cur_accum = 0;
    cur_bits = 0;
    file = fp;

    gif_write_bytes(6, "GIF87a");
    gif_write_word(xsize);
    gif_write_word(ysize);
    gif_write_byte(0xe7);
    gif_write_byte(0);
    gif_write_byte(0);
    gif_write_bytes(768, pal);

    gif_write_byte(',');
    gif_write_word(0);
    gif_write_word(0);
    gif_write_word(xsize);
    gif_write_word(ysize);
    gif_write_byte(0);
    gif_write_byte(8);
    gif_compress(image, image + xsize * ysize);
    gif_write_byte(0);
    gif_write_byte(';');
}

void save_screenshot(char *prefix, int xsize, int ysize, byte *pal, byte *image)
{
    struct find_t found;
    char name[100], format[16];
    char *suffix;
    int maxnum, number, digits;
    unsigned status;
    FILE *fp;

    sprintf(name, "%s*.gif", prefix);
    maxnum = 0;
    status = _dos_findfirst(name, 0, &found);
    while (!status) {
        suffix = &found.name[strlen(prefix)];
        number = atoi(suffix);
        if (number > maxnum)
            maxnum = number;
        status = _dos_findnext(&found);
    }
    digits = 8 - strlen(prefix);
    sprintf(format, "%%s%%%d.%dd.gif", digits, digits);
    sprintf(name, format, prefix, maxnum + 1);
    fp = fopen(name, "wb");
    if (fp) {
        gif_write(fp, xsize, ysize, pal, image);
        fclose(fp);
    }
}
