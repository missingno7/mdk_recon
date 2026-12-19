#ifndef MDK_FAN_H
#define MDK_FAN_H

#include "traverse.h"

Fan *FAN_Find(char *name, arena_struct *arena);
Fan *FAN_GetNewFan(arena_struct *arena);
Fan *FAN_Activate(int id, char *name, arena_struct *arena, int direction,
                  int fadetype, float strength);
Fan *FAN_Create(char *name, arena_struct *arena, BoundBox *area,
                int direction, int fadetype, float strength);
int FAN_Check(arena_struct *arena, Point3D *pos, Point3D *vel, int checktype);
int FAN_CheckConveyors(arena_struct *arena, Point3D *pos, Point3D *vel, Triangle *standface);
int FAN_CheckFan(Fan *me, Point3D *pos, Point3D *vel, int checktype);
void FAN_Deactivate(char *name, arena_struct *arena);
void FAN_Show(arena_struct *arena);
void FAN_SetStrength(char *name, arena_struct *arena, float strength, float time);
void FAN_AffectsDamp(arena_struct *arena, char *name, int yesno);
Fan *FAN_ActivateConveyor(int id, char *name, arena_struct *arena, float speed,
                          Point3D *dir, float dU, float dV);
int FAN_FaceIsConveyor(arena_struct *arena, Triangle *f);
void FAN_DeactivateConveyor(char *name, arena_struct *arena);
void FAN_SetConveyorSpeed(char *name, arena_struct *arena, float speed, float time);
void FAN_HandleFans(arena_struct *arena);

#endif
