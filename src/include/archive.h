#ifndef MDK_ARCHIVE_H
#define MDK_ARCHIVE_H

#include "mdkio.h"

void open_archive(char *);
void close_archive(void);
void bni_load(char *);
byte *resource_exists(char *);
void get_resource(char *, byte **);
void get_resource_image(char *, int *, int *, int *, byte **);
void readBinAlloc(const char *, byte **, Allocate);
void readBinLocal(const char *, byte **, Allocate);
FILE *OpenDirect(char *, char *);
int NameMatches(char *, char *, int);
int strmatchul(char *, char *);
void password_shift(int, char *, char *);

#endif
