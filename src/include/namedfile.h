#ifndef MDK_NAMEDFILE_H
#define MDK_NAMEDFILE_H

#include <mdkfile.h>

FILE *mdk_fopen_levelo(char *name, char *alias, char *mode);
int match_name(const char *, const char *, int);

#endif
