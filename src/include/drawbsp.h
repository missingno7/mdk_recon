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

void draw_tri(Point3D2D *, Point3D2D *, Point3D2D *,
                         TexUV *, TexUV *, TexUV *, int);
void draw_line_3d(Point3D2D *a, Point3D2D *b, int color);
void DRAW_SetSortType(int type);
void DRAW_ClearPolyList(void);
void DRAW_PushVertexSpaceState(void);
void DRAW_CreateDummyPolyInList(BspObject *);
void DRAW_SortAndDrawPolyList(void);
void DRAW_PopVertexSpaceState(void);
void ENDLEV_PlacePolys(BspNode *node);
void BSP_PlaceObjects(BspNode *, int, BspObject *);
void BSP_PutObjectAtNode(BspObject *, void **, int);
void bsp_set_vis(int no, int onoff, int ntris, Triangle *tris);
void run_state(int offset, arena_struct *arena, int type);
chunk *CHUNK_CreateTriangle(chunk *, Point3D *, Point3D *, Point3D *,
                            int, Point3D *, float, TexUV *, TexUV *, TexUV *, matdef **);

#endif
