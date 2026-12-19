/* Portable definitions in game/inasm.c. */
#ifndef MDK_INASM_PC_H
#define MDK_INASM_PC_H

#include "mdk.h"

/* One row from 8 bit to 16 bit pixels, from the right, two at a time. */
void inasm_remap_row(unsigned short *dest, const byte *src, unsigned count, const unsigned short *palette);

/* count pixels, four at a time and then the rest. */
void inasm_remap_pixels(unsigned short *dest, const byte *src, const unsigned short *palette, int count);

/* A video frame of 360 rows with 150 groups of four pixels; skip is the rest of a row in bytes. */
void inasm_remap_frame(unsigned short *dest, const byte *src, const unsigned short *palette, int skip);

/* The x87 control word. FNSTCW and FLDCW take only a memory operand; the routines move the word through the
   scratch dword fp_control. The getter stores the word and returns the whole dword in EAX, the setter takes the
   new word in EAX, stores the dword and loads it (D49a: what the original reads and writes; names, the unsigned
   type and the split between the two routines are ours). */
unsigned inasm_fnstcw(void);

void inasm_fldcw(unsigned control);

void inasm_fp_truncate(void);

#endif
