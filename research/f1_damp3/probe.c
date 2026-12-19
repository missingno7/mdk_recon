struct Actor { float pitch, angle, idx; short pause; };
extern struct Actor *actor;
extern float seconds, dt, roll, x, y, limit, speed;
extern int airborne;
extern void sample(float t, float *p);
extern void move(float dx, float dy);
void test(void)
{
    float t, p[2], lastd, d, dx, dy;
    float target = limit;

    if (actor->pitch > target) {
        actor->pitch -= seconds * 90.f;
        if (actor->pitch < target) actor->pitch = target;
    } else {
        actor->pitch += seconds * 90.f;
        if (actor->pitch > target) actor->pitch = target;
    }
    t = actor->idx;
    sample(t, p);
    dx = p[0] - x;
    dy = p[1] - y;
    d = dx * dx + dy * dy;
    do {
        lastd = d;
        t += 1.0;
        sample(t, p);
        dx = p[0] - x;
        dy = p[1] - y;
        d = dx * dx + dy * dy;
    } while (d < lastd);
    t -= 1.0;
    d = lastd;
    do {
        lastd = d;
        t += .2;
        sample(t, p);
        dx = p[0] - x;
        dy = p[1] - y;
        d = dx * dx + dy * dy;
    } while (d < lastd);
    t -= .2;
    if (t != actor->idx) {
        actor->idx = t;
        actor->pause = (int)t;
        dx = p[0] - x;
        dy = p[1] - y;
        d = 1.f / dt;
        dx *= d;
        dy *= d;
        move(dx, dy);
    }
    target = actor->angle;
    if (roll > target) {
        roll -= seconds * 45.0;
        if (roll < target) roll = target;
    } else if (roll < target) {
        roll += seconds * 45.0;
        if (roll > target) roll = target;
    }
}
