#ifndef MDK_ALIEN_VIEWS_H
#define MDK_ALIEN_VIEWS_H

#include "motion.h"

/* PC views within alien_data. The three script slots also carry pickup state. */
#pragma pack(1)
typedef struct { unsigned short atype; byte alive, dummy; } AlienKind;
typedef struct { int minsx, minsy, maxsx, maxsy; float minz, maxz; } ScreenBounds;
typedef struct { Point3D lastpos, moved; BoundBox bbox; } AlienContact;
typedef struct { Point3D *cowTarget; float cowTime; int pickupType; } PickupState;
#pragma pack()

#define ALIEN_KIND(a) (*(AlienKind *)&(a)->type)
#define SCREEN_BOUNDS(a) (*(ScreenBounds *)(a)->bounds)
#define CONTACT(a) (*(AlienContact *)(a)->collision)
#define PICKUP_STATE(a) (*(PickupState *)&(a)->context)

int setup_alien_draw(alien_data *);
float atan2_deg(float, float);
int find_named_enemy(char *);

#endif
