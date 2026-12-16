#ifndef MDK_SETUPOB_H
#define MDK_SETUPOB_H
#include "geometry.h"

extern char diagnostic_buffer[];
void alloc_enemy(badguy *enemy);
void fix_mat_lookup_err(int count, char *names, matdef ***result);
void MakeBBox(BoundBox *box, Point3D *verts, int count);
void setup_one_ob(byte *, int, badguy *);
void setup_all_ob(byte *, byte *, int, badguy *);

#endif
