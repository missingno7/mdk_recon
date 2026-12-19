/* Inferred path main/fan.c from the TU map. No retail source path in this range. */
/* PC layout inferred from the loads and stores, names from FAN.CPP. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "chunks.h"

/* Fan.script holds the name in this module. The remaining fields start at +12. */
#pragma pack(1)
typedef struct hotspot_struct Hotspot;
typedef struct {
    int id, direction, fadetype;
    float strength;
    int affectflags;
    BoundBox area;
    float totaldU, totaldV, targetstr, strchangespeed;
} FanState;
#pragma pack()

extern Fan *free_fan;

typedef char FanSizeCheck[(sizeof(void *) != 4 || (sizeof(FanState) == sizeof(((Fan *)0)->state))) ? 1 : -1];
#define STATE(f) (*(FanState *)(f)->state)
extern void DrawAxisBox(Point3D *a, Point3D *b);
extern chunk *CHUNK_GetNewChunk(chunk *parent, int priority);
extern void CHUNK_Setup(chunk *, Point3D *, float, unsigned char, signed char);
int FAN_CheckFan(Fan *, Point3D *, Point3D *, int);
#include "fields.h"

enum { CONVEYOR = -1, FAN_HOTSPOT = 7 };

/* Both not-found paths omit the string argument in the PC executable. */
#ifdef MDK_NATIVE
#define FAN_NOT_FOUND(buffer, name) sprintf(buffer, "Fan %s not found", name)
#else
/* The original format expects a name that this argument list omits. Keep the PC diagnostic expression. */
#define FAN_NOT_FOUND(buffer, name) sprintf(buffer, "Fan %s not found")
#endif

Fan *FAN_Find(char *name, arena_struct *arena)
{
    Fan *me;
    for (me = arena->fans; me; me = me->next)
        if (!_stricmp(me->script, name))
            return me;
    return NULL;
}

Fan *FAN_GetNewFan(arena_struct *arena)
{
    Fan *me;
    if (!free_fan) {
        debug_error("No spare fans");
        return NULL;
    }
    me = free_fan;
    free_fan = free_fan->next;
    if (arena) {
        me->next = arena->fans;
        arena->fans = me;
    }
    me->arena = arena;
    return me;
}

Fan *FAN_Activate(int id, char *name, arena_struct *arena, int direction,
                  int fadetype, float strength)
{
    Fan *me;
    Hotspot *h = NULL;
    int i = 0;
    char mess[256];

    if (i < arena->nhot) {
        Hotspot *spot = arena->hotlist;
        do {
            if (spot->type == FAN_HOTSPOT && spot->id == id) {
                h = spot;
                break;
            }
            spot++;
        } while (++i < arena->nhot);
    }
    if (!h) {
        sprintf(mess, "cannot find fan hotspot id %d for fan %s", id, name);
        debug_error(mess);
        return NULL;
    }
    me = FAN_GetNewFan(arena);
    if (!me)
        return NULL;
    STATE(me).id = id;
    me->script = name;
    STATE(me).area.min.x = h->area.min.x;
    STATE(me).area.min.y = h->area.min.y;
    STATE(me).area.min.z = h->area.min.z - 0.5;
    STATE(me).area.max.x = h->area.max.x;
    STATE(me).area.max.y = h->area.max.y;
    STATE(me).area.max.z = h->area.max.z;
    if (fadetype == 6)
        /* Fade six treats the supplied strength as timing and derives a speed from the fan height. */
        strength = (h->area.max.z - h->area.min.z) / (strength - 0.5);
    STATE(me).direction = direction;
    STATE(me).fadetype = fadetype;
    STATE(me).strength = strength;
    STATE(me).targetstr = STATE(me).strength;
    STATE(me).strchangespeed = 0;
    STATE(me).affectflags = -1;
    return me;
}

Fan *FAN_Create(char *name, arena_struct *arena, BoundBox *area,
                    int direction, int fadetype, float strength)
{
    Fan *me = FAN_GetNewFan(arena);
    if (!me)
        return NULL;
    if (fadetype == 6)
        strength = (area->max.z - area->min.z) / (strength - 0.5);
    me->script = name;
    STATE(me).id = 0;
    STATE(me).area = *area;
    STATE(me).area.min.z -= 0.5;
    STATE(me).direction = direction;
    STATE(me).fadetype = fadetype;
    STATE(me).strength = strength;
    STATE(me).targetstr = STATE(me).strength;
    STATE(me).strchangespeed = 0;
    STATE(me).affectflags = -1;
    return me;
}

int FAN_Check(arena_struct *arena, Point3D *pos, Point3D *vel, int checktype)
{
    Fan *me;
    int ret = 0;
    if (!arena)
        return 0;
    for (me = arena->fans; me; me = me->next)
        if (STATE(me).fadetype != CONVEYOR)
            ret |= FAN_CheckFan(me, pos, vel, checktype);
    return ret;
}

