#include "render.h"

static struct Batch *suspended_batch;

void suspend_scene(void)
{
    suspended_batch = current_batch;
    if (suspended_batch)
        end_batch(suspended_batch);
    end_scene();
}

void resume_scene(void)
{
    /* A CPU sprite interrupts the same view. Keep its accumulated depth. */
    restore_scene_state();
    if (suspended_batch)
        begin_batch(suspended_batch);
}
