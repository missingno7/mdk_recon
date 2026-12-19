/* Experimental initialized data. Addresses identify oracle evidence only.
 * Keep the two bias constants and the two MDK strings distinct. */
#include "traverse.h"

typedef struct { Point3D pos, rotation; float scale; } CameraKey;

/* 490010. The two bias loads agree in value, but no C owner precedes sprite_draw. */
float remap_bias = 6755399441055744.0f;
/* 490018. Several renderers read this eye selector, none owns the full startup block. */
int stereo_eye = 0;
/* 49001c. Only push_damp reads this provisional flag, outside the startup unit. */
int collide_aliens = 1;
/* 490020. The sole format argument proves the string, not ownership of the following zero word. */
char game_version[] = "1.1";
/* 490028. Shared by main, password and traverse before the level table. */
int cheat_mask = 0;
/* 49002c. The same three units use this latch without a separate placement witness. */
int code_pending = 0;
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
/* 490d4c. Only the radar loop uses this ring beyond the view vectors. */
TexUV radar_ring[6] = {
    { .5f, .866f }, { 1, 0 }, { .5f, -.866f },
    { -.5f, -.866f }, { -1, 0 }, { -.5f, .866f }
};
/* 490d9c. Shared by drawbsp, streamer and traverse outside their anchored data. */
TexUV null_uv = { 0, 0 };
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
/* 491e88. The cylinder follows the unplaced thumper table beyond tr_alien data. */
Point3D strikeCylinder = { 3, 3, 1.5f };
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
