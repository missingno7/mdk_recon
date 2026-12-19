#ifndef MDK_MDKFILE_H
#define MDK_MDKFILE_H

#include <stdio.h>
#include "mdk.h"

typedef void (*Progress)(long done, long total);
typedef void *(*Allocate)(unsigned);

void SavePath(char *, char *);
FILE *mdk_fopen_cd(char *name, char *mode);
FILE *mdk_fopen_hd(char *name, char *mode);
FILE *mdk_fopen_level(char *name, char *mode);
FILE *mdk_fopen_levelx(char *name, char *alias, char *mode);
void verify_copy_level(char *, Progress);
void verify_copy_levelx(char *, char *, Progress);
void file_open_error(const char *);
void file_io_error(const char *);

void read_bin_lbm_cd(const char *, int *, int *, byte **, byte *);
void read_bin_file_level_mem(const char *, byte **, Allocate);
void read_bin_file_levelx_mem(const char *, const char *, byte **, Allocate);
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

/* Cache alias header layout. */
#define CACHE_HEADER_BYTES 256
#define CACHE_NAME_OFFSET 4

#endif
