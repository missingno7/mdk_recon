#ifndef MDK_CAMERA_H
#define MDK_CAMERA_H

#include "player.h"

#define VIEW camera.state
typedef char CameraViewSize[(sizeof(void *) != 4 || (sizeof(CameraView) == 200)) ? 1 : -1];

#endif
