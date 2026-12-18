{
    void matvec_normalise(Point3D *);
    void inasm_MAT_cross(Point3D *, Point3D *, Point3D *);
    Point3D forward, right;
    float xscale, yscale;
    double vertical_offset;
    VIEW.width = VIEW.defwidth = 2.4f;
    VIEW.size[0] = 600; VIEW.size[1] = 360;
    VIEW.topleft[0] = VIEW.topleft[1] = 0;
    VIEW.centre[0] = 300; VIEW.centre[1] = 180;
    forward.x = target->x - eye->x;
    forward.y = target->y - eye->y;
    forward.z = target->z - eye->z;
    matvec_normalise(&forward);
    inasm_MAT_cross(&test_up, &forward, &right);
    matvec_normalise(&right);
    inasm_MAT_cross(&forward, &right, &test_up);
    xscale = 1.0 / (VIEW.width * 0.5f);
    yscale = 1.0 / (VIEW.width * 360.0f * (1.0f / 600.0f) * 0.5);
    VIEW.vrp = *eye;
    VIEW.norm_mat[0][0] = right.x;
    VIEW.norm_mat[0][1] = right.y;
    VIEW.norm_mat[0][2] = right.z;
    VIEW.norm_mat[0][3] = -(right.x * eye->x + right.y * eye->y + right.z * eye->z);
    VIEW.norm_mat[1][0] = test_up.x;
    VIEW.norm_mat[1][1] = test_up.y;
    VIEW.norm_mat[1][2] = test_up.z;
    VIEW.norm_mat[1][3] = -(test_up.x * eye->x + test_up.y * eye->y + test_up.z * eye->z);
    VIEW.norm_mat[2][0] = forward.x;
    VIEW.norm_mat[2][1] = forward.y;
    VIEW.norm_mat[2][2] = forward.z;
    VIEW.norm_mat[2][3] = -(forward.x * eye->x + forward.y * eye->y + forward.z * eye->z);
    VIEW.orth_mat[0][0] = right.x * xscale;
    VIEW.orth_mat[0][1] = right.y * xscale;
    VIEW.orth_mat[0][2] = right.z * xscale;
    VIEW.orth_mat[0][3] = -(right.x * eye->x + right.y * eye->y + right.z * eye->z) * xscale;
    VIEW.orth_mat[1][0] = test_up.x * yscale;
    VIEW.orth_mat[1][1] = test_up.y * yscale;
    VIEW.orth_mat[1][2] = test_up.z * yscale;
    vertical_offset = -(test_up.x * eye->x + test_up.y * eye->y + test_up.z * eye->z) * yscale;
    VIEW.orth_mat[1][3] = vertical_offset;
    VIEW.orth_mat[2][0] = forward.x;
    VIEW.orth_mat[2][1] = forward.y;
    VIEW.orth_mat[2][2] = forward.z;
    VIEW.orth_mat[2][3] = -(forward.x * eye->x + forward.y * eye->y + forward.z * eye->z);



}
