#ifndef MDK_MDKFILE_H
#define MDK_MDKFILE_H

#include <stdio.h>
#include "mdk.h"

typedef void (*Progress)(long done, long total);
typedef void *(*Allocate)(unsigned);

void SavePath(char *, char *);
FILE *OpenData(char *, char *);
FILE *OpenHardDisk(char *, char *);
FILE *OpenScratch(char *, char *);
FILE *file_open(char *, char *, char *);
void CacheData(char *, Progress);
void CacheNamedData(char *, char *, Progress);
void fatal_open_error(const char *);
void fatal_read_error(const char *);

void readBitmap(const char *, int *, int *, byte **, byte *);
void readBinLevel(const char *, byte **, Allocate);
void file_load_whole(const char *, const char *, byte **, Allocate);
int gif_read(FILE *, int *, int *, int *, int *, byte **, byte **);

/* Watcom NT find API. Only the declarations are needed here. */
#pragma pack(1)
struct find_t {
    char reserved[21];
    unsigned char attrib;
    unsigned short wr_time, wr_date;
    unsigned long size;
    char name[256];
};
#pragma pack()
unsigned _dos_findfirst(const char *, unsigned, struct find_t *);
unsigned _dos_findnext(struct find_t *);
unsigned _dos_findclose(struct find_t *);

#endif
