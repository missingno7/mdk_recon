#ifndef MDK_DRAWBSP_H
#define MDK_DRAWBSP_H

#include "bsp.h"
#include "chunks.h"
#include "mdkstate.h"
#include "materials.h"

#include "bsp_object.h"
#include "projected.h"

extern int camera_noroll, tri_is_floor;
extern int option_b, option_c; /* Password toggles for polygon sorting and part splitting. */
extern int reverse_bsp_order;
extern TexUV null_uv;
void draw_damp(BspObject *);
void draw_alien(BspObject *);

void model_draw_triangle(Point3D2D *, Point3D2D *, Point3D2D *,
                         TexUV *, TexUV *, TexUV *, int);
void draw_line_3d(Point3D2D *, Point3D2D *, int);
void DRAW_SetSortType(int);
void DRAW_ClearPolyList(void);
void DRAW_PushVertexSpaceState(void);
void DRAW_CreateDummyPolyInList(BspObject *);
void DRAW_SortAndDrawPolyList(void);
void DRAW_PopVertexSpaceState(void);
void ENDLEV_PlacePolys(BspNode *);
void BSP_PlaceObjects(BspNode *, int, BspObject *);
void BSP_PutObjectAtNode(BspObject *, void **, int);
void bsp_set_vis(int, int, int, Triangle *);
void run_hit_script(int, arena_struct *, int);
chunk *CHUNK_CreateTriangle(chunk *, Point3D *, Point3D *, Point3D *,
                            int, Point3D *, float, TexUV *, TexUV *, TexUV *, matdef **);

#endif