#define CONVEYOR_ID(f) (((f)->extra.flags & 0xff000000) >> 24)

int FAN_CheckConveyors(arena_struct *arena, Point3D *pos, Point3D *vel, Triangle *standface)
{
    Fan *me = arena->fans;
    int ret = 0;
    if (!standface)
        return 0;
    while (me) {
        if (STATE(me).fadetype == CONVEYOR && CONVEYOR_ID(standface) == STATE(me).id) {
            vel->x += STATE(me).area.min.x * STATE(me).strength * g_timing.g_frame_dt;
            vel->y += STATE(me).area.min.y * STATE(me).strength * g_timing.g_frame_dt;
            vel->z += STATE(me).area.min.z * STATE(me).strength * g_timing.g_frame_dt;
        }
        me = me->next;
    }
    /* The original return value stays zero even when a conveyor changes velocity. */
    return ret;
}

float wobble = 0;

int FAN_CheckFan(Fan *me, Point3D *pos, Point3D *vel, int checktype)
{
#pragma pack(1)
    struct { float dist, speed; } motion;
#pragma pack()
    static int speeddir = 1;
    if (!(STATE(me).affectflags & checktype) ||
        pos->x < STATE(me).area.min.x || pos->x > STATE(me).area.max.x ||
        pos->y < STATE(me).area.min.y || pos->y > STATE(me).area.max.y ||
        pos->z < STATE(me).area.min.z || pos->z > STATE(me).area.max.z + 5.0)
        return 0;
    if (!STATE(me).direction)
        motion.dist = (pos->z - STATE(me).area.min.z) / (STATE(me).area.max.z - STATE(me).area.min.z);
    else
        motion.dist = 1;
    switch (STATE(me).fadetype) {
    case 1: motion.dist = 1.0 - motion.dist * motion.dist; break;
    case 4: motion.dist = 1.0 - motion.dist * motion.dist * motion.dist; break;
    case 2:
        motion.dist = 1.0 - motion.dist;
        motion.dist *= motion.dist;
        break;
    case 5:
        motion.dist = 1.0 - motion.dist;
        motion.dist = motion.dist * motion.dist * motion.dist;
        break;
    case 3: motion.dist = 1.0 - motion.dist; break;
    case 6:
        if (STATE(me).area.max.z - pos->z >= 5.0)
            motion.dist = 1;
        else
            motion.dist = 1.0 - (pos->z - (STATE(me).area.max.z - 5.0)) * 0.2;
        break;
    case 0:
    default: motion.dist = 1; break;
    }
    motion.speed = STATE(me).strength * motion.dist;
    if (STATE(me).fadetype == 6) {
        if (STATE(me).area.max.z - pos->z < 2) {
            if (speeddir) {
                wobble += 0.1;
                if (wobble > 2)
                    speeddir = !speeddir;
            } else {
                wobble -= 0.1;
                if (wobble < -2)
                    speeddir = !speeddir;
            }
            motion.speed += wobble;
        }
        if (vel->z > motion.speed)
            vel->z = vel->z * 0.5 + motion.speed * 0.5;
    } else if (motion.dist < 0)
        motion.speed = -64;
    if (vel->z < motion.speed) {
        vel->z += (motion.speed + 64.0) * FIELD(g_frame_dt);
        if (vel->z > motion.speed)
            vel->z = motion.speed;
    }
    return 1;
}

void FAN_Deactivate(char *name, arena_struct *arena)
{
    Fan *firstfan = arena->fans;
    Fan *me = NULL;
    char mess[256];

    /* The original dereferences an empty head and never advances past a nonmatching successor. Preserve
     * the list traversal. */
    if (!_stricmp(firstfan->script, name)) {
        me = firstfan;
        arena->fans = me->next;
    } else {
        while (firstfan->next) {
            if (!_stricmp(firstfan->next->script, name)) {
                me = firstfan->next;
                firstfan->next = me->next;
            }
        }
    }
    if (!me) {
        FAN_NOT_FOUND(mess, name);
        debug_error(mess);
        return;
    }
    me->next = free_fan;
    free_fan = me;
}

void FAN_Show(arena_struct *arena)
{
    Fan *me;
    for (me = arena->fans; me; me = me->next)
        if (STATE(me).fadetype != CONVEYOR)
            DrawAxisBox(&STATE(me).area.min, &STATE(me).area.max);
}

void FAN_SetStrength(char *name, arena_struct *arena, float strength, float time)
{
    Fan *me = FAN_Find(name, arena);
    char mess[256];
    if (!me) {
        FAN_NOT_FOUND(mess, name);
        debug_error(mess);
        return;
    }
    if (time != 0.0) {
        STATE(me).strchangespeed = (strength - STATE(me).strength) / time;
        STATE(me).targetstr = strength;
    } else {
        STATE(me).strength = strength;
        STATE(me).targetstr = STATE(me).strength;
        STATE(me).strchangespeed = 0;
    }
}

