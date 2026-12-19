/* extern scalars: three more conflicts than m2.c, same code */
extern int stereo, skill;
extern signed char mode;
void f(int);
void probe(void)
{
    if (stereo)
        f(3);
    mode = 5;
    switch (skill) {
    case 0: f(10); break;
    case 1: f(11); break;
    case 2: f(12); break;
    }
}
