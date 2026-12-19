#ifndef MDK_DISK_H
#define MDK_DISK_H

#include "core/bytes.h"
#include "geometry.h"
#include <string.h>

/* Original PC records. In particular Triangle.extra occupies one dword
 * on disk even when the runtime material lookup needs eight bytes. */
enum { DISK_POINT = 12, DISK_TRIANGLE = 36, DISK_NODE = 44 };

static inline float disk_float(const byte *p)
{
    uint32_t bits = mdk_u32le(p);
    float value;
    _Static_assert(sizeof value == sizeof bits, "MDK requires 32-bit floats");
    memcpy(&value, &bits, sizeof value);
    return value;
}

static inline int disk_int(const byte *p)
{
    return (int32_t)mdk_u32le(p);
}

static inline Point3D disk_point(const byte *p)
{
    return (Point3D){disk_float(p), disk_float(p + 4), disk_float(p + 8)};
}

static inline Triangle disk_triangle(const byte *p)
{
    return (Triangle){
        mdk_u16le(p), mdk_u16le(p + 2), mdk_u16le(p + 4), (int16_t)mdk_u16le(p + 6),
        {disk_float(p + 8), disk_float(p + 12)},
        {disk_float(p + 16), disk_float(p + 20)},
        {disk_float(p + 24), disk_float(p + 28)},
        {.flags = disk_int(p + 32)}
    };
}

#endif
