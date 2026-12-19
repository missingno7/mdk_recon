#ifndef MDK_BSP_OBJECT_H
#define MDK_BSP_OBJECT_H

#include "geometry.h"

/* Capacity of the traversal object list. */
#define DRAW_OBJECT_CAPACITY 192

#pragma pack(1)
typedef struct bsp_object {
    struct bsp_object *next;
    void (*func)(struct bsp_object *);
    float avgz;
    int flags;
    BoundBox bbox;
    union { int id; void *ptr; struct alien_data *alien; struct chunk *debris; } owner;
    unsigned partflags;
} BspObject;
#pragma pack()

#endif
