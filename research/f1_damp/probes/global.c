/* Test the two sorts separately. In the second build seconds is a scalar. */
struct Timing { int ticks; float seconds; };
extern struct Timing timing;
extern float seconds;
extern float get_angle(void);
extern void set_angle(float *);

void adjust(void)
{
    float angle, target;

    angle = get_angle();
    target = get_angle();
    if (angle > target) {
        angle -= timing.seconds * 90.f;
        if (angle < target) angle = target;
    } else {
        angle += timing.seconds * 90.f;
        if (angle > target) angle = target;
    }
    set_angle(&angle);
}
