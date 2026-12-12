#ifndef MDK_DRAWTRI_H
#define MDK_DRAWTRI_H

#include "geometry.h"

#pragma pack(1)
struct Vertex { float position[3], x, y, z; };
#pragma pack()
struct Batch;
extern struct Batch test_batch;
void begin_scene(void);
void end_scene(void);
void begin_batch(struct Batch *);
void end_batch(struct Batch *);
void model_draw_parts(Object *, int, float *, unsigned long);

#endif
