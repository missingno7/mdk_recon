/* Probe: float -> short store. (short)t and (int)t give the same instructions (FISTP dword, MOV AX, MOV word)
 * but the dword the FISTP writes is a different kind of name:
 *   (short)t / plain t : a name made after the last register pass ("late"), it is sorted in front of every local
 *                        and takes the first reusable home;
 *   (int)t / (long)t   : an ordinary temporary without conflict, it sits by its id among the others.
 * Compile each with wcc386 11.0 -zq -bt=nt -mf -5r -s -oaxt -of+ -fpi and compare the EBP displacements:
 * python research/f1_damp/probes/run.py
 */
struct rec { short pause; float idx; };
extern struct rec *g;
extern void use(float *p);
extern float get(void);

void conv_short(void)
{
    float a, t;
    use(&a);
    t = get();
    g->idx = t;
    g->pause = (short)t;
    use(&a);
}

void conv_int(void)
{
    float a, t;
    use(&a);
    t = get();
    g->idx = t;
    g->pause = (int)t;
    use(&a);
}

void conv_plain(void)
{
    float a, t;
    use(&a);
    t = get();
    g->idx = t;
    g->pause = t;
    use(&a);
}

/* Probe: the same float product in both arms is computed once before the branch and gets a home of its own,
 * exactly like `step = dt * 90.f;` written by hand (hoist_named). */
extern float dt, v, limit;
void hoist_inline(void)
{
    if (v > limit) {
        v -= dt * 90.f;
        if (v < limit) v = limit;
    } else {
        v += dt * 90.f;
        if (v > limit) v = limit;
    }
}

void hoist_named(void)
{
    float step;
    step = dt * 90.f;
    if (v > limit) {
        v -= step;
        if (v < limit) v = limit;
    } else {
        v += step;
        if (v > limit) v = limit;
    }
}

/* The arithmetic is double. Expanding one compound assignment changes
 * which pass creates the temporary, even when the x87 sequence agrees. */
extern float tilt;
void roll_compound(void)
{
    float target = tilt;
    if (v > target) {
        v -= dt * 45.0;
        if (v < target) v = target;
    } else if (v < target) {
        v += dt * 45.0;
        if (v > target) v = target;
    }
}

void roll_explicit(void)
{
    float target = tilt;
    if (v > target) {
        v = v - dt * 45.0;
        if (v < target) v = target;
    } else if (v < target) {
        v += dt * 45.0;
        if (v > target) v = target;
    }
}

/* Watch the low bit of each double in the data segment. */
double multiplier_decimal = 0.03333333333333333;
double multiplier_folded = 1.0 / 30;

double rate_decimal(float speed)
{
    return speed * 0.03333333333333333;
}

double rate_folded(float speed)
{
    return speed * (1.0 / 30);
}
