/* The original's inline assembly that only the PC build has: pixel conversion and the x87 control word.
   The names, the arguments and the split are ours (research/inasm/d49/REPORT.md). Pinned like inasm.h (D49). */
#ifndef MDK_INASM_PC_H
#define MDK_INASM_PC_H

#include "mdk.h"

extern unsigned fp_control;

/* One row from 8 bit to 16 bit pixels, from the right, two at a time. */
void inasm_remap_row(unsigned short *dest, const byte *src, unsigned count, const unsigned short *palette);
#pragma aux inasm_remap_row = \
    "sub   ecx,2" \
    "next: xor ebx,ebx" \
    "xor   edx,edx" \
    "mov   bl,[esi+ecx]" \
    "mov   dl,1[ecx+esi]" \
    "mov   bx,[eax+ebx*2]" \
    "mov   dx,[eax+edx*2]" \
    "mov   [edi+ecx*2],bx" \
    "mov   2[edi+ecx*2],dx" \
    "sub   ecx,2" \
    "jae   next" \
    parm [edi] [esi] [ecx] [eax] modify [ebx edx];

/* count pixels, four at a time and then the rest. */
void inasm_remap_pixels(unsigned short *dest, const byte *src, const unsigned short *palette, int count);
#pragma aux inasm_remap_pixels = \
    "push  ebp" \
    "push  ebx" \
    "mov   ebp,eax" \
    "xor   eax,eax" \
    "xor   ebx,ebx" \
    "sub   dword ptr [esp],4" \
    "jb    rest" \
    "next:" \
    "mov   al,[esi]" \
    "mov   bl,1[esi]" \
    "mov   cx,[ebp+eax*2]" \
    "mov   dx,[ebp+ebx*2]" \
    "mov   al,2[esi]" \
    "mov   bl,3[esi]" \
    "mov   [edi],cx" \
    "mov   2[edi],dx" \
    "mov   cx,[ebp+eax*2]" \
    "mov   dx,[ebp+ebx*2]" \
    "add   esi,4" \
    "mov   4[edi],cx" \
    "mov   6[edi],dx" \
    "add   edi,8" \
    "sub   dword ptr [esp],4" \
    "jae   next" \
    "rest: add dword ptr [esp],4" \
    "je    done" \
    "one:  mov al,[esi]" \
    "inc   esi" \
    "mov   cx,[ebp+eax*2]" \
    "mov   [edi],cx" \
    "add   edi,2" \
    "dec   dword ptr [esp]" \
    "jne   one" \
    "done: mov ebp,4[esp]" \
    "add   esp,8" \
    parm [edi] [esi] [eax] [ebx] modify [ecx edx];

/* A video frame of 360 rows with 150 groups of four pixels; skip is the rest of a row in bytes. */
void inasm_remap_frame(unsigned short *dest, const byte *src, const unsigned short *palette, int skip);
#pragma aux inasm_remap_frame = \
    "push  ebp" \
    "mov   ebp,eax" \
    "mov   ecx,360" \
    "push  ebx" \
    "push  ecx" \
    "push  ecx" \
    "row:  mov ecx,150" \
    "xor   eax,eax" \
    "xor   ebx,ebx" \
    "mov   [esp],ecx" \
    "next:" \
    "mov   al,[esi]" \
    "mov   bl,1[esi]" \
    "mov   cx,[ebp+eax*2]" \
    "mov   dx,[ebp+ebx*2]" \
    "mov   al,2[esi]" \
    "mov   bl,3[esi]" \
    "mov   [edi],cx" \
    "mov   2[edi],dx" \
    "mov   cx,[ebp+eax*2]" \
    "mov   dx,[ebp+ebx*2]" \
    "add   esi,4" \
    "mov   4[edi],cx" \
    "mov   6[edi],dx" \
    "add   edi,8" \
    "dec   dword ptr [esp]" \
    "jne   next" \
    "add   edi,8[esp]" \
    "dec   dword ptr 4[esp]" \
    "jne   row" \
    "mov   ebp,12[esp]" \
    "add   esp,16" \
    parm [edi] [esi] [eax] [ebx] modify [ecx edx];

/* The x87 control word. FNSTCW and FLDCW take only a memory operand; the routines move the word through the
   scratch dword fp_control. The getter stores the word and returns the whole dword in EAX, the setter takes the
   new word in EAX, stores the dword and loads it (D49a: what the original reads and writes; names, the unsigned
   type and the split between the two routines are ours). */
unsigned inasm_fnstcw(void);
#pragma aux inasm_fnstcw = \
    "fnstcw word ptr fp_control" \
    "mov   eax,fp_control" \
    parm [] value [eax];

void inasm_fldcw(unsigned control);
#pragma aux inasm_fldcw = \
    "mov   fp_control,eax" \
    "fldcw word ptr fp_control" \
    parm [eax];

void inasm_fp_truncate(void);
#pragma aux inasm_fp_truncate = \
    "fnstcw word ptr fp_control" \
    "or    dword ptr fp_control,0C00h" \
    "fldcw word ptr fp_control" \
    parm [];

#endif
