#ifndef MDK_FALL_RADAR_H
#define MDK_FALL_RADAR_H

#include "mdk.h"

#pragma pack(1)
typedef struct { byte v1, v2, v3, band; } RadarFace;
typedef struct { RadarFace faces[46]; } RadarMesh;
#pragma pack()

#endif
