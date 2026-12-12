#ifndef MDK_MOUSE_H
#define MDK_MOUSE_H

#include "control.h"

/* PC input state starts at pointer_x and ends immediately before keyinput. */
#pragma pack(1)
typedef struct {
    int pointer_x, pointer_y, z, keys;
    union {
        struct { int mouse_dx, mouse_dy, rz; };
        int delta[3];
    };
} MouseStruct;
#pragma pack()
#define mouse (*(MouseStruct *)&pointer_x)

#endif
