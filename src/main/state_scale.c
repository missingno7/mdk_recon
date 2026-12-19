/* Inferred path: main/state_scale.c. */
#include <string.h>
#include "camera.h"

static Camera saved_camera;
static float eye_separation = 0.25f;
static float stereo_distance = 20.0f;
int stereo_offset = 0;

void save_stereo_camera(void)
{
    memcpy(&saved_camera, &camera, sizeof(Camera));
}

void restore_stereo_camera(void)
{
    memcpy(&camera, &saved_camera, sizeof(Camera));
}

void set_eye(int eye)
{
    float eye_shift = eye_separation * eye;
    VIEW.vrp.x += VIEW.norm_mat[0][0] * eye_shift;
    VIEW.vrp.y += VIEW.norm_mat[0][1] * eye_shift;
    VIEW.vrp.z += VIEW.norm_mat[0][2] * eye_shift;

    stereo_offset = eye * stereo_distance;
    eye_shift = stereo_offset * (1.0f / 600.0f);
    VIEW.orth_mat[0][0] += VIEW.orth_mat[2][0] * eye_shift;
    VIEW.orth_mat[0][1] += VIEW.orth_mat[2][1] * eye_shift;
    VIEW.orth_mat[0][2] += VIEW.orth_mat[2][2] * eye_shift;

    VIEW.orth_mat[0][3] = -(VIEW.orth_mat[0][0] * VIEW.vrp.x +
                            VIEW.orth_mat[0][1] * VIEW.vrp.y +
                            VIEW.orth_mat[0][2] * VIEW.vrp.z);
    VIEW.orth_mat[1][3] = -(VIEW.orth_mat[1][0] * VIEW.vrp.x +
                            VIEW.orth_mat[1][1] * VIEW.vrp.y +
                            VIEW.orth_mat[1][2] * VIEW.vrp.z);
    VIEW.orth_mat[2][3] = -(VIEW.orth_mat[2][0] * VIEW.vrp.x +
                            VIEW.orth_mat[2][1] * VIEW.vrp.y +
                            VIEW.orth_mat[2][2] * VIEW.vrp.z);
}

void set_stereo_distance(int mode)
{
    switch (mode) {
    case 0:
        stereo_distance = 12.0f;
        break;
    case 1:
    case 3:
    default:
        stereo_distance = 20.0f;
        break;
    case 2:
        stereo_distance = 15.0f;
        break;
    }
}

void set_stereo_eye(int eye)
{
    stereo_offset = eye * stereo_distance;
}
