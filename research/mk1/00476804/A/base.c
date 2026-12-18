{
    Point3D forward, right;
    float width_scale, height_scale;

    VIEW.defwidth = 2.4f;
    VIEW.width = 2.4f;
    VIEW.size[0] = 600;
    VIEW.size[1] = 360;
    VIEW.centre[0] = 300;
    VIEW.centre[1] = 180;
    VIEW.topleft[0] = 0;
    VIEW.topleft[1] = 0;
    forward.x = target->x - eye->x;
    forward.y = target->y - eye->y;
    forward.z = target->z - eye->z;
    normalize_vector(&forward);
    /* C equivalent of the two inasm_MAT_cross sequences. */
    CROSS(&right, &test_up, &forward);
    normalize_vector(&right);
    CROSS(&test_up, &forward, &right);

    width_scale = 1.0 / (VIEW.width * 0.5f);
    height_scale = 1.0 / (VIEW.width * 360.0f * (1.0f / 600.0f) * 0.5);
    VIEW.vrp = *eye;
    VIEW.norm_mat[0][3] = -DOT(&right, eye);
    VIEW.norm_mat[1][0] = test_up.x;
    VIEW.norm_mat[1][1] = test_up.y;
    VIEW.norm_mat[1][2] = test_up.z;
    VIEW.norm_mat[0][0] = right.x;
    VIEW.norm_mat[0][1] = right.y;
    VIEW.norm_mat[1][3] = -DOT(&test_up, eye);
    VIEW.norm_mat[0][2] = right.z;
    VIEW.norm_mat[2][0] = forward.x;
    VIEW.norm_mat[2][1] = forward.y;
    VIEW.norm_mat[2][2] = forward.z;
    VIEW.norm_mat[2][3] = -DOT(&forward, eye);
    VIEW.orth_mat[0][0] = right.x * width_scale;
    VIEW.orth_mat[0][1] = right.y * width_scale;
    VIEW.orth_mat[0][2] = right.z * width_scale;
    VIEW.orth_mat[0][3] = VIEW.norm_mat[0][3] * width_scale;
    VIEW.orth_mat[1][0] = test_up.x * height_scale;
    VIEW.orth_mat[1][1] = test_up.y * height_scale;
    VIEW.orth_mat[1][2] = test_up.z * height_scale;
    VIEW.orth_mat[1][3] = VIEW.norm_mat[1][3] * height_scale;
    VIEW.orth_mat[2][0] = forward.x;
    VIEW.orth_mat[2][1] = forward.y;
    VIEW.orth_mat[2][2] = forward.z;
    VIEW.orth_mat[2][3] = VIEW.norm_mat[2][3];
}
