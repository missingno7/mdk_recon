/* Experimental initialized data. Addresses identify oracle evidence only.
 * Keep the two bias constants, the two MDK strings and the two DROP uses distinct. */
#include "traverse.h"
#include "3d_snd2.h"

typedef struct { Point3D pos, rotation; float scale; } CameraKey;

/* 490010. The two bias loads agree in value, but no C owner precedes sprite_draw. */
float remap_bias = 6755399441055744.0f;
/* 490018. Several renderers read this eye selector, none owns the full startup block. */
int stereo_eye = 0;
/* 49001c. Only push_damp reads this provisional flag, outside the startup unit. */
int collide_aliens = 1;
/* 490020. The sole format argument proves the string, not ownership of the following zero word. */
char game_version[] = "1.1";
/* 490028. Shared by main, password and traverse before the unplaced level table. */
int cheat_mask = 0;
/* 49002c. The same three units use this latch without a separate placement witness. */
int code_pending = 0;
/* 490030. start_level scans eight IDs, but the numeric table has no accepted contribution. */
int level_order[8] = { 7, 6, 3, 4, 8, 5, 2, 1 };
/* 490c80. The drawbsp reader precedes drawobj, while this flag follows drawobj data. */
int reverse_bsp_order = 1;
/* 490c90. Only the raster assembler reads this second copy, with no producer fixup. */
float raster_bias = 6755399441055744.0f;
/* 490ca4. One slot per non-null oba_names entry. No accepted byte table before oba_names. */
byte named_parts[] = {
    0x81, 0x83, 0x84, 0x85, 6, 7, 8, 9,
    10, 11, 12, 13, 14, 15, 16, 17,
    0x92, 0x93, 0x94, 0x95, 0x96, 23, 24
};
/* 490d1c. FALL3D_GenerateLUTs reads all 24 levels after oba_names, outside its proven extent. */
byte haze_blend[24] = {
    0, 0, 0, 0, 0, 0, 0, 0, 3, 6, 12, 18,
    24, 48, 72, 96, 120, 144, 168, 192, 215, 230, 245, 255
};
/* 490d34. The only intro reference is still a catalog hypothesis. */
Point3D fall_intro_view = { 0, 0, 0 };
/* 490d40. los2mat must retain its provisional external witness. */
Point3D fall_world_up = { 0, 0, 1 };
/* 490d4c. Only the radar loop uses this ring beyond the provisional view vectors. */
TexUV radar_ring[6] = {
    { .5f, .866f }, { 1, 0 }, { .5f, -.866f },
    { -.5f, -.866f }, { -1, 0 }, { -.5f, .866f }
};
/* 490d9c. Shared by drawbsp, streamer and traverse outside their anchored data. */
TexUV null_uv = { 0, 0 };
/* 490db0. The password toggle and draft camera reader do not prove the start of traverse data. */
int detail_toggle = 1;
/* 490db4. The draft calc_camera stores cannot anchor the leading camera flags. */
int camera_arena = 0;
/* 490db8. Only the unaccepted calc_camera accesses the climb term. */
float climb = 0;
/* 490dbc. Including this draft-only pitch invalidates the traversal data proof. */
float fall_pitch = 0;
/* 490e20. The camera wall test requires its provisional external binding. */
Point3D camera_radius = { .1f, .1f, .1f };
/* 490e2c. The BSP text spans the gap between the provisional radius and the camera keys. */
char bsp_message[32] = "";
/* 490e4c. Only the sniper interpolation loop reads these keys beyond the text buffer. */
CameraKey camera_keys[4] = {
    { { -225, -242, 65 }, { -30, 180, 90 }, 4 },
    { { -203, -242, 107 }, { 0, 180, 0 }, 9 },
    { { -176, -242, 145 }, { 0, 180, 0 }, 9 },
    { { -154, -242, 174 }, { 0, 180, 0 }, 9 }
};
/* 4911d0. Only map_item selects this layout. No byte-array contribution is accepted in optkey. */
char english_keys[128] = {
    0, 1, '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '-', '=', 2, 3,
    'Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P', '[', ']', 4, 5, 'A', 'S',
    'D', 'F', 'G', 'H', 'J', 'K', 'L', ';', '\'', '`', 6, 0, 'Z', 'X', 'C', 'V',
    'B', 'N', 'M', ',', '.', '/', 0, '*', 7, 8, 9, 10, 11, 12, 13, 14,
    15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
    31, 0x80, 0x81, 0x82, 0, 0, 0, 0x83, 0x84, 0, 0, 0, 0, 0, 0, 0,
    0x85, 0, 0x86, 0x87, 0x86, 0, 0x88, 0x89, 0x8a, 0x8b, 0x8c, 0x8d, 0x8e, 0x8f, 0x90, 0x91,
    0x92, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
};
/* 491250. Only map_item selects this layout. No byte-array contribution is accepted in optkey. */
char french_keys[128] = {
    0, 1, '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', ')', '=', 2, 3,
    'A', 'Z', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P', '^', '$', 4, 5, 'Q', 'S',
    'D', 'F', 'G', 'H', 'J', 'K', 'L', 'M', '%', '2', 6, '*', 'W', 'X', 'C', 'V',
    'B', 'N', ',', ';', ':', '!', 'a', '*', 7, 8, 9, 10, 11, 12, 13, 14,
    15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
    31, 0x80, 0x81, 0x82, 'b', 'c', '<', 0x83, 0x84, 'e', 'f', 'g', 'h', 'i', 'j', 'k',
    0x85, 'l', 0x86, 0x87, 0x86, 'm', 0x88, 0x89, 0x8a, 0x8b, 0x8c, 0x8d, 0x8e, 0x8f, 0x90, 0x91,
    0x92, 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z', '?', '?'
};
/* 4912d0. Only map_item selects this layout. No byte-array contribution is accepted in optkey. */
char german_keys[128] = {
    0, 1, '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '\\', '\'', 2, 3,
    'Q', 'W', 'E', 'R', 'T', 'Z', 'U', 'I', 'O', 'P', 0xdc, '+', 4, 5, 'A', 'S',
    'D', 'F', 'G', 'H', 'J', 'K', 'L', 0xd6, 0xc4, '^', 6, '#', 'Y', 'X', 'C', 'V',
    'B', 'N', 'M', ',', '.', '-', 'a', '*', 7, 8, 9, 10, 11, 12, 13, 14,
    15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
    31, 0x80, 0x81, 0x82, 'b', 'c', '<', 0x83, 0x84, 'e', 'f', 'g', 'h', 'i', 'j', 'k',
    0x85, 'l', 0x86, 0x87, 0x86, 'm', 0x88, 0x89, 0x8a, 0x8b, 0x8c, 0x8d, 0x8e, 0x8f, 0x90, 0x91,
    0x92, 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z', '?', '?'
};
/* 491394. optsave edits nine bytes but has no accepted initialized character array. */
char save_name[9] = "";
/* 491e4c. trun_thumper is the sole, provisional table witness. */
int mortar_frames[15] = {
    28, 54, 64, 71, 77, 82, 87, 92,
    97, 102, 107, 112, 117, 122, 127
};
/* 491e88. The cylinder follows the unplaced thumper table beyond tr_alien data. */
Point3D strikeCylinder = { 3, 3, 1.5f };
/* 491ef0. No anchored start between tr_alcmd and the three provisional viewport sizes. */
Bullet *current_mortar = 0;
/* 491ef4. draw_bullet_views must retain this separate provisional size reference. */
int bullet_overlay_left[2] = { 140, 70 };
/* 491efc. draw_bullet_views must retain this separate provisional size reference. */
int bullet_overlay_centre[2] = { 140, 70 };
/* 491f04. draw_bullet_views must retain this separate provisional size reference. */
int bullet_overlay_right[2] = { 140, 70 };
/* 491f24. The two cylinder collision calls use one provisional mortar extent. */
Point3D mortar_extents = { .5f, .5f, .5f };
/* 492030. An unreferenced word after muzzle_frame separates the two animation ranges. */
float jump_speeds[17] = {
    25, 26, 27, 20, 15, 13, 9, 6.6f, 4, .2f, -3, -6.3f, -10, -14, -17, -20, 0
};
/* 492074. The PC second run stops at the cylinder pair outside the anchored animation range. */
float jump_speeds_2[16] = {
    25, 26, 27, 20, 15, 13, 9, 6.6f, 4, .2f, -3, -6.3f, -10, -14, -17, -20
};
/* 4920b4. First PS1 defaultcollcyl element. push_damp requires the PC external witness. */
Point3D air_radius = { .4f, .4f, 2.5f };
/* 4920c0. Second defaultcollcyl element. The ground witness is separately provisional. */
Point3D ground_radius = { .6f, .6f, 2.5f };
/* 4920cc. The sliding sound slot still has a provisional external witness. */
ssam *slide_sample = 0;
/* 4920d0. The braking sound slot still has a provisional external witness. */
ssam *brake_sample = 0;
/* 4920d4. Only the draft snowboard function reads and writes this signed counter. */
int board_airtime = 0;
/* 4920d8. The DROP literal precedes tr_damp CONST, beyond the placed range of tr_bull. */
char *bomb_sound_name = "DROP";
/* 4921fc. Both keyboard paths use this map after key_bits, outside the accepted byte tables. */
unsigned char extended_scan_codes[128] = {
    127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127,
    127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 96, 97, 127, 127,
    127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127,
    127, 127, 127, 127, 127, 99, 127, 100, 101, 127, 127, 127, 127, 127, 127, 127,
    127, 127, 127, 127, 127, 127, 127, 102, 103, 104, 127, 105, 127, 106, 127, 107,
    108, 109, 110, 111, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127,
    127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 112,
    127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127
};
/* 4922bc. Registration needs its own MDK string past the accepted window contribution. */
char window_class[4] = "MDK";
/* 4922c0. Window creation uses a separate title beyond the class string. */
char window_title[4] = "MDK";
/* 4923e4. No code reader identifies the owner of the date pointer after finish. */
char *build_date = "Jun 30 1997";
/* 4923e8. The next HIGHLOW refers to the time, also without a code reader. */
char *build_time = "10:45:57";
