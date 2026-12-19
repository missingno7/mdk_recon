/* Portable definitions in game/inasm.c. */
#ifndef MDK_INASM_CPU_H
#define MDK_INASM_CPU_H

/* PC cycle counter. Only the low half is used. */
unsigned inasm_timestamp(void);

/* Does EFLAGS.ID change? Restore the saved flags before comparing. */
int inasm_has_cpuid(void);

/* Early Cyrix chips leave the status flags alone after DIV. */
int inasm_cyrix_div_flags(void);

/* Save the result in vendor string order, EAX followed by EBX, EDX, ECX. */
void inasm_cpu_id(unsigned leaf, void *info);

/* Keep the index and data port operations together, preserving interrupt state. */
unsigned char inasm_cyrix_read(unsigned char reg);

void inasm_cyrix_write(unsigned char reg, unsigned char data);

#endif
