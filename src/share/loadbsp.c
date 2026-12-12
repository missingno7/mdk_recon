/* Inferred path share/loadbsp.c from the TU map. No retail source path in this range. */
#include "bsp.h"
#include "level.h"

/* UNRESOLVED: code generation differs */
void arena_parse_world(byte *data, int *out_nodes, int *out_tris,
                       int *out_verts, int *out_mats, char **out_names,
                       BspNode **out_tree, Triangle **out_faces,
                       Point3D **out_points, byte **out_pvs)
{
    int nnodes, ntris, nverts, nmats, i;
    BspNode *nodes;
    char *names;
    Triangle *tris;
    Point3D *verts;

    nmats = *(int *)data;
    data += 4;
    if (nmats)
        names = (char *)data;
    else
        names = 0;
    data += nmats * 10;
    if (nmats & 1)
        data += 2;

    nnodes = *(int *)data;
    data += 4;
    nodes = (BspNode *)data;
    data += nnodes * sizeof(BspNode);

    ntris = *(int *)data;
    data += 4;
    tris = (Triangle *)data;
    data += ntris * sizeof(Triangle);

    nverts = *(int *)data;
    data += 4;
    verts = (Point3D *)data;
    data += nverts * sizeof(Point3D);

    data += 4;  /* Skip the visibility block length. */
    *out_pvs = data;
    for (i = 0; i < nnodes; i++) {
        nodes[i].pospvs = *out_pvs + (unsigned)nodes[i].pospvs;
        nodes[i].negpvs = *out_pvs + (unsigned)nodes[i].negpvs;
    }
    *out_nodes = nnodes;
    *out_tris = ntris;
    *out_verts = nverts;
    *out_mats = nmats;
    *out_names = names;
    *out_tree = nodes;
    *out_faces = tris;
    *out_points = verts;
}
