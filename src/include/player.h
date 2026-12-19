#ifndef MDK_PLAYER_H
#define MDK_PLAYER_H

#include "geometry.h"

#pragma pack(1)
typedef struct {
    int type, number;
    float xpos, ypos, xvel, yvel;
    int ixpos, iypos, altype;
} Pickup;

typedef struct {
    int health;
    int pickupsvisible;
    Pickup pickups[5];
    int npickups, activepickup;
    char bullets_loaded;
    signed char bullets_selected; /* Wraps through -1 when cycling backwards. */
    unsigned char nbullets_loaded;
    float load_time;
    int bullets[6], deaths, air_strike, savedflags;  /* bullets[0] counts super chaingun ticks. */
} Player;

/* PS1 cameracam maps the first 200 bytes. PC saves also carry the scale vector. */
typedef struct {
    Point3D vrp, vpn, vup;
    float vup_ang, vpn_ang, vpn_zang, width, zoff, vup_off, defwidth;
    int size[2], centre[2], topleft[2];
    float orth_mat[3][4], norm_mat[3][4];
    float vpn_final_zang, vpn_final_sin_zang, vpn_final_cos_zang;
    int vpn_zang_changed;
} CameraView;
typedef struct { CameraView state; float scale[3]; } Camera;
#pragma pack()
extern Player player;
extern Camera camera;

#endif
