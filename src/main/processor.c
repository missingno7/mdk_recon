/* Inferred path main/processor.c from the TU map. No retail source path in this range. */
#include <string.h>

/* The original embeds these hardware operations at their use sites.
 * External interfaces describe the missing operations for C review only. */
#pragma pack(1)
typedef struct {
    unsigned signature, ebx, edx, ecx;
    char terminator;
} CpuInfo;
#pragma pack()

int has_cpuid(void);
int cyrix_div_flags(void);
void cpu_id(unsigned, CpuInfo *);
unsigned char cyrix_read(unsigned char);
void cyrix_write(unsigned char, unsigned char);
unsigned cyrix_type(void);

/* UNRESOLVED: hardware operations not reconstructed */
unsigned processor_type(void)
{
    CpuInfo info;
    unsigned result;

    if (!has_cpuid()) {
        if (cyrix_div_flags())
            return cyrix_type();
        return 4;
    }

    info.terminator = 0;
    result = 0;
    cpu_id(0, &info);
    if (strcmpi("GenuineIntel", (char *)&info.ebx)) {
        if (!strcmpi("CyrixInstead", (char *)&info.ebx))
            result = cyrix_type();
        else if (!strcmpi("AuthenticAMD", (char *)&info.ebx))
            result = 0x20000;
        else
            result = 0xff0000;
    }
    cpu_id(1, &info);
    result |= (info.signature >> 8) & 15;
    if (info.edx & (1u << 23))
        result |= 0x100;
    if (info.edx & 1)
        result |= 0x200;
    if (info.edx & 16)
        result |= 0x400;
    return result;
}

/* UNRESOLVED: hardware operations not reconstructed */
unsigned cyrix_type(void)
{
    unsigned char old, id;
    int has_ccr3 = 0;

    old = cyrix_read(0xc2);
    cyrix_write(0xc2, old ^ 4);
    cyrix_read(0xc0);
    cyrix_read(0xc2);
    cyrix_write(0xc2, old);

    old = cyrix_read(0xc3);
    cyrix_write(0xc3, old ^ 0x80);
    cyrix_read(0xc0);
    if (cyrix_read(0xc3) != old)
        has_ccr3 = 1;
    cyrix_write(0xc3, old);

    if (has_ccr3) {
        id = cyrix_read(0xfe);
        cyrix_read(0xff);
    } else {
        return 0x10004;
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
