#ifndef MDK_TR_BULL_H
#define MDK_TR_BULL_H
#include "camera.h"
#include "traverse.h"
typedef Bullet bullet_data;
typedef void (*bullet_move_fn)(bullet_data *);
#include "xform3d.h"

typedef char bullet_size_check[sizeof(bullet_data)==252 ? 1 : -1];
extern bullet_data bullets[3];
extern arena_struct *damp_arena, *damp_arenashow;
extern int damp_mat_loading, drawscreen, stereo, g_frame_ticks;
extern float atan2_deg(float, float);
extern void arena_build_drawlist(arena_struct *);
extern void BulletMoveHome(bullet_data *), BulletMoveGrenade(bullet_data *);
extern void BulletMoveGrenadePath(bullet_data *), BulletMoveNormal(bullet_data *);
#endif
