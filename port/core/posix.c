/* Runtime functions the game expects from the Watcom and Microsoft C libraries
 * (posix_abi.h). Only built on systems other than Windows. */
#include <strings.h>

int stricmp(const char *a, const char *b)
{
    return strcasecmp(a, b);
}

int _stricmp(const char *a, const char *b)
{
    return strcasecmp(a, b);
}

/* The game scales rand() as a 15-bit value (rndint: (rand() * limit) >> 15).
 * This is the Microsoft C runtime's generator, so the Windows and other builds
 * draw the same sequence. */
static unsigned int seed = 1;

void mdk_srand(unsigned int value)
{
    seed = value;
}

int mdk_rand(void)
{
    seed = seed * 214013u + 2531011u;
    return (int)((seed >> 16) & 0x7fff);
}
