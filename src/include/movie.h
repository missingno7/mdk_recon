#ifndef MDK_MOVIE_H
#define MDK_MOVIE_H

#include "mdk.h"

#pragma pack(1)
struct Movie {
    unsigned char header[0x114];
    int length;
    unsigned char stream[0x24];
    unsigned char *pixels;
    int pitch;
    unsigned char palette[768];
    unsigned char state[0x14];
};
#pragma pack()
int open_movie(char *, struct Movie *, int, int);
int open_memory_movie(byte *, struct Movie *, int);
void close_movie(struct Movie *);
void reset_movie(void);
void advance_movie(struct Movie *);
int movie_done(struct Movie *);
void start_finish(int);

#endif
