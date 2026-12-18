#ifndef MDK_ANIMATION_H
#define MDK_ANIMATION_H

#pragma pack(1)
typedef struct {
    int frames;
    int offset[1];              /* One relative offset for each frame. */
} Animation;
#pragma pack()

#endif
