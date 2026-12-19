/* C equivalents of the Watcom register routines in include/inasm*.h. */
#include "inasm.h"
#include "inasm_cpu.h"
#include "inasm_pc.h"
#include <limits.h>
#include <math.h>
#include <string.h>
#include <time.h>

void inasm_MAT_dot(Point3D *a, Point3D *b, float *result)
{
    *result = (a->x * b->x + a->y * b->y) + a->z * b->z;
}

void inasm_MAT_planedist(Point3D *p, Plane3D *plane, float *result)
{
    *result = (p->x * plane->A + p->z * plane->C) + (p->y * plane->B + plane->D);
}

void inasm_MAT_cross(Point3D *a, Point3D *b, Point3D *result)
{
    *result = (Point3D){a->y * b->z - a->z * b->y,
                        a->z * b->x - a->x * b->z,
                        a->x * b->y - a->y * b->x};
}

static float row(float *m, Point3D p)
{
    return (p.x * m[0] + p.y * m[1]) + p.z * m[2];
}

void inasm_MAT_vecmult34(float *m, Point3D *p, Point3D *out)
{
    *out = (Point3D){row(m, *p) + m[3], row(m + 4, *p) + m[7], row(m + 8, *p) + m[11]};
}

void inasm_MAT_vecmult34_nt(float *m, Point3D *p, Point3D *out)
{
    *out = (Point3D){row(m, *p), row(m + 4, *p), row(m + 8, *p)};
}

void inasm_remap_row(unsigned short *dest, const byte *src, unsigned count, const unsigned short *palette)
{
    while (count) {
        --count;
        dest[count] = palette[src[count]];
    }
}

void inasm_remap_pixels(unsigned short *dest, const byte *src, const unsigned short *palette, int count)
{
    for (int i = 0; i < count; ++i)
        dest[i] = palette[src[i]];
}

void inasm_remap_frame(unsigned short *dest, const byte *src, const unsigned short *palette, int skip)
{
    for (int y = 0; y < 360; ++y) {
        inasm_remap_pixels(dest, src, palette, 600);
        src += 600;
        if (y != 359)
            dest = (unsigned short *)((byte *)(dest + 600) + skip);
    }
}

/* Model the x87 conversion mode locally so SDL and the host keep their FP environment. */
static unsigned fp_control = 0x37f;
unsigned inasm_fnstcw(void) { return fp_control; }
void inasm_fldcw(unsigned control) { fp_control = control; }
void inasm_fp_truncate(void) { fp_control |= 0xc00; }

int inasm_fistp(float value)
{
    switch ((fp_control >> 10) & 3) {
    case 0: value = nearbyintf(value); break;
    case 1: value = floorf(value); break;
    case 2: value = ceilf(value); break;
    default: value = truncf(value); break;
    }
    return value >= INT_MIN && (double)value <= INT_MAX ? (int)value : INT_MIN;
}

/* The profiler needs a relative counter. No port I/O or host CPU detection.
 * Report a family 6 processor with FPU and timer to the old speed check. */
unsigned inasm_timestamp(void) { return (unsigned)clock(); }
int inasm_has_cpuid(void) { return 1; }
int inasm_cyrix_div_flags(void) { return 0; }
unsigned char inasm_cyrix_read(unsigned char reg) { (void)reg; return 0; }
void inasm_cyrix_write(unsigned char reg, unsigned char data) { (void)reg; (void)data; }

void inasm_cpu_id(unsigned leaf, void *info)
{
    unsigned words[4] = {0};
    if (leaf == 0) {
        words[0] = 1;
        memcpy(words + 1, "GenuineIntel", 12);
    } else if (leaf == 1) {
        words[0] = 6 << 8;
        words[2] = 17;
    }
    memcpy(info, words, sizeof words);
}
