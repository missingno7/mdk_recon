/* Inferred path main/processor.c from the TU map. No retail source path in this range. */
#include <string.h>

#include "inasm_cpu.h"

typedef union {
    struct {
        unsigned max_leaf;
        char vendor[13];
    } id;
    struct {
        unsigned char signature[4];
        unsigned ebx, edx, ecx;
    } features;
} CpuInfo;

unsigned cyrix_type(void);

unsigned processor_type(void)
{
    CpuInfo info;
    unsigned result;

    if (!inasm_has_cpuid()) {
        if (inasm_cyrix_div_flags())
            return cyrix_type();
        return 4;
    }

    info.id.vendor[12] = '\0';
    result = 0;
    inasm_cpu_id(0, &info);
    if (_stricmp("GenuineIntel", info.id.vendor)) {
        if (!_stricmp("CyrixInstead", info.id.vendor))
            result = cyrix_type();
        else if (!_stricmp("AuthenticAMD", info.id.vendor))
            result = 0x20000;
        else
            result = 0xff0000;
    }
    inasm_cpu_id(1, &info);
    result |= (unsigned)info.features.signature[1] & 15u;
    if (info.features.edx & (1u << 23))
        result |= 0x100;
    if (info.features.edx & 1)
        result |= 0x200;
    if (info.features.edx & 16)
        result |= 0x400;
    return result;
}

unsigned cyrix_type(void)
{
    unsigned char ccr3, ccr2, id;
    int has_ccr2 = 0, has_ccr3 = 0;

    ccr2 = inasm_cyrix_read(0xc2);
    inasm_cyrix_write(0xc2, ccr2 ^ 4);
    inasm_cyrix_read(0xc0);  /* Change the bus value before reading back. */
    if (inasm_cyrix_read(0xc2) != ccr2)
        has_ccr2 = 1;
    inasm_cyrix_write(0xc2, ccr2);

    ccr3 = inasm_cyrix_read(0xc3);
    inasm_cyrix_write(0xc3, ccr3 ^ 0x80);
    inasm_cyrix_read(0xc0);  /* Change the bus value before reading back. */
    if (inasm_cyrix_read(0xc3) != ccr3)
        has_ccr3 = 1;
    inasm_cyrix_write(0xc3, ccr3);

    /* Both CCR3-writable cases use DIR0. Read DIR1 too, even though it is unused. */
    if (has_ccr2 && has_ccr3) {
        id = inasm_cyrix_read(0xfe);
        inasm_cyrix_read(0xff);
    } else if (!has_ccr2 && has_ccr3) {
        id = inasm_cyrix_read(0xfe);
        inasm_cyrix_read(0xff);
    } else if (has_ccr2 && !has_ccr3) {
        id = 0xfe;
    } else if (!has_ccr2 && !has_ccr3) {
        id = 0xfd;
    }
    switch (id) {
    case 0: case 1: case 2: case 3: case 4: case 5: case 6: case 7:
    case 0x10: case 0x11: case 0x12: case 0x13:
    case 0x1a: case 0x1b: case 0x1f: case 0xfd: case 0xfe:
        return 0x10004;
    case 0x28: case 0x29: case 0x2a: case 0x2b:
    case 0x2c: case 0x2d: case 0x2e: case 0x2f:
        return 0x10005;
    case 0x30: case 0x31: case 0x32: case 0x33:
    case 0x34: case 0x35: case 0x36: case 0x37:
        return 0x10006;
    default:
        return 0;
    }
}
