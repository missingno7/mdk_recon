#ifndef MDK_LOADING_H
#define MDK_LOADING_H

#include "menu.h"

#pragma pack(1)
typedef struct {
    int active;
    int c1_current, c1_total;
    int c2_current, c2_total;
    char *text;
    int pict_width, pict_height;
    unsigned char *pict;
} LoadingStruct;
#pragma pack()

extern LoadingStruct loading;
void draw_picture(int, int, int, int, unsigned char *);
void loading_update_one(int current, int total);
void CopyProgress(long, long);

#endif
