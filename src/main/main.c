#include "mdk.h"
#include <stdlib.h>

int rndint(int limit)
{
    return (rand() * limit) >> 15;
}
