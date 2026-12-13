#ifndef MDK_TR_ALCMD_H
#define MDK_TR_ALCMD_H

#include "tr_damp.h"
#include "mac_names.h"

/* Mac spellings for functions already referenced under PC working names. */
#define give_order command_objects
#define give_order2 command_object
#define anim_find_localban arena_find_animation
#define anim_resolve resolve_anim_ref
#define move_home_fix plan_move
#define ALIEN_BlowPartOffNoBlood blow_off_parts_if_detail
#define run_state run_hit_script
#define find_max_id enemy_max_instance
#define find_door_alien find_connector
#define GenerateBLUPos local_to_world

/* PS1 spelling where the PC operations also identify the object. */
#define dampyvpn target_yaw
#define dampyloc target_position
#define bsphitpos shatter_position
#define bsphitdir shatter_direction

/* PC views within the shared alien_data record. */
#pragma pack(1)
typedef struct { float vars[4]; int flags, depth; } ScriptVars;
typedef struct {
    BoundBox box;
    Point3D push;
    byte count, total;
    unsigned short max_hp;
    Point3D diff;
} StuckState;
typedef union { byte *dptr; Point3D pos; } CmdParms;
typedef union { Point3D delta; float offset[3]; } LocalHit;
typedef struct dampy_teleport {
    arena_struct *newarena;
    float x, y, z, vpn;
} dampy_teleport;
#pragma pack()

#define damp_teleport (*(dampy_teleport *)&damp_loc.teleport)
#define SCRIPT(a) (*(ScriptVars *)(a)->vars)
#define STUCK(a) (*(StuckState *)(a)->limits)
#define ID(a) ((a)->soundFrame >> 16)
#define TIMERS(a) ((short *)(a)->timers)

#endif
