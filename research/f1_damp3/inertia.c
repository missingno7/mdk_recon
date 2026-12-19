extern float g_833d0;
void lose(float *v, float friction, float fast_friction, float threshold)
{
    if (*v > threshold) {
        *v -= fast_friction * g_833d0;
        if (*v < 0.0) *v = 0;
    } else if (*v > 0.0) {
        *v -= friction * g_833d0;
        if (*v < 0.0) *v = 0;
    } else if (*v < -threshold) {
        *v += fast_friction * g_833d0;
        if (*v > 0.0) *v = 0;
    } else if (*v < 0.0) {
        *v += friction * g_833d0;
        if (*v > 0.0) *v = 0;
    }
}
