/* Inferred path share/loadbsp.c from the TU map. No retail source path in this range. */
#include "bsp.h"
#include "level.h"

void arena_parse_world(byte *data, int *out_nodes, int *out_tris,
                       int *out_verts, int *out_mats, char **out_names,
                       BspNode **out_tree, Triangle **out_faces,
                       Point3D **out_points, byte **out_pvs)
{
    byte *cursor = data;
    int nmats;
    Point3D *verts;
    int nverts;
    BspNode *nodes;
    int i, nnodes;
    char *names;
    Triangle *tris;
    int ntris;

    nmats = *(int *)cursor;
    cursor += 4;
    if (!nmats)
        names = 0;
    else
        names = (char *)cursor;
    /* Ten-byte material names are padded to a four-byte boundary. */
    cursor += nmats * 10;
    if ((byte)nmats & 1)
        cursor += 2;

    nnodes = *(int *)cursor;
    cursor += 4;
    nodes = (BspNode *)cursor;
    cursor += nnodes * sizeof(BspNode);

    ntris = *(int *)cursor;
    cursor += 4;
    tris = (Triangle *)cursor;
    cursor += ntris * sizeof(Triangle);

    nverts = *(int *)cursor;
    cursor += 4;
    verts = (Point3D *)cursor;
    cursor += nverts * sizeof(Point3D);

    cursor += 4;  /* Skip the visibility block length. */
    *out_pvs = cursor;
    for (i = 0; i < nnodes; i++) {
        /* Disk PVS offsets occupy 32-bit pointer slots until this one in-place fixup. */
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
