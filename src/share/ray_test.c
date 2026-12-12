/* Inferred path: share/ray_test.c. */
#include <math.h>
#include "bsp.h"

int point_in_triangle(Point3D *point, Plane3D *plane,
                      Point3D *a, Point3D *b, Point3D *c)
{
    int u, v, sign, next_sign, j = 1, i = 0, crossings = 0;
    float xy[3][2];

    /* Drop the largest component of the plane normal. */
    if (fabs(plane->A) > fabs(plane->B)) {
        if (fabs(plane->A) > fabs(plane->C)) {
            u = 1;
            v = 2;
        } else {
            u = 0;
            v = 1;
        }
    } else {
        if (fabs(plane->B) > fabs(plane->C)) {
            u = 0;
            v = 2;
        } else {
            u = 0;
            v = 1;
        }
    }
    xy[0][0] = ((float *)a)[u] - ((float *)point)[u];
    xy[0][1] = ((float *)a)[v] - ((float *)point)[v];
    xy[1][0] = ((float *)b)[u] - ((float *)point)[u];
    xy[1][1] = ((float *)b)[v] - ((float *)point)[v];
    xy[2][0] = ((float *)c)[u] - ((float *)point)[u];
    xy[2][1] = ((float *)c)[v] - ((float *)point)[v];

    if (xy[0][1] < 0) sign = -1;
    else sign = 1;
    while (j) {
        j = i + 1;
        if (j >= 3)
            j = 0;
        if (xy[j][1] < 0.0) next_sign = -1;
        else next_sign = 1;
        if (sign != next_sign) {
            if (xy[i][0] >= 0.0 && xy[j][0] >= 0.0)
                crossings++;
            else if (xy[i][0] >= 0.0 || xy[j][0] >= 0.0) {
                if (xy[i][0] > xy[i][1] * (xy[j][0] - xy[i][0]) /
                               (xy[j][1] - xy[i][1]))
                    crossings++;
            }
            sign = next_sign;
        }
        i++;
    }
    if (crossings & 1)
        return 1;
    return 0;
}
