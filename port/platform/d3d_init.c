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
    begin_scene();
    if (suspended_batch)
        begin_batch(suspended_batch);
}
