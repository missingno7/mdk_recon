#ifndef MDK_FLIC_H
#define MDK_FLIC_H

#include <stdio.h>
#include "mdk.h"

typedef struct Movie FLIC;
typedef void (*FLICFN)(FLIC *, byte *);

/* Decoder view of the opaque client fields in movie.h.
 * PC offsets differ from PS1 flic by 0x84 after filename.
 * Keep the existing PC names for filelength, dest, bytesperline and pal. */
#pragma pack(1)
struct Movie {
    FILE *fp;
    char filename[260];
    byte *readptr, *writeptr;
    int loadlengthleft;
    int length;
    unsigned nframes, width, height, defspeed, curframe, speed;
    unsigned f1offset, f2offset, flags;
    byte *pixels;
    int pitch;
    byte palette[768];
    FLICFN Palette256Handler, Palette64Handler, DeltaFLCHandler;
    FLICFN ByteRunHandler, FLICopyHandler;
};
#pragma pack()
int FLIC_Open(char *, struct Movie *, byte, unsigned);
int FLIC_OpenMem(byte *, struct Movie *, byte);
void FLIC_Close(struct Movie *);
void FLIC_FreeTempMemory(void);
int FLIC_NextFrame(struct Movie *);
int FLIC_IsDone(struct Movie *);
void finish_init(int show_flic);

#endif
