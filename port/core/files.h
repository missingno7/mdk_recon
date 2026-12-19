/* The original game files, read-only.
 *
 * The game names its files the DOS way, relative to its folder: "MISC\\OPTIONS.BNI". mdk_files_open resolves
 * such a name below the data folder, whatever the separators and, on case-sensitive file systems, the case of
 * the copy on disk. Nothing here writes to the data folder. */
#ifndef MDK_CORE_FILES_H
#define MDK_CORE_FILES_H

#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

/* Use DIR as the data folder if it holds the GOG / CD layout (MISC, TRAVERSE, STREAM, FALL3D). Returns 1, or 0
 * with a message in ERR. */
int mdk_files_set_root(const char *dir, char *err, size_t err_size);
const char *mdk_files_root(void);

/* Resolve NAME below the data folder into PATH. Returns 1 if the file exists. */
int mdk_files_resolve(const char *name, char *path, size_t path_size);

FILE *mdk_files_open(const char *name);

/* Read the whole file into a new buffer (free with free). Returns 1, or 0 with *DATA = NULL. */
int mdk_files_read(const char *name, uint8_t **data, size_t *size);

#endif
