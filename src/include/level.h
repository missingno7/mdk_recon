#ifndef MDK_LEVEL_H
#define MDK_LEVEL_H

#include "geometry.h"
struct BspNode;
void arena_parse_world(byte *, int *, int *, int *, int *, char **,
                       struct BspNode **, Triangle **, Point3D **, byte **);

#endif
