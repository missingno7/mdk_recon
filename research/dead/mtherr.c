/* C model of MATH387R __mtherr PUBLIC __matherr. */
#include <math.h>

int matherr_bridge(struct _exception *ex)
{
    return matherr(ex);
}
