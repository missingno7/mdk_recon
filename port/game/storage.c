/* Native initial values still without shared definitions in src/. */
#include "traverse.h"
#include "3d_snd2.h"

typedef struct { Point3D pos, rotation; float scale; } CameraKey;

int stereo_eye = 0;
int collide_aliens = 1;
char game_version[] = "1.1";
int cheat_mask = 0;
int code_pending = 0;
int reverse_bsp_order = 1;
byte named_parts[] = {
    0x81, 0x83, 0x84, 0x85, 6, 7, 8, 9,
    10, 11, 12, 13, 14, 15, 16, 17,
    0x92, 0x93, 0x94, 0x95, 0x96, 23, 24
};
TexUV radar_ring[6] = {
    { .5f, .866f }, { 1, 0 }, { .5f, -.866f },
    { -.5f, -.866f }, { -1, 0 }, { -.5f, .866f }
};
TexUV null_uv = { 0, 0 };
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
Point3D strikeCylinder = { 3, 3, 1.5f };
