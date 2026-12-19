/* Inferred path share/loadbsp.c from the TU map. No retail source path in this range. */
#include "bsp.h"
#include "level.h"
#include "disk.h"
#include "mdkmem.h"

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

    nmats = disk_int(cursor);
    cursor += 4;
    if (!nmats)
        names = 0;
    else
        names = (char *)cursor;
    /* Ten-byte material names are padded to a four-byte boundary. */
    cursor += nmats * 10;
    if ((byte)nmats & 1)
        cursor += 2;

    nnodes = disk_int(cursor);
    cursor += 4;
    byte *node_data = cursor;
    cursor += nnodes * DISK_NODE;
    ntris = disk_int(cursor);
    cursor += 4;
    byte *triangle_data = cursor;
    cursor += ntris * DISK_TRIANGLE;
    nverts = disk_int(cursor);
    cursor += 4;
    byte *vertex_data = cursor;
    cursor += nverts * DISK_POINT;

    cursor += 4;  /* Skip the visibility block length. */
    *out_pvs = cursor;
    /* One allocation per resident arena. PVS and names stay in the overlay. */
    nodes = MemAllocMsg(nnodes * sizeof *nodes + ntris * sizeof *tris + nverts * sizeof *verts,
                        "BSP", SOURCE, __LINE__);
    tris = (Triangle *)(nodes + nnodes);
    verts = (Point3D *)(tris + ntris);
    for (i = 0; i < nnodes; ++i) {
        const byte *p = node_data + i * DISK_NODE;
        nodes[i] = (BspNode){
            {disk_float(p), disk_float(p + 4), disk_float(p + 8), disk_float(p + 12)},
            (int16_t)mdk_u16le(p + 16), (int16_t)mdk_u16le(p + 18),
            mdk_u16le(p + 20), (int16_t)mdk_u16le(p + 22),
            mdk_u16le(p + 24), (int16_t)mdk_u16le(p + 26),
            cursor + mdk_u32le(p + 28), cursor + mdk_u32le(p + 32), NULL, NULL
        };
    }
    for (i = 0; i < ntris; ++i)
        tris[i] = disk_triangle(triangle_data + i * DISK_TRIANGLE);
    for (i = 0; i < nverts; ++i)
        verts[i] = disk_point(vertex_data + i * DISK_POINT);
    *out_nodes = nnodes;
    *out_tris = ntris;
    *out_verts = nverts;
    *out_mats = nmats;
    *out_names = names;
    *out_tree = nodes;
    *out_faces = tris;
    *out_points = verts;
}
