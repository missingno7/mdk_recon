#ifndef MDK_MDKIO_H
#define MDK_MDKIO_H

#include "namedfile.h"

void fatal_find_error(const char *);
void FatalError(const char *);
void readBin(const char *, byte **);

#endif