void FAN_AffectsDamp(arena_struct *arena, char *name, int yesno)
{
    Fan *me = FAN_Find(name, arena);
    if (me) {
        if (yesno)
            STATE(me).affectflags |= 1;
        else
            STATE(me).affectflags &= ~1;
    }
}

Fan *FAN_ActivateConveyor(int id, char *name, arena_struct *arena, float speed,
                     Point3D *dir, float dU, float dV)
{
    Fan *me = FAN_GetNewFan(arena);
    if (!me)
        return NULL;
    STATE(me).fadetype = CONVEYOR;
    me->script = name;
    STATE(me).id = id;
    STATE(me).area.max.z = 1.0 / sqrt(dir->x * dir->x + dir->y * dir->y + dir->z * dir->z);
    STATE(me).area.min.x = dir->x * STATE(me).area.max.z;
    STATE(me).area.min.y = dir->y * STATE(me).area.max.z;
    STATE(me).area.min.z = dir->z * STATE(me).area.max.z;
    STATE(me).area.max.x = STATE(me).area.max.z * dU;
    STATE(me).area.max.y = STATE(me).area.max.z * dV;
    STATE(me).strength = speed;
    STATE(me).targetstr = STATE(me).strength;
    STATE(me).strchangespeed = 0;
    STATE(me).totaldU = STATE(me).totaldV = 0;
    STATE(me).affectflags = -1;
    return me;
}

int FAN_FaceIsConveyor(arena_struct *arena, Triangle *f)
{
    Fan *me = arena->fans;
    if (!f)
        return 0;
    while (me) {
        if (STATE(me).fadetype == CONVEYOR && STATE(me).strength > 0.0 && CONVEYOR_ID(f) == STATE(me).id)
            return 1;
        me = me->next;
    }
    return 0;
}

void FAN_DeactivateConveyor(char *name, arena_struct *arena)
{
    FAN_Deactivate(name, arena);
}

void FAN_SetConveyorSpeed(char *name, arena_struct *arena, float speed, float time)
{
    FAN_SetStrength(name, arena, speed, time);
}

void FAN_HandleFans(arena_struct *arena)
{
    Fan *me;
    for (me = arena->fans; me; me = me->next) {
        if (STATE(me).targetstr != STATE(me).strength) {
            float newstr = STATE(me).strength + STATE(me).strchangespeed * g_timing.g_frame_dt;
            if ((STATE(me).strength - STATE(me).targetstr) * (newstr - STATE(me).targetstr) <= 0.0) {
                STATE(me).strchangespeed = 0;
                STATE(me).strength = STATE(me).targetstr;
            } else
                STATE(me).strength = newstr;
        }
        if (STATE(me).fadetype != CONVEYOR) {
            if ((rand() & 7) == 0) {
                Point3D pos;
                chunk *bit;
                pos.x = STATE(me).area.min.x + (rand() / 32768.0) * (STATE(me).area.max.x - STATE(me).area.min.x);
                pos.y = STATE(me).area.min.y + (rand() / 32768.0) * (STATE(me).area.max.y - STATE(me).area.min.y);
                pos.z = STATE(me).area.min.z + 0.25;
                bit = CHUNK_GetNewChunk((chunk *)&me->arena->chunk, 0);
                if (bit) {
                    CHUNK_Setup(bit, &pos, 0.5, 48, 16);
                    bit->mat[3] = pos.x;
                    bit->mat[7] = pos.y;
                    bit->mat[11] = pos.z;
                    bit->spd[0] = bit->spd[1] = bit->spd[2] = 0;
                }
            }
        } else {
            int i;
            Triangle *t = arena->tris;
            float dU = STATE(me).area.max.x * STATE(me).strength * g_timing.g_frame_dt;
            float dV = STATE(me).area.max.y * STATE(me).strength * g_timing.g_frame_dt;
            STATE(me).totaldU += dU;
            STATE(me).totaldV += dV;
            if (STATE(me).totaldU > 512.0) {
                STATE(me).totaldU -= 512.0;
                dU -= 512.0;
            } else if (STATE(me).totaldU < -512.0) {
                STATE(me).totaldU += 512.0;
                dU += 512.0;
            }
            if (STATE(me).totaldV > 512.0) {
                STATE(me).totaldV -= 512.0;
                dV -= 512.0;
            } else if (STATE(me).totaldV < -512.0) {
                STATE(me).totaldV += 512.0;
                dV += 512.0;
            }
            for (i = 0; i < arena->ntris; i++, t++) {
                if (CONVEYOR_ID(t) == STATE(me).id) {
                    t->tx1.u += dU;
                    t->tx1.v += dV;
                    t->tx2.u += dU;
                    t->tx2.v += dV;
                    t->tx3.u += dU;
                    t->tx3.v += dV;
                }
            }
        }
    }
}
