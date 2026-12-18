/* The original's inline assembly for processor detection and the cycle counter (D50).
   The names, the arguments and the split are ours (research/inasm/d50/REPORT.md, docs/decisions.md D50). Pinned like inasm.h. */
#ifndef MDK_INASM_CPU_H
#define MDK_INASM_CPU_H

/* PC cycle counter. Only the low half is used. */
unsigned inasm_timestamp(void);
#pragma aux inasm_timestamp = \
    "rdtsc" \
    parm [] value [eax] modify [edx];

/* Does EFLAGS.ID change? Restore the saved flags before comparing. */
int inasm_has_cpuid(void);
#pragma aux inasm_has_cpuid = \
    "pushfd" \
    "pop   eax" \
    "mov   ebx,eax" \
    "xor   eax,200000h" \
    "push  eax" \
    "popfd" \
    "pushfd" \
    "pop   eax" \
    "push  ebx" \
    "popfd" \
    "and   eax,200000h" \
    "and   ebx,200000h" \
    "xor   ecx,ecx" \
    "cmp   eax,ebx" \
    "setne cl" \
    parm [] value [ecx] modify [eax ebx];

/* Early Cyrix chips leave the status flags alone after DIV. */
int inasm_cyrix_div_flags(void);
#pragma aux inasm_cyrix_div_flags = \
    "xor   ax,ax" \
    "sahf" \
    "mov   ax,5" \
    "mov   bx,2" \
    "div   bl" \
    "lahf" \
    "xor   ecx,ecx" \
    "cmp   ah,2" \
    "sete  cl" \
    parm [] value [ecx] modify [eax ebx];

/* Save the result in vendor string order, EAX followed by EBX, EDX, ECX. */
void inasm_cpu_id(unsigned leaf, void *info);
#pragma aux inasm_cpu_id = \
    "mov   edi,ebx" \
    "cpuid" \
    "mov   [edi],eax" \
    "mov   4[edi],ebx" \
    "mov   8[edi],edx" \
    "mov   12[edi],ecx" \
    parm [eax] [ebx] modify [ecx edx edi];

/* Keep the index and data port operations together, preserving interrupt state. */
unsigned char inasm_cyrix_read(unsigned char reg);
#pragma aux inasm_cyrix_read = \
    "pushf" \
    "cli" \
    "out   22h,al" \
    "in    al,23h" \
    "popf" \
    parm [al] value [al];

void inasm_cyrix_write(unsigned char reg, unsigned char data);
#pragma aux inasm_cyrix_write = \
    "pushf" \
    "cli" \
    "out   22h,al" \
    "mov   al,bl" \
    "out   23h,al" \
    "popf" \
    parm [al] [bl];

#endif
