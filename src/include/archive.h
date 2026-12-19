#ifndef MDK_ARCHIVE_H
#define MDK_ARCHIVE_H

#include "mdkio.h"

void open_archive(char *);
void binfile_finit(void);
void binfile_init_level(char *name);
byte *binfile_check(char *name);
void binfile_get_raw(char *, byte **);
void binfile_get_bmsz(char *, int *, int *, int *, byte **);
void readBinAlloc(const char *, byte **, Allocate);
void read_bin_file_hd_mem(const char *, byte **, Allocate);
FILE *OpenDirect(char *, char *);
int NameMatches(const char *, const char *, int);
int strmatchul(const char *, const char *);
void password_shift(int, char *, char *);

#endif
