/* Inferred path main/trig.c from the TU map. No retail source path in this range. */
#include "xform3d.h"
#include <math.h>

#define DEG_TO_RAD 0.01745329251994328
#define RAD_TO_DEG 57.29577951308238

float atan2_deg(float y, float x)
{
    float angle;
    if (x == 0 && y == 0)
        return 0;
    angle = atan2(y, x) * RAD_TO_DEG;
    if (angle < 0)
        angle += 360;
    return angle;
}

void sincos_deg(float angle, float *s, float *c)
{
    *c = cos(angle * DEG_TO_RAD);
    *s = sin(angle * DEG_TO_RAD);
}

float sin_deg(float angle)
{
    return sin(angle * DEG_TO_RAD);
}

float cos_deg(float angle)
{
    return cos(angle * DEG_TO_RAD);
}

float asin_deg(float value)
{
    return asin(value) * RAD_TO_DEG;
}
