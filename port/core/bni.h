/* BNI archives (MISC\OPTIONS.BNI and the level archives).
 *
 * From mdk_recon src/main/bni.c and src/share/readbin.c (readBinAlloc): the file is a 32-bit size followed by
 * the archive; the archive starts with a 32-bit entry count, then 16-byte entries of a 12-byte NUL-padded name and
 * a 32-bit offset from the archive's start. Names compare exactly, as the original's strmatch does. */
#ifndef MDK_CORE_BNI_H
#define MDK_CORE_BNI_H

#include <stddef.h>
#include <stdint.h>

typedef struct {
    uint8_t *file;        /* the whole file, owned */
    const uint8_t *data;  /* the archive: file + 4 */
    size_t size;          /* archive bytes */
    uint32_t count;
} MdkArchive;

/* Check the table: every offset inside the archive and the entries in ascending order. Returns 1, or 0. */
int mdk_bni_parse(MdkArchive *archive, uint8_t *file, size_t file_size);
int mdk_bni_load(MdkArchive *archive, const char *name);
void mdk_bni_free(MdkArchive *archive);

/* The entry's bytes up to the next entry (or the end), or NULL (binfile_check). */
const uint8_t *mdk_bni_find(const MdkArchive *archive, const char *name, size_t *size);

#endif
