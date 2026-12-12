/* Inferred path share/xform3d.c from the TU map. No retail source path in this range. */
#include "xform3d.h"

/* UNRESOLVED: object references unproved */
void project_divide(Point3D2D *pt)
{
    pt->sx = (pt->x + pt->z) / pt->z * 299.95 + 0.05;
    pt->sy = (pt->y + pt->z) / pt->z * 180.4 + 0.05;
}

/* UNRESOLVED: object references unproved */
static void project_center(Point3D2D *pt)
{
    pt->sx = (pt->x + pt->z) / pt->z * 191.95 + 108 + 0.05;
    pt->sy = (pt->y + pt->z) / pt->z * 139.95 + 80 + 0.05;
}

/* UNRESOLVED: object references unproved */
static void project_left(Point3D2D *pt)
{
    pt->sx = (pt->x + pt->z) / pt->z * 69.95 + 72 + 0.05;
    pt->sy = (pt->y + pt->z) / pt->z * 34.95 + 10 + 0.05;
}

/* UNRESOLVED: object references unproved */
static void project_middle(Point3D2D *pt)
{
    pt->sx = (pt->x + pt->z) / pt->z * 69.95 + 228 + 0.05;
    pt->sy = (pt->y + pt->z) / pt->z * 34.95 + 0.05;
}

/* UNRESOLVED: object references unproved */
static void project_right(Point3D2D *pt)
{
    pt->sx = (pt->x + pt->z) / pt->z * 69.95 + 384 + 0.05;
    pt->sy = (pt->y + pt->z) / pt->z * 34.95 + 10 + 0.05;
}

void (*projection)(Point3D2D *) = project_divide;

/* UNRESOLVED: object references unproved */
void set_projection(int mode)
{
    if (mode == 1)
        projection = project_center;
    else if (mode == 2)
        projection = project_left;
    else if (mode == 3)
        projection = project_middle;
    else if (mode == 4)
        projection = project_right;
    else
        projection = project_divide;
}

/* Row-major 3 by 4 affine matrices with an implicit last row (0,0,0,1). */
void matmult(float *a, float *b, float *c)
{
    c[0] = a[0] * b[0] + a[1] * b[4] + a[2] * b[8];
    c[1] = a[0] * b[1] + a[1] * b[5] + a[2] * b[9];
    c[2] = a[0] * b[2] + a[1] * b[6] + a[2] * b[10];
    c[3] = a[0] * b[3] + a[1] * b[7] + a[2] * b[11] + a[3];

    c[4] = a[4] * b[0] + a[5] * b[4] + a[6] * b[8];
    c[5] = a[4] * b[1] + a[5] * b[5] + a[6] * b[9];
    c[6] = a[4] * b[2] + a[5] * b[6] + a[6] * b[10];
    c[7] = a[4] * b[3] + a[5] * b[7] + a[6] * b[11] + a[7];

    c[8] = a[8] * b[0] + a[9] * b[4] + a[10] * b[8];
    c[9] = a[8] * b[1] + a[9] * b[5] + a[10] * b[9];
    c[10] = a[8] * b[2] + a[9] * b[6] + a[10] * b[10];
    c[11] = a[8] * b[3] + a[9] * b[7] + a[10] * b[11] + a[11];
}

/* The affine kernel here also occurs inside project_point. Both C
 * reconstructions and the rotation-only kernel still differ in x87 scheduling. */
/* UNRESOLVED: extent 96 != 100 */
void transformPoint(float *mat, Point3D *pnt, Point3D *out)
{
    float x, y, z;

    x = pnt->x * mat[0];
    y = pnt->x * mat[4];
    z = pnt->x * mat[8];

    x += pnt->y * mat[1];
    y += pnt->y * mat[5];
    z += pnt->y * mat[9];

    x += pnt->z * mat[2];
    y += pnt->z * mat[6];
    z += pnt->z * mat[10];

    out->x = x + mat[3];
    out->y = y + mat[7];
    out->z = z + mat[11];
}

/* UNRESOLVED: code generation differs */
void mat3_mul_vec(float *mat, Point3D *pnt, Point3D *out)
{
    float x, y, z;

    x = pnt->x * mat[0];
    y = pnt->x * mat[4];
    z = pnt->x * mat[8];

    x += pnt->y * mat[1];
    y += pnt->y * mat[5];
    z += pnt->y * mat[9];

    out->x = x + pnt->z * mat[2];
    out->y = y + pnt->z * mat[6];
    out->z = z + pnt->z * mat[10];
}

void matmult3x3(float *a, float *b, float *c)
{
    c[0] = a[0] * b[0] + a[1] * b[3] + a[2] * b[6];
    c[1] = a[0] * b[1] + a[1] * b[4] + a[2] * b[7];
    c[2] = a[0] * b[2] + a[1] * b[5] + a[2] * b[8];

    c[3] = a[3] * b[0] + a[4] * b[3] + a[5] * b[6];
    c[4] = a[3] * b[1] + a[4] * b[4] + a[5] * b[7];
    c[5] = a[3] * b[2] + a[4] * b[5] + a[5] * b[8];

    c[6] = a[6] * b[0] + a[7] * b[3] + a[8] * b[6];
    c[7] = a[6] * b[1] + a[7] * b[4] + a[8] * b[7];
    c[8] = a[6] * b[2] + a[7] * b[5] + a[8] * b[8];
}

