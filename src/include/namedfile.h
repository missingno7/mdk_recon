#ifndef MDK_NAMEDFILE_H
#define MDK_NAMEDFILE_H

#include "mdkfile.h"

FILE *OpenNamedScratch(char *, char *, char *);
int match_name(char *, char *, int);

#endif
