/* Minimal chunks.c prefix and consumer. */
typedef unsigned char byte;
typedef struct { int pow2, xsize, ysize, opts, lookup, mmask2, ymask;
                 float min_dist, factor; byte *bitmap; } matdef;
extern matdef *find_material(char *);

matdef *CHUNK_FindBitmap(char *name, byte **ptr, int *dims)
{
    matdef *mat = find_material(name);
    if (mat) {
        dims[2] = mat->opts >> 16;
        dims[0] = mat->xsize;
        dims[1] = mat->ysize;
        *ptr = mat->bitmap;
    }
    return mat;
}

float coordinate(unsigned index, unsigned axis)
{
    static const float points[4][3] = {
        {0, 0, 0.5}, {0.5, 0, -0.5}, {-0.5, 0.5, -0.5}, {-0.5, -0.5, -0.5}
    };
    return points[index][axis];
}
