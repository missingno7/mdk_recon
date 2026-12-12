#ifndef MDK_PLAYER_H
#define MDK_PLAYER_H

#include "mdk.h"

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
    char bullets_loaded, bullets_selected;
    unsigned char nbullets_loaded;
    float load_time;
    int bullets[6], deaths, air_strike, savedflags;
} Player;
typedef struct { byte state[200]; float scale[3]; } Camera;
#pragma pack()
extern Player player;
extern Camera camera;
extern float town_ticks, town_duration, last_time_left;

#endif
