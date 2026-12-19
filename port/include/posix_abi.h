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

#endif
