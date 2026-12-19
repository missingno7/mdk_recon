/* Standalone storage experiment. Do not link alongside the existing definitions. */
#include "state.h"
#include "traverse.h"
#include "loading.h"
LoadingStruct loading;
Fan *free_fan;
Fan fans[32];
byte menu_palette[768];
ConfigStruct cddata;
StateStruct quit_game;

#include "3d_snd2.h"
#include "player.h"
Player player;
Camera camera;
Damp damp_loc;
alien_data *free_alien;
Bullet bullets[3];
badguy enemies[80];
alien_data aliens[400];

#include "mdkfile.h"
#include "stream.h"
STREAMER *firstfreestreamer;
#include "fall_3d.h"
FALL3D fall;
extern struct tun stream;
#include "bsp.h"
#include "mdkmem.h"
#include "control_data.h"
MEMBLOCK memblock;
ControlData control;
STREAMER streamers[64];

#include "stream_render.h"
tun stream;
byte *light_luts;
