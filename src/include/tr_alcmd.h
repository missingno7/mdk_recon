#ifndef MDK_TR_ALCMD_H
#define MDK_TR_ALCMD_H

#include "tr_damp.h"


/* Alien interpreter call depth and per-update instruction budget. */
#define GOSUB_LIMIT 4
#define MAX_SCRIPT_OPS 1000

/* Interpreter state in alien_data.vars and alien_data.limits. */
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
#pragma pack()

#define SCRIPT(a) (*(ScriptVars *)(a)->vars)
#define STUCK(a) (*(StuckState *)(a)->limits)
#define ID(a) ((a)->soundFrame >> 16)

#endif
