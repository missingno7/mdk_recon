#ifndef MDK_MDKIO_H
#define MDK_MDKIO_H

#include "namedfile.h"

void data_find_error(const char *);
void FatalError(const char *);
void read_bin_file_cd(const char *, byte **);

#endif
