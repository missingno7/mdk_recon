#ifndef MDK_MAT_INLINE_H
#define MDK_MAT_INLINE_H

/* Diagnostic C reconstruction of the five inasm_MAT operations.
 * Use stable pointers only. An argument can be read more than once.
 * All vector and matrix fields are binary32. The x87 may retain
 * intermediates at a wider precision than C assignments suggest. */

#define MAT_cross(A_PTR, B_PTR, OUT_PTR) { \
    float mat_yz, mat_zx, mat_xy; \
    float mat_zy, mat_xz, mat_yx; \
    mat_yz = (A_PTR)->y * (B_PTR)->z; \
    mat_zx = (A_PTR)->z * (B_PTR)->x; \
    mat_xy = (A_PTR)->x * (B_PTR)->y; \
    mat_zy = (A_PTR)->z * (B_PTR)->y; \
    mat_xz = (A_PTR)->x * (B_PTR)->z; \
    mat_yx = (A_PTR)->y * (B_PTR)->x; \
    (OUT_PTR)->x = mat_yz - mat_zy; \
    (OUT_PTR)->y = mat_zx - mat_xz; \
    (OUT_PTR)->z = mat_xy - mat_yx; \
}

#define MAT_dot(A_PTR, B_PTR, OUT_PTR) { \
    float mat_x, mat_y, mat_z; \
    mat_x = (A_PTR)->x * (B_PTR)->x; \
    mat_y = (A_PTR)->y * (B_PTR)->y; \
    mat_z = (A_PTR)->z * (B_PTR)->z; \
    *(OUT_PTR) = (mat_y + mat_x) + mat_z; \
}

#define MAT_normal_dot(A_PTR, B_PTR, OUT_PTR) { \
    float mat_x, mat_y, mat_z; \
    mat_x = (A_PTR)->x * (B_PTR)->A; \
    mat_y = (A_PTR)->y * (B_PTR)->B; \
    mat_z = (A_PTR)->z * (B_PTR)->C; \
    *(OUT_PTR) = (mat_y + mat_x) + mat_z; \
}

#define MAT_plane_dot(A_PTR, B_PTR, OUT_PTR) { \
    float mat_x, mat_y, mat_z; \
    mat_x = (A_PTR)->A * (B_PTR)->x; \
    mat_y = (A_PTR)->B * (B_PTR)->y; \
    mat_z = (A_PTR)->C * (B_PTR)->z; \
    *(OUT_PTR) = (mat_y + mat_x) + mat_z; \
}

#define MAT_planedist(A_PTR, B_PTR, OUT_PTR) { \
    float mat_x, mat_y, mat_z; \
    mat_x = (A_PTR)->x * (B_PTR)->A; \
    mat_y = (A_PTR)->y * (B_PTR)->B; \
    mat_z = (A_PTR)->z * (B_PTR)->C; \
    *(OUT_PTR) = (mat_z + mat_x) + (mat_y + (B_PTR)->D); \
}

#define MAT_vecmult34(M_PTR, A_PTR, OUT_PTR) { \
    double mat_x0, mat_x1, mat_x2; \
    double mat_y0, mat_y1, mat_y2; \
    double mat_z0, mat_z1, mat_z2; \
    double mat_xy0, mat_xy1, mat_xy2; \
    double mat_xyz0, mat_xyz1, mat_xyz2; \
    double mat_x, mat_y, mat_z; \
    mat_x0 = (A_PTR)->x * (M_PTR)[0]; \
    mat_x1 = (A_PTR)->x * (M_PTR)[4]; \
    mat_x2 = (A_PTR)->x * (M_PTR)[8]; \
    mat_y0 = (A_PTR)->y * (M_PTR)[1]; \
    mat_y1 = (A_PTR)->y * (M_PTR)[5]; \
    mat_y2 = (A_PTR)->y * (M_PTR)[9]; \
    mat_xy0 = mat_y0 + mat_x0; \
    mat_xy1 = mat_y1 + mat_x1; \
    mat_xy2 = mat_y2 + mat_x2; \
    mat_z0 = (A_PTR)->z * (M_PTR)[2]; \
    mat_z1 = (A_PTR)->z * (M_PTR)[6]; \
    mat_z2 = (A_PTR)->z * (M_PTR)[10]; \
    mat_xyz0 = mat_z0 + mat_xy0; \
    mat_xyz1 = mat_z1 + mat_xy1; \
    mat_xyz2 = mat_z2 + mat_xy2; \
    mat_x = mat_xyz0 + (M_PTR)[3]; \
    mat_y = mat_xyz1 + (M_PTR)[7]; \
    mat_z = mat_xyz2 + (M_PTR)[11]; \
    (OUT_PTR)->x = mat_x; \
    (OUT_PTR)->z = mat_z; \
    (OUT_PTR)->y = mat_y; \
}

#define MAT_vecmult34_nt(M_PTR, A_PTR, OUT_PTR) { \
    double mat_x0, mat_x1, mat_x2; \
    double mat_y0, mat_y1, mat_y2; \
    double mat_z0, mat_z1, mat_z2; \
    double mat_xy0, mat_xy1, mat_xy2; \
    double mat_xyz0, mat_xyz1, mat_xyz2; \
    mat_x0 = (A_PTR)->x * (M_PTR)[0]; \
    mat_x1 = (A_PTR)->x * (M_PTR)[4]; \
    mat_x2 = (A_PTR)->x * (M_PTR)[8]; \
    mat_y0 = (A_PTR)->y * (M_PTR)[1]; \
    mat_y1 = (A_PTR)->y * (M_PTR)[5]; \
    mat_y2 = (A_PTR)->y * (M_PTR)[9]; \
    mat_xy0 = mat_y0 + mat_x0; \
    mat_xy1 = mat_y1 + mat_x1; \
    mat_xy2 = mat_y2 + mat_x2; \
    mat_z0 = (A_PTR)->z * (M_PTR)[2]; \
    mat_z1 = (A_PTR)->z * (M_PTR)[6]; \
    mat_z2 = (A_PTR)->z * (M_PTR)[10]; \
    mat_xyz0 = mat_z0 + mat_xy0; \
    mat_xyz1 = mat_z1 + mat_xy1; \
    mat_xyz2 = mat_z2 + mat_xy2; \
    (OUT_PTR)->x = mat_xyz0; \
    (OUT_PTR)->y = mat_xyz1; \
    (OUT_PTR)->z = mat_xyz2; \
}

#endif
