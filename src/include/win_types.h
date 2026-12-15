#ifndef MDK_WIN_TYPES_H
#define MDK_WIN_TYPES_H

/* From winnt.h. The type is not used by name here, but declaring it gives the _BSS of a file that sees it 16-byte alignment, as
 * the data addresses show for the files that use the renderer (D47). */
typedef __int64 LONGLONG;

#endif
