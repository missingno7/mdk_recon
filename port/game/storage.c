/* Shared game storage and initial values, mdk_recon play/st1.c through st4.c. */
#include "stream_render.h"
#include "stream.h"
#include "fall_3d.h"
#include "world.h"

tun stream;

FALL3D fall;

badguy enemies[80];

alien_data aliens[400];

Fan fans[32];

byte menu_palette[256 * 3];

byte *light_luts;

STREAMER *firstfreestreamer;

Camera camera;

Damp damp_loc;

alien_data *free_alien;

Bullet bullets[3];

Fan *free_fan;

#include <stddef.h>
#include "mdkmem.h"
#include "control_data.h"
#include "config.h"
#include "state.h"
#include "player.h"
#include "level_data.h"
#include "glass.h"
#include "tr_sounds.h"

MEMBLOCK memblock;
ControlData control;
ConfigStruct cddata;
StateStruct quit_game;
Player player;

unsigned char *fontsml;
unsigned char *fontbig;
unsigned char *font8;

struct LevelData level_record;
byte *scope_overlay;
int hole_width;
int hole_height;
int hole_pixels;
byte *hole_bitmap;
struct AlienAnim *holodamp_inflate_anim;
struct AlienAnim *wmibAnim;
struct AlienAnim *strikeAnim;
struct AlienAnim *healthIdle;
struct AlienAnim *nukeAnim;
struct AlienAnim *holoAnim;
struct AlienAnim *healthRun;
struct AlienAnim *thumperAnim;
byte *command_table;

#include "traverse.h"
#include "3d_snd2.h"

typedef struct { Point3D pos, rotation; float scale; } CameraKey;

