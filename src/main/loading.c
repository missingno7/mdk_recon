/* Inferred path main/loading.c from the TU map. No retail source path in this range. */
#include "loading.h"

LoadingStruct loading;

static void loading_draw(void)
{
    float files_completed, files_total;

    if (!loading.active)
        return;

    start_frame();
    if (loading.pict) {
        int x = 300 - loading.pict_width / 2;
        int y = 125 - loading.pict_height / 2;
        draw_picture(x, y, loading.pict_width, loading.pict_height, loading.pict);
    }
    if (loading.text)
        gf_text_bigcen(0, 260, gf_text_find(loading.text));

    if (loading.c1_current > loading.c1_total)
        loading.c1_current = loading.c1_total;
    if (loading.c2_current > loading.c2_total)
        loading.c2_current = loading.c2_total;

    /* The second bar measures progress within the current file. */
    files_completed = loading.c1_current;
    files_total = loading.c1_total;
    if (loading.c2_current > 0)
        files_completed += (float)loading.c2_current / loading.c2_total;

    gf_fillrect(3, 10, 290, (int)(files_completed * 580 / files_total + 10), 310);
    gf_rect(4, 10, 290, 590, 310);
    if (loading.c2_current > 0) {
        gf_fillrect(3, 10, 330, (int)(loading.c2_current * 580.0f / loading.c2_total + 10), 350);
        gf_rect(4, 10, 330, 590, 350);
    }
    end_frame();
}

void loading_update_one(int current, int total)
{
    loading.c1_current = current;
    loading.c1_total = total;
    loading.c2_current = 0;
    loading_draw();
}

void CopyProgress(long current, long total)
{
    loading.c2_current = current;
    loading.c2_total = total;
    loading_draw();
}
