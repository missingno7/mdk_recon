#ifndef MDK_ANIMATION_H
#define MDK_ANIMATION_H

#pragma pack(1)
typedef struct {
    int frames;
    int offset[1]; /* One relative offset per sprite frame in this variable-length tail. */
} Animation;
#pragma pack()

#endif
