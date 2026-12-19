/* PC storage whose original contributing objects are still open. */
#include <stddef.h>
#include "mdkmem.h"
#include "control_data.h"
#include "config.h"
#include "state.h"
#include "player.h"
#include "level_data.h"
#include "glass.h"
#include "tr_sounds.h"

typedef char MemorySize[sizeof(MEMBLOCK) == 48 ? 1 : -1];
typedef char ControlSize[sizeof(ControlData) == 208 ? 1 : -1];
typedef char ControlSlots[offsetof(ControlData, item1) == 168 ? 1 : -1];
typedef char ConfigSize[sizeof(ConfigStruct) == 682 ? 1 : -1];
typedef char ConfigKeys[offsetof(ConfigStruct, key) == 526 ? 1 : -1];
typedef char StateSize[sizeof(StateStruct) == 198 ? 1 : -1];
typedef char StateModes[offsetof(StateStruct, menu_mode) == 5 ? 1 : -1];
typedef char PlayerSize[sizeof(Player) == 239 ? 1 : -1];
typedef char PlayerClip[offsetof(Player, load_time) == 199 ? 1 : -1];
typedef char SoundSize[sizeof(TraverseSounds) == 152 ? 1 : -1];
typedef char GlassSize[sizeof(GlassColours) == 1536 ? 1 : -1];
typedef char CommandSizeOffset[offsetof(struct LevelData, command_size) == 16 ? 1 : -1];

/* WinMain clears this block, but memblock.c is outside the GAMEVARS interval. */
MEMBLOCK memblock;
/* Adjacent to memblock on three PC builds. No PC GAMEVARS unit identified. */
ControlData control;
/* readcfg.c owns the defaults and key table, its BSS is elsewhere. */
ConfigStruct cddata;
/* WinMain clears the state between config and player, outside main.c's BSS. */
StateStruct quit_game;
/* MDK_SetupGame clears it, but mdkinit.c is outside the shared PC block. */
Player player;

/* gf_font_init sets all three, but D39 cannot span the missing GAMEVARS unit. */
unsigned char *fontsml;
/* The second font slot has no independent placement across the GAMEVARS gap. */
unsigned char *fontbig;
/* The last font slot leaves four bytes before gfx_rle that D39 cannot explain. */
unsigned char *font8;

/* SAVE reads the CMI size at +16. Defining this group in traverse.c changes draw_arena. */
struct LevelData arena_list_record;
/* SNIPERS2 is loaded in traversal, with no established owner for this slot. */
byte *scope_overlay;
/* BHOLE width output. The bitmap outputs have no proven BSS placement. */
int hole_width;
/* BHOLE height output. The bitmap outputs have no proven BSS placement. */
int hole_height;
/* BHOLE pixel count. The bitmap outputs have no proven BSS placement. */
int hole_pixels;
/* BHOLE image output. The bitmap outputs have no proven BSS placement. */
byte *hole_bitmap;
/* SW_DUM_I is shared with pickups. The animation slots lack PC order proof. */
struct AlienAnim *holodamp_inflate_anim;
/* SW_INTER is shared with thrown pickups. Its owner is unplaced. */
struct AlienAnim *wmibAnim;
/* X_STRIKB is read in strikean.c. Its loader's BSS order is open. */
struct AlienAnim *strikeAnim;
/* H150_I matches the PS1 role, but the PC animation order is open. */
struct AlienAnim *healthIdle;
/* SW_NUKE is shared with thrown pickups. Its owner is unplaced. */
struct AlienAnim *nukeAnim;
/* SW_DUM_M is shared with the decoy handler. Its owner is unplaced. */
struct AlienAnim *holoAnim;
/* H150_R matches the PS1 role, but the PC animation order is open. */
struct AlienAnim *healthRun;
/* SW_THUMP is shared with thrown pickups. Its owner is unplaced. */
struct AlienAnim *thumperAnim;
/* Traversal and the renderer share this DTI pointer. PC placement is open. */
byte *g_sky_pixels;
/* The CMI base is shared with SAVE and the interpreter. Its last-slot order is unproved. */
byte *command_table;
