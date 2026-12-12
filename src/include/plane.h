#ifndef MDK_PLANE_H
#define MDK_PLANE_H

#include "bsp.h"

#define DOT(pl,p) ((pl).A*(p).x + (pl).B*(p).y + (pl).C*(p).z)
#define DIST(pl,p) (DOT(pl,p) + (pl).D)

#endif
