/* Little-endian reads from the original's files. They never depend on the host's byte order or alignment. */
#ifndef MDK_CORE_BYTES_H
#define MDK_CORE_BYTES_H

#include <stdint.h>

static inline uint16_t mdk_u16le(const uint8_t *p)
{
    return (uint16_t)(p[0] | p[1] << 8);
}

static inline uint32_t mdk_u32le(const uint8_t *p)
{
    return (uint32_t)p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
}

#endif
