#ifndef MDK_MOUSE_H
#define MDK_MOUSE_H

#include "control.h"

#pragma pack(1)
typedef struct {
    int pointer_x, pointer_y, wheel_total, buttons;
    union {
        struct { int mouse_dx, mouse_dy, wheel_delta; };
        int delta[3];
    };
} MouseStruct;
#pragma pack()
/* The symbol database registers this record under its first field. */
#define mouse pointer_x
extern MouseStruct mouse;

#endif
