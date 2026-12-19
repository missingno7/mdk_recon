/* the same objects as members of their structures */
#pragma pack(1)
extern struct { int quit; unsigned char mode; int stereo; } state;
extern struct { int a, skill; } config;
void f(int);
void probe(void)
{
    if (state.stereo)
        f(3);
    state.mode = 5;
    switch (config.skill) {
    case 0: f(10); break;
    case 1: f(11); break;
    case 2: f(12); break;
    }
}
