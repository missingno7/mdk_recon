/* Shared zero-fill storage between streamers and loading in MDKD3D.
 * The addresses establish extents, not a translation unit boundary. */
#include "stream_render.h"
#include "stream.h"
#include "fall_3d.h"
#include "world.h"

/* STREAM_init clears this, but stream.c follows state_scale in D39 order. */
tun stream;

/* fall_3d.c already has a separate BSS contribution at 00501460. */
FALL3D fall;

/* Fall, stream, stats and traversal all reset the same model pool. */
badguy enemies[80];

/* The same four modes build a free list in this shared actor pool. */
alien_data aliens[400];

/* Traversal builds the list and fan.c consumes it. Neither owns this interval yet. */
Fan fans[32];

/* Main fills the first 64 colours and traversal supplies the remaining 192. */
byte menu_palette[256 * 3];

/* Fall, stream and traversal install their own LUTs for the rasterizer. */
byte *light_luts;

/* streamer.c owns the nodes at 00501574, separated from this head by the pools. */
STREAMER *firstfreestreamer;

/* Both MDK_SetupGame and traversal_setdefaults clear the saved camera. */
Camera camera;

/* Traversal clears the player and savegame serializes it, with no placement for either here. */
Damp damp_loc;

/* The current mode initializes this head independently of the alien array's storage. */
alien_data *free_alien;

/* Traversal clears these, savegame stores them and tr_bull updates them. */
Bullet bullets[3];

/* Traversal links the pool and fan.c allocates entries through this head. */
Fan *free_fan;

typedef char EnemySize[sizeof(badguy) == 136 ? 1 : -1];
typedef char FanSize[sizeof(Fan) == 72 ? 1 : -1];
typedef char BulletSize[sizeof(Bullet) == 252 ? 1 : -1];
typedef char DampSize[sizeof(Damp) == 724 ? 1 : -1];
typedef char CameraSize[sizeof(Camera) == 212 ? 1 : -1];