int stereo_eye = 0;
int collide_aliens = 1;
char game_version[] = "1.1";
int cheat_mask = 0;
int code_pending = 0;
int level_order[8] = { 7, 6, 3, 4, 8, 5, 2, 1 };
int reverse_bsp_order = 1;
byte named_parts[] = {
    0x81, 0x83, 0x84, 0x85, 6, 7, 8, 9,
    10, 11, 12, 13, 14, 15, 16, 17,
    0x92, 0x93, 0x94, 0x95, 0x96, 23, 24
};
byte haze_blend[24] = {
    0, 0, 0, 0, 0, 0, 0, 0, 3, 6, 12, 18,
    24, 48, 72, 96, 120, 144, 168, 192, 215, 230, 245, 255
};
Point3D fall_intro_view = { 0, 0, 0 };
Point3D fall_world_up = { 0, 0, 1 };
TexUV radar_ring[6] = {
    { .5f, .866f }, { 1, 0 }, { .5f, -.866f },
    { -.5f, -.866f }, { -1, 0 }, { -.5f, .866f }
};
TexUV null_uv = { 0, 0 };
int detail_toggle = 1;
int camera_arena = 0;
float climb = 0;
float fall_pitch = 0;
Point3D camera_radius = { .1f, .1f, .1f };
char bsp_message[32] = "";
CameraKey camera_keys[4] = {
    { { -225, -242, 65 }, { -30, 180, 90 }, 4 },
    { { -203, -242, 107 }, { 0, 180, 0 }, 9 },
    { { -176, -242, 145 }, { 0, 180, 0 }, 9 },
    { { -154, -242, 174 }, { 0, 180, 0 }, 9 }
};
char english_keys[128] = {
    0, 1, '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '-', '=', 2, 3,
    'Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P', '[', ']', 4, 5, 'A', 'S',
    'D', 'F', 'G', 'H', 'J', 'K', 'L', ';', '\'', '`', 6, 0, 'Z', 'X', 'C', 'V',
    'B', 'N', 'M', ',', '.', '/', 0, '*', 7, 8, 9, 10, 11, 12, 13, 14,
    15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
    31, (char)0x80, (char)0x81, (char)0x82, 0, 0, 0, (char)0x83, (char)0x84, 0, 0, 0, 0, 0, 0, 0,
    (char)0x85, 0, (char)0x86, (char)0x87, (char)0x86, 0, (char)0x88, (char)0x89, (char)0x8a, (char)0x8b, (char)0x8c, (char)0x8d, (char)0x8e, (char)0x8f, (char)0x90, (char)0x91,
    (char)0x92, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
};
char french_keys[128] = {
    0, 1, '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', ')', '=', 2, 3,
    'A', 'Z', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P', '^', '$', 4, 5, 'Q', 'S',
    'D', 'F', 'G', 'H', 'J', 'K', 'L', 'M', '%', '2', 6, '*', 'W', 'X', 'C', 'V',
    'B', 'N', ',', ';', ':', '!', 'a', '*', 7, 8, 9, 10, 11, 12, 13, 14,
    15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
    31, (char)0x80, (char)0x81, (char)0x82, 'b', 'c', '<', (char)0x83, (char)0x84, 'e', 'f', 'g', 'h', 'i', 'j', 'k',
    (char)0x85, 'l', (char)0x86, (char)0x87, (char)0x86, 'm', (char)0x88, (char)0x89, (char)0x8a, (char)0x8b, (char)0x8c, (char)0x8d, (char)0x8e, (char)0x8f, (char)0x90, (char)0x91,
    (char)0x92, 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z', '?', '?'
};
char german_keys[128] = {
    0, 1, '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '\\', '\'', 2, 3,
    'Q', 'W', 'E', 'R', 'T', 'Z', 'U', 'I', 'O', 'P', (char)0xdc, '+', 4, 5, 'A', 'S',
    'D', 'F', 'G', 'H', 'J', 'K', 'L', (char)0xd6, (char)0xc4, '^', 6, '#', 'Y', 'X', 'C', 'V',
    'B', 'N', 'M', ',', '.', '-', 'a', '*', 7, 8, 9, 10, 11, 12, 13, 14,
    15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
    31, (char)0x80, (char)0x81, (char)0x82, 'b', 'c', '<', (char)0x83, (char)0x84, 'e', 'f', 'g', 'h', 'i', 'j', 'k',
    (char)0x85, 'l', (char)0x86, (char)0x87, (char)0x86, 'm', (char)0x88, (char)0x89, (char)0x8a, (char)0x8b, (char)0x8c, (char)0x8d, (char)0x8e, (char)0x8f, (char)0x90, (char)0x91,
    (char)0x92, 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z', '?', '?'
};
char save_name[9] = "";
int mortar_frames[15] = {
    28, 54, 64, 71, 77, 82, 87, 92,
    97, 102, 107, 112, 117, 122, 127
};
Point3D strikeCylinder = { 3, 3, 1.5f };
Bullet *current_mortar = 0;
int bullet_overlay_left[2] = { 140, 70 };
int bullet_overlay_centre[2] = { 140, 70 };
int bullet_overlay_right[2] = { 140, 70 };
Point3D mortar_extents = { .5f, .5f, .5f };
float jump_speeds[17] = {
    25, 26, 27, 20, 15, 13, 9, 6.6f, 4, .2f, -3, -6.3f, -10, -14, -17, -20, 0
};
float jump_speeds_2[16] = {
    25, 26, 27, 20, 15, 13, 9, 6.6f, 4, .2f, -3, -6.3f, -10, -14, -17, -20
};
Point3D air_radius = { .4f, .4f, 2.5f };
Point3D ground_radius = { .6f, .6f, 2.5f };
ssam *slide_sample = 0;
ssam *brake_sample = 0;
int board_airtime = 0;
char *bomb_sound_name = "DROP";

#include "message.h"
unsigned short fp_mode;

MESSAGES msg;
int display_row;
int previous_mode;
matdef stream_light;

float slide_slope_x;
float slide_slope_y;
float slide_heading;
