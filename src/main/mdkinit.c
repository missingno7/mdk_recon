#include <stdio.h>
#include <string.h>
#include <stdlib.h>

extern void DAMP_ShakeScreen(float amount);
extern void GenerateMessage(char *messid, int messagetype, float time);

extern int drawscreen, camera_noroll, alert_level;

#include "player.h"
#include "camera.h"
#include "world.h"
#include "config.h"
#include "mdkfile.h"

extern int loading, loading_extra;
extern char *loading_label, *travname;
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
    if (town_ticks > 0.0 && level_index != 5 && !damp_loc.level_ending) {
        town_ticks -= g_timing.g_frame_dt_ticks;
        if (town_ticks <= 0.0) {
            town_ticks = 0;
            DAMP_ShakeScreen(5.0f);
            if (damp_loc.varflags & 0x80000000UL) {
                sprintf(message, "OOT_L%dA", level_index + 1);
                damp_loc.varflags |= 0x20000000UL;
            } else {
                sprintf(message, "OOT_L%d", level_index + 1);
                damp_loc.varflags |= 0x40000000UL;
            }
            GenerateMessage(message, 3, 5.0f);
        }
    }
}

void MDK_SetupGame(void)
{
    srand(12345);
    town_ticks = town_duration = last_time_left = 1000.0f;
    drawscreen = 1;
    tri_is_floor = 0;
    camera_noroll = 1;
    alert_level = 0;
    level_index = 0;
    memset(&camera, 0, sizeof(camera));
    VIEW.width = 2.4f;
    memset(&player, 0, sizeof(Player));
    player.health = 100;
}

void MDK_SetupLevel(int level)
{
    char path[80];
    int number, total, done;
    if (level != level_index)
        level_index = level;

    number = level_order[level];
    total = 0;
    if (hduse != 1 && hduse != 6)
        total += 2;
    if (hduse == 4 || hduse == 5)
        total += 16;
    if (!total)
        return;

    loading = 1;
    loading_label = "LOAD_CPY";
    loading_extra = 0;
    loading_update_one(0, total);
    done = 0;
    if (hduse != 1 && hduse != 6) {
        sprintf(path, "%s\\LEVEL%d\\LEVEL%dO.MTO", travname, number, number);
        verify_copy_levelx(path, "TLEVEL.MTO", CopyProgress);
        loading_update_one(++done, total);

        sprintf(path, "%s\\LEVEL%d\\LEVEL%dO.SNI", travname, number, number);
        verify_copy_levelx(path, "TLEVEL.SNO", CopyProgress);
        loading_update_one(++done, total);
    }
    if (hduse == 4 || hduse == 5) {
        sprintf(path, "%s\\LEVEL%d\\LEVEL%dS.MTI", travname, number, number);
        verify_copy_levelx(path, "TLEVEL.MTI", CopyProgress);
        loading_update_one(++done, total);

        sprintf(path, "%s\\LEVEL%d\\LEVEL%d.CMI", travname, number, number);
        verify_copy_levelx(path, "TLEVEL.CMI", CopyProgress);
        loading_update_one(++done, total);

        sprintf(path, "%s\\LEVEL%d\\LEVEL%d.DTI", travname, number, number);
        verify_copy_levelx(path, "TLEVEL.DTI", CopyProgress);
        loading_update_one(++done, total);

        sprintf(path, "%s\\LEVEL%d\\LEVEL%dS.SNI", travname, number, number);
        verify_copy_levelx(path, "TLEVEL.SNI", CopyProgress);
        loading_update_one(++done, total);

        if (level_index < 5) {
            sprintf(path, "FALL3D\\FALL3D_%d.MTI", level_index + 1);
            verify_copy_level(path, CopyProgress);
            loading_update_one(++done, total);
            verify_copy_level("FALL3D\\FALL3D.SNI", CopyProgress);
            loading_update_one(++done, total);
            verify_copy_level("FALL3D\\FALL3D.BNI", CopyProgress);
            loading_update_one(++done, total);
        }
        sprintf(path, "%s\\TRAVERSE.SNI", travname);
        verify_copy_level(path, CopyProgress);
        loading_update_one(++done, total);
        sprintf(path, "%s\\TRAVSPRT.BNI", travname);
        verify_copy_level(path, CopyProgress);
        loading_update_one(++done, total);
        verify_copy_level("STREAM\\STREAM.BNI", CopyProgress);
        loading_update_one(++done, total);
        verify_copy_level("STREAM\\STREAM.MTI", CopyProgress);
        loading_update_one(++done, total);
    }
    loading = 0;
}
