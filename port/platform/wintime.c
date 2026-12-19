#include "backend.h"

unsigned time_ms(void)
{
    /* Make bounded runs independent of the host refresh rate. */
    static Uint32 simulated;
    return mdk_platform_bounded() ? ++simulated : (Uint32)SDL_GetTicks();
}
