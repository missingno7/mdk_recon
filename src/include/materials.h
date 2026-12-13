#ifndef MDK_MATERIALS_H
#define MDK_MATERIALS_H

#include "geometry.h"

#pragma pack(1)
struct MaterialLists {
    matdef **active_textures;
    matdef *main;
    int main_count;
    matdef *arena;
    int arena_count;
    byte *archive;
};
#pragma pack()
extern struct MaterialLists materials;
extern matdef *fallback_material;

void create_texture(matdef *);
void release_texture(matdef *);
matdef *mat_find_mat(char *name);
matdef *mat_find_mat_fromall(char *name);

#endif
