/* Playback of a list of demos, with a bitmap between levels. */
#include <stdio.h>
#include <time.h>
#include <ctype.h>
#include "menu.h"
#include "mdkmem.h"
#include "mdkfile.h"
#include "savegame.h"
#include "3d_snd2.h"
extern int demo_mode_on, illegal_demo;



extern FILE *demo_list_fp;
extern unsigned char demoPalette[768], *demoBitmap;













void resetDemo(void);
int waitDemo(void);

void stopDemo(void)
{
    fclose(demo_list_fp);
    demo_mode_on = 0;
    resetDemo();
    demo.playing = demo.recording = 0;
    illegal_demo = 0;
    clearVideo();
    resetPalette();
    init_options(1);
}

void resetDemo(void)
{
    if (game_state == 1) intro_finit();
    if (game_state == 2) FALL3D_UnInit();
    if (game_state == 3) traversal_finit();
    if (game_state == 5) STREAM_finit();
    if (game_state == 6) stats_finit();
    init_options(1);
    SOUND_Silence();
}
/* UNRESOLVED: byte mismatch at +84 */
void nextDemo(void)
{
    char path[80], line[80];
    char *p, *picture;
    int width, height;

    illegal_demo = 0;
    if (!demo_mode_on)
        return;

    p = fgets(line, sizeof(line), demo_list_fp);
    if (!p) {
        stopDemo();
        return;
    }
    if (!p) { /* Second null test is in the retail code. */
        ShowError("Read failure from demo_set file");
        stopDemo();
        return;
    }
    while (*p && !isspace(*p))
        p++;
    *p++ = 0;
    picture = p;
    while (*p && !isspace(*p))
        p++;
    *p = 0;
    sprintf(path, "demo\\%s", picture);

    MDK_StartGame(0);
    resetDemo();
    if (!SAVE_DemoPlayback(line) || !loadDemoState()) {
        debug_error("Open failure on demo file");
        stopDemo();
        return;
    }

    SOUND_Silence();
    readBitmap(path, &width, &height, &demoBitmap, demoPalette);
    start_frame();
    clearVideo();
    setPalette(demoPalette);
    showBitmap(demoBitmap);










    mem_free(demoBitmap, SOURCE, __LINE__);
    end_frame();
    if (!waitDemo())
        return;

    if (game_state == 3) {
        MDK_SetupLevel(level_index);
        traversal_init(0);
    } else if (game_state == 6) {
        stats_init(1);
    }
    clearVideo();
    resetPalette();
}
/* UNRESOLVED: unplaced CONST pool */
void startDemo(void)
{
    illegal_demo = 0;
    demo_list_fp = OpenData("DEMODEMO_SET.TXT", "rt");
    if (!demo_list_fp) {
        ShowError("Open failure on demo_set.txt");
        stopDemo();
        return;
    }
    demo_mode_on = 1;
    nextDemo();
}

int waitDemo(void)
{
    int playing = demo.playing;
    clock_t deadline;
    demo.playing = demo.recording = 0;
    deadline = clock() + 2000;
    while (clock() < deadline) {
        pumpEvents();
        update_clock();
        if (!demo_mode_on || illegal_demo)
            return 0;
    }
    demo.playing = playing;
    return 1;
}
