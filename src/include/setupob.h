#ifndef MDK_SETUPOB_H
#define MDK_SETUPOB_H
#include "geometry.h"

extern char error_message[];
void alloc_enemy(badguy *);
void require_materials(int, char *, matdef ***);
void vertices_bbox(BoundBox *, Point3D *, int);
void setup_one_ob(byte *, int, badguy *);
void setup_all_ob(byte *, byte *, int, badguy *);

#endif
