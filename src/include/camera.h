#ifndef MDK_CAMERA_H
#define MDK_CAMERA_H

#include "player.h"
#include "geometry.h"

/* PS1 cameracam maps the first 200 bytes of the PC Camera. */
#pragma pack(1)
typedef struct {
    Point3D vrp, vpn, vup;
    float vup_ang, vpn_ang, vpn_zang, width, zoff, vup_off, defwidth;
    int size[2], centre[2], topleft[2];
    float orth_mat[3][4], norm_mat[3][4];
    float vpn_final_zang, vpn_final_sin_zang, vpn_final_cos_zang;
    int vpn_zang_changed;
} CameraView;
#pragma pack()
#define VIEW (*(CameraView *)camera.state)
typedef char CameraViewSize[sizeof(CameraView) == sizeof(camera.state) ? 1 : -1];

#endif
