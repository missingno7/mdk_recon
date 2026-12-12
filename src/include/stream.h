#ifndef MDK_STREAM_H
#define MDK_STREAM_H

#include "traverse.h"

#pragma pack(1)
typedef struct streamer {
    struct streamer *next;
    alien_data *alien;
    Object *object;
    float *mat;
    int length, maxlength, nparts, writeindex, readindex;
    Point3D *p[4];
    Point3D vertices[32][4];
} STREAMER;
#pragma pack()
extern STREAMER *firstfreestreamer;

#endif
