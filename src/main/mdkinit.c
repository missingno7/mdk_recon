#include "state.h"
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "game.h"
extern void DAMP_ShakeScreen(float amount);
extern void GenerateMessage(char *messid, int messagetype, float time);



#include "player.h"
#include "camera.h"
#include "world.h"
#include "config.h"
#include "mdkfile.h"

#include "fields.h"
#include "loading.h"

#define TIMEOUT_NORMAL 0x40000000UL
#define TIMEOUT_A 0x20000000UL
#define TIMEOUT_ALTERNATE 0x80000000UL

extern void loading_update_one(int current, int total);

extern void CopyProgress(long, long);


void MDK_StartGame(int level)
{
    MDK_SetupGame();
    MDK_SetupLevel(level);
    stats_init(1);
}

void MDK_UpdateGameTimer(void)
{
    char message[12];
    if (GAME_STATE.town_ticks > 0.0 && GAME_STATE.level_index != 5 && !damp_loc.level_ending) {
        GAME_STATE.town_ticks -= g_timing.dt_ticks;
        if (GAME_STATE.town_ticks <= 0.0) {
            GAME_STATE.town_ticks = 0;
            DAMP_ShakeScreen(5.0f);
            if (damp_loc.varflags & TIMEOUT_ALTERNATE) {
                sprintf(message, "OOT_L%dA", GAME_STATE.level_index + 1);
                damp_loc.varflags |= TIMEOUT_A;
            } else {
                sprintf(message, "OOT_L%d", GAME_STATE.level_index + 1);
                damp_loc.varflags |= TIMEOUT_NORMAL;
            }
            GenerateMessage(message, 3, 5.0f);
        }
    }
}

void MDK_SetupGame(void)
{
    srand(12345);
    GAME_STATE.town_ticks = GAME_STATE.town_duration = GAME_STATE.last_time_left = 1000.0f;
    GAME_STATE.drawscreen = 1;
    GAME_STATE.tri_is_floor = 0;
    GAME_STATE.camera_noroll = 1;
    GAME_STATE.alert_level = 0;
    GAME_STATE.level_index = 0;
    memset(&camera, 0, sizeof(camera));
    VIEW.width = 2.4f;
    memset(&player, 0, sizeof(Player));
    player.health = 100;
}

void MDK_SetupLevel(int level)
{
    char path[80];
    int number, total, done;
    if (level != GAME_STATE.level_index)
        GAME_STATE.level_index = level;

    number = level_order[level];
    total = 0;
    /* The original full-cache total includes slots beyond those the loader can report. Preserve the
     * progress budget. */
    if (config.hduse != 1 && config.hduse != 6)
        total += 2;
    if (config.hduse == 4 || config.hduse == 5)
        total += 16;
    if (!total)
        return;

    loading.active = 1;
    loading.text = "LOAD_CPY";
    loading.pict = 0;
    loading_update_one(0, total);
    done = 0;
    if (config.hduse != 1 && config.hduse != 6) {
        sprintf(path, "%s\\LEVEL%d\\LEVEL%dO.MTO", GAME_STATE.travname, number, number);
        verify_copy_levelx(path, "TLEVEL.MTO", CopyProgress);
        loading_update_one(++done, total);

        sprintf(path, "%s\\LEVEL%d\\LEVEL%dO.SNI", GAME_STATE.travname, number, number);
        verify_copy_levelx(path, "TLEVEL.SNO", CopyProgress);
        loading_update_one(++done, total);
    }
    if (config.hduse == 4 || config.hduse == 5) {
        sprintf(path, "%s\\LEVEL%d\\LEVEL%dS.MTI", GAME_STATE.travname, number, number);
        verify_copy_levelx(path, "TLEVEL.MTI", CopyProgress);
        loading_update_one(++done, total);

        sprintf(path, "%s\\LEVEL%d\\LEVEL%d.CMI", GAME_STATE.travname, number, number);
        verify_copy_levelx(path, "TLEVEL.CMI", CopyProgress);
        loading_update_one(++done, total);

        sprintf(path, "%s\\LEVEL%d\\LEVEL%d.DTI", GAME_STATE.travname, number, number);
        verify_copy_levelx(path, "TLEVEL.DTI", CopyProgress);
        loading_update_one(++done, total);

        sprintf(path, "%s\\LEVEL%d\\LEVEL%dS.SNI", GAME_STATE.travname, number, number);
        verify_copy_levelx(path, "TLEVEL.SNI", CopyProgress);
        loading_update_one(++done, total);

        if (GAME_STATE.level_index < 5) {
            sprintf(path, "FALL3D\\FALL3D_%d.MTI", GAME_STATE.level_index + 1);
            verify_copy_level(path, CopyProgress);
            loading_update_one(++done, total);
            verify_copy_level("FALL3D\\FALL3D.SNI", CopyProgress);
            loading_update_one(++done, total);
            verify_copy_level("FALL3D\\FALL3D.BNI", CopyProgress);
            loading_update_one(++done, total);
        }
        sprintf(path, "%s\\TRAVERSE.SNI", GAME_STATE.travname);
        verify_copy_level(path, CopyProgress);
        loading_update_one(++done, total);
        sprintf(path, "%s\\TRAVSPRT.BNI", GAME_STATE.travname);
        verify_copy_level(path, CopyProgress);
        loading_update_one(++done, total);
        verify_copy_level("STREAM\\STREAM.BNI", CopyProgress);
        loading_update_one(++done, total);
        verify_copy_level("STREAM\\STREAM.MTI", CopyProgress);
        loading_update_one(++done, total);
    }
    loading.active = 0;
}
