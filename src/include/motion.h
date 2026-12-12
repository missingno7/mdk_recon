#ifndef MDK_MOTION_H
#define MDK_MOTION_H
#include "bsp.h"
#include "traverse.h"

/* PC views into the opaque ranges in traverse.h. The transform matrix
 * starts at 0x7c, overlapping the shared saveId view by one word. */
#pragma pack(1)
typedef struct {
    Point3D pos, origin, vel;
    float speed, maxspeed, accel, decel, ainertia, ginertia;
    float vpn, last_vpn, tilt, scale, flooroff;
} AlienMotion;
typedef struct {
    float tform[12], rmat[12], frameno, framespd;
    short iframeno;
} AlienTransform;
#pragma pack()

#define MOTION(a) (*(AlienMotion *)(a)->motion)
#define TRANSFORM(a) (*(AlienTransform *)&(a)->saveId)
#define ANIM_PAUSE(a) (*(short *)(a)->commandState)
#define HIDE_FLAGS(a) (*(unsigned long *)((a)->lines + 8))

extern arena_struct *damp_arena;
#endif
