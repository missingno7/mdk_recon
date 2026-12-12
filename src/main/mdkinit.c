#include <stdio.h>
#include <string.h>
#include <stdlib.h>

extern void max_573aa8(float);
extern void GenerateMessage(char *, int, float);

extern int drawscreen, camera_noroll, alert_level;

#include "player.h"
#include "config.h"
#include "mdkfile.h"

extern int loading, loading_extra;
extern char *loading_label, *travname;
extern void loading_progress(int, int);

extern void CopyProgress(long, long);

/* UNRESOLVED: needs MDK_SetupLevel_ */
void MDK_StartGame(int level)
{
    MDK_SetupGame();
    MDK_SetupLevel(level);
    stats_init(1);
}
/* UNRESOLVED: unplaced CONST pool */
void MDK_UpdateGameTimer(void)
{
    char message[12];
    if (town_ticks > 0.0 && level_index != 5 && !level_over) {
        town_ticks -= g_timing.g_frame_dt_ticks;
        if (town_ticks <= 0.0) {
            town_ticks = 0;
            max_573aa8(5.0f);
            if (damp_varflags & 0x80000000UL) {
                sprintf(message, "OOT_L%dA", level_index + 1);
                damp_varflags |= 0x20000000UL;
            } else {
                sprintf(message, "OOT_L%d", level_index + 1);
                damp_varflags |= 0x40000000UL;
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
    zoom = 2.4f;
    memset(&player, 0, sizeof(Player));
    player.health = 100;
}
/* UNRESOLVED: unplaced CONST pool */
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
    loading_progress(0, total);
    done = 0;
    if (hduse != 1 && hduse != 6) {
        sprintf(path, "%s\\LEVEL%d\\LEVEL%dO.MTO", travname, number, number);
        CacheNamedData(path, "TLEVEL.MTO", CopyProgress);
        loading_progress(++done, total);

        sprintf(path, "%s\\LEVEL%d\\LEVEL%dO.SNI", travname, number, number);
        CacheNamedData(path, "TLEVEL.SNO", CopyProgress);
        loading_progress(++done, total);
    }
    if (hduse == 4 || hduse == 5) {
        sprintf(path, "%s\\LEVEL%d\\LEVEL%dS.MTI", travname, number, number);
        CacheNamedData(path, "TLEVEL.MTI", CopyProgress);
        loading_progress(++done, total);

        sprintf(path, "%s\\LEVEL%d\\LEVEL%d.CMI", travname, number, number);
        CacheNamedData(path, "TLEVEL.CMI", CopyProgress);
        loading_progress(++done, total);

        sprintf(path, "%s\\LEVEL%d\\LEVEL%d.DTI", travname, number, number);
        CacheNamedData(path, "TLEVEL.DTI", CopyProgress);
        loading_progress(++done, total);

        sprintf(path, "%s\\LEVEL%d\\LEVEL%dS.SNI", travname, number, number);
        CacheNamedData(path, "TLEVEL.SNI", CopyProgress);
        loading_progress(++done, total);

        if (level_index < 5) {
            sprintf(path, "FALL3D\\FALL3D_%d.MTI", level_index + 1);
            CacheData(path, CopyProgress);
            loading_progress(++done, total);
            CacheData("FALL3D\\FALL3D.SNI", CopyProgress);
            loading_progress(++done, total);
            CacheData("FALL3D\\FALL3D.BNI", CopyProgress);
            loading_progress(++done, total);
        }
        sprintf(path, "%s\\TRAVERSE.SNI", travname);
        CacheData(path, CopyProgress);
        loading_progress(++done, total);
        sprintf(path, "%s\\TRAVSPRT.BNI", travname);
        CacheData(path, CopyProgress);
        loading_progress(++done, total);
        CacheData("STREAM\\STREAM.BNI", CopyProgress);
        loading_progress(++done, total);
        CacheData("STREAM\\STREAM.MTI", CopyProgress);
        loading_progress(++done, total);
    }
    loading = 0;
}
