/* Included first in every native unit on systems other than Windows.
 * The shared game headers spell the Win32 calling conventions and the
 * Watcom/MSVC string functions; on other systems the conventions are empty. */
#ifndef MDK_POSIX_ABI_H
#define MDK_POSIX_ABI_H

#define __stdcall
#define __cdecl
#define __declspec(x)

int stricmp(const char *a, const char *b);
int _stricmp(const char *a, const char *b);

/* The game expects a 15-bit rand() (RAND_MAX 0x7fff), as on Windows. */
#define rand mdk_rand
#define srand mdk_srand
int mdk_rand(void);
void mdk_srand(unsigned int value);

#endif
