#ifndef MDK_MATERIALS_H
#define MDK_MATERIALS_H

#include "geometry.h"

#pragma pack(1)
struct MaterialLists {
    matdef **matdefindx;
    matdef *matdeflist;
    int nummatdefs;
    matdef *matdefolist;
    int nummatodefs;
    byte *matdata;
};
#pragma pack()
extern struct MaterialLists materials;
extern matdef *fallback_material;

void create_texture(matdef *);
void release_texture(matdef *);
matdef *mat_find_mat(char *name);
matdef *mat_find_mat_fromall(char *name);

/* Material table encoding and lookup name stride. */
#define MAT_HEIGHT_ONLY (-1)
#define MAT_LOOKUP_NAME_BYTES 10

#endif