void make_xform_deg(float angx, float angy, float angz, float scl,
                    float tx, float ty, float tz, float *mat)
{
    float cx, cy, cz, sx, sy, sz;
    sincos_deg(angx, &sx, &cx);
    sincos_deg(angy, &sy, &cy);
    sincos_deg(angz, &sz, &cz);

    *mat++ = cy * cz * scl;
    *mat++ = -cy * sz * scl;
    *mat++ = sy * scl;
    *mat++ = tx * scl;

    *mat++ = (cx * sz + sx * sy * cz) * scl;
    *mat++ = (cx * cz - sx * sy * sz) * scl;
    *mat++ = -sx * cy * scl;
    *mat++ = ty * scl;

    *mat++ = (sx * sz - cx * sy * cz) * scl;
    *mat++ = (sx * cz + cx * sy * sz) * scl;
    *mat++ = cx * cy * scl;
    *mat++ = tz * scl;
}

void make_xform_deg_xz(float angx, float angz,
                       float tx, float ty, float tz, float *mat)
{
    float cx, cz, sx, sz;
    sincos_deg(angx, &sx, &cx);
    sincos_deg(angz, &sz, &cz);

    *mat++ = cz;
    *mat++ = -cx * sz;
    *mat++ = sx * sz;
    *mat++ = tx;

    *mat++ = sz;
    *mat++ = cx * cz;
    *mat++ = -sx * cz;
    *mat++ = ty;

    *mat++ = 0;
    *mat++ = sx;
    *mat++ = cx;
    *mat++ = tz;
}

void make_xform_deg_xyzs(float angx, float angy, float angz, float scale,
                         float tx, float ty, float tz, float *mat)
{
    float cx, cy, cz, sx, sy, sz;
    sincos_deg(angx, &sx, &cx);
    sincos_deg(angy, &sy, &cy);
    sincos_deg(angz, &sz, &cz);

    *mat++ = cy * cz * scale;
    *mat++ = (-sx * sy * cz - cx * sz) * scale;
    *mat++ = (-cx * sy * cz + sx * sz) * scale;
    *mat++ = tx;

    *mat++ = cy * sz * scale;
    *mat++ = (-sx * sy * sz + cx * cz) * scale;
    *mat++ = (-cx * sy * sz - sx * cz) * scale;
    *mat++ = ty;

    *mat++ = sy * scale;
    *mat++ = sx * cy * scale;
    *mat++ = cx * cy * scale;
    *mat++ = tz;
}

void make_xform_deg_xzs(float angx, float angz, float scale,
                        float tx, float ty, float tz, float *mat)
{
    float cx, cz, sx, sz;
    sincos_deg(angx, &sx, &cx);
    sincos_deg(angz, &sz, &cz);

    *mat++ = cz * scale;
    *mat++ = -cx * sz * scale;
    *mat++ = sx * sz * scale;
    *mat++ = tx;

    *mat++ = sz * scale;
    *mat++ = cx * cz * scale;
    *mat++ = -sx * cz * scale;
    *mat++ = ty;

    *mat++ = 0;
    *mat++ = sx * scale;
    *mat++ = cx * scale;
    *mat++ = tz;
}

void make_rform_deg_xy(float angx, float angy, float *mat)
{
    float cx, cy, sx, sy;
    sincos_deg(angx, &sx, &cx);
    sincos_deg(angy, &sy, &cy);

    *mat++ = cy;
    *mat++ = 0;
    *mat++ = sy;

    *mat++ = sx * sy;
    *mat++ = cx;
    *mat++ = -sx * cy;

    *mat++ = -cx * sy;
    *mat++ = sx;
    *mat++ = cx * cy;
}

/* UNRESOLVED: extent 236 != 248 */
void project_point(float *mat, Point3D *pnt, Point3D2D *out)
{
    float x, y, z;

    x = pnt->x * mat[0];
    y = pnt->x * mat[4];
    z = pnt->x * mat[8];

    x += pnt->y * mat[1];
    y += pnt->y * mat[5];
    z += pnt->y * mat[9];

    x += pnt->z * mat[2];
    y += pnt->z * mat[6];
    z += pnt->z * mat[10];

    out->x = x + mat[3];
    out->y = y + mat[7];
    out->z = z + mat[11];

    if (out->y > out->z)
        out->clipflags = 1;
    else if (out->y < -out->z)
        out->clipflags = 2;
    else
        out->clipflags = 0;

    if (out->x > out->z)
        out->clipflags |= 4;
    else if (out->x < -out->z)
        out->clipflags |= 8;

    if (out->z < 0.05) {
        out->sx = out->sy = 0;
        out->clipflags |= 16;
    }
    /* Nonzero near points still pass through the selected projection. */
    if (out->z != 0.0)
        projection(out);
}

/* UNRESOLVED: object references unproved */
void xform_pt3D2D(Point3D2D *pt)
{
    if (pt->z == 0)
        pt->sx = pt->sy = 0;
    else
        projection(pt);
}
