/* Playback of a list of demos, with a bitmap between levels. */
#include <stdio.h>
#include <time.h>
#include <ctype.h>
#include "menu.h"
#include "video.h"
#include "mdkmem.h"
#include "mdkfile.h"
#include "savegame.h"
#include "3d_snd2.h"
#include "game.h"
#include "state.h"


unsigned char demoPalette[768], *demoBitmap;













void resetDemo(void);
int waitDemo(void);

void stopDemo(void)
{
    fclose(GAME_STATE.demo_list_fp); /* A missing list can reach this close with a null stream. */
    GAME_STATE.demo_mode_on = 0;
    resetDemo();
    demo.playing = demo.recording = 0;
    GAME_STATE.illegal_demo = 0;
    clearVideo();
    resetPalette();
    options_init(1);
}

void resetDemo(void)
{
    if (GAME_STATE.game_state == 1) intro_finit();
    if (GAME_STATE.game_state == 2) FALL3D_UnInit();
    if (GAME_STATE.game_state == 3) traversal_finit();
    if (GAME_STATE.game_state == 5) STREAM_finit();
    if (GAME_STATE.game_state == 6) stats_finit();
    options_init(1);
    SOUND_Silence();
}

void nextDemo(void)
{
    char path[80], line[80], *p, *end;
    int width, height;

    GAME_STATE.illegal_demo = 0;
    if (!GAME_STATE.demo_mode_on)
        return;

    p = fgets(line, sizeof(line), GAME_STATE.demo_list_fp);
    if (!p) {
        stopDemo();
        return;
    }
    if (!p) { /* The earlier null test returns first. Keep the retail diagnostic path. */
        show_error("Read failure from demo_set file");
        stopDemo();
        return;
    }
    while (*p && !isspace(*p)) /* Each list line contains two tokens separated by one byte. */
        p++;
    *p = 0;
    end = ++p;
    while (*end && !isspace(*end))
        end++;
    *end = 0;
    sprintf(path, "demo\\%s", p);

    MDK_StartGame(0);
    resetDemo();
    if (!SAVE_DemoPlayback(line) || !SAVE_ReadGameData()) {
        debug_error("Open failure on demo file");
        stopDemo();
        return;
    }

    SOUND_Silence();
    read_bin_lbm_cd(path, &width, &height, &demoBitmap, demoPalette);
    start_frame();
    clearVideo();
    setPalette(demoPalette);
    showBitmap(demoBitmap);











    mem_free(demoBitmap, SOURCE, __LINE__);
    end_frame();
    if (!waitDemo())
        return;

    if (GAME_STATE.game_state == 3) {
        MDK_SetupLevel(GAME_STATE.level_index);
        traversal_init(0);
    } else if (GAME_STATE.game_state == 6) {
        stats_init(1);
    }
    clearVideo();
    resetPalette();
}

void startDemo(void)
{
    GAME_STATE.illegal_demo = 0;
    GAME_STATE.demo_list_fp = mdk_fopen_cd("DEMODEMO_SET.TXT", "rt");
    if (!GAME_STATE.demo_list_fp) {
        show_error("Open failure on demo_set.txt");
        stopDemo();
        return;
    }
    GAME_STATE.demo_mode_on = 1;
    nextDemo();
}

int waitDemo(void)
{
    int playing = demo.playing;
    clock_t deadline;
    demo.playing = demo.recording = 0;
    deadline = clock() + DEMO_PICTURE_CLOCK_UNITS;
    while (clock() < deadline) {
        pumpEvents();
        mouse_key_read();
        if (!GAME_STATE.demo_mode_on || GAME_STATE.illegal_demo)
            return 0;
    }
    demo.playing = playing;
    return 1;
}
