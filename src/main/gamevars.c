/* The PC images establish the shared layout. In MDKD3D these 20 objects
 * occupy 470943 bytes starting at 00501474. MDK95 and MDK3DFX repeat the
 * relative offsets and sizes with a 12-byte shorter config record.
 * The name follows PS1 GAMEVARS.CPP. The original PC file, its membership
 * and its exact place in the link are inferred. Watcom orders the objects
 * by size and declaration group, so the include boundaries matter.
 */
#include "state.h"
#include "traverse.h"
#include "loading.h"

LoadingStruct loading;
Fan *free_fan;
Fan fans[32];
byte menu_palette[256 * 3];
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

/* Only the 32-bit build has the original pointer sizes. */
#define CHECK_SIZE(name, bytes) typedef char name##_size[sizeof(void *) != 4 || sizeof(name) == (bytes) ? 1 : -1]
CHECK_SIZE(memblock, 48);
CHECK_SIZE(control, 208);
CHECK_SIZE(streamers, 101632);
CHECK_SIZE(stream, 26160);
CHECK_SIZE(fall, 480);
CHECK_SIZE(enemies, 10880);
CHECK_SIZE(aliens, 325600);
CHECK_SIZE(fans, 2304);
CHECK_SIZE(menu_palette, 768);
CHECK_SIZE(camera, 212);
CHECK_SIZE(damp_loc, 724);
CHECK_SIZE(bullets, 756);
CHECK_SIZE(loading, 36);
CHECK_SIZE(cddata, 682);
CHECK_SIZE(quit_game, 198);
CHECK_SIZE(player, 239);
#undef CHECK_SIZE
