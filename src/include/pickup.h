#ifndef MDK_PICKUP_H
#define MDK_PICKUP_H

#include "alien_views.h"
#include "world.h"
#include "player.h"

#pragma pack(1)
typedef struct { Point3D lastloc; byte movementState[24]; float vpn; } DampMovement;
typedef struct { byte viewState[56]; int sniper_mode, sniper_ready; } DampView;
typedef struct { int arenaShowOn, anim; } DampCamera;
#pragma pack()
#define DAMP_MOVE (*(DampMovement *)damp_loc.motion)
#define DAMP_VIEW (*(DampView *)damp_loc.view)
#define DAMP_CAMERA (*(DampCamera *)damp_loc.camera)

#endif
