/* Inferred path main/cdcheck.c from the TU map. No retail source path in this range. */
#include "win_api.h"
#include <stdio.h>
#include <string.h>

#include "gf_text.h"
#include "archive.h"
#include "mdkstate.h"
extern void frame_hook(void);

char cd_volume[32];
int cd_drive;

void find_cd_drive(void);
int prompt_for_cd(void);

/* UNRESOLVED: boundary needs review */
int check_cd(void)
{
    int quit = 0;
    for (;;) {
        cd_drive = 0;
        memset(cd_volume, 0, sizeof cd_volume);
        find_cd_drive();
        if (!cd_drive) {
            ShowError(resource_find("CD_NONE"));
            return 0;
        }
        if (strmatchul(cd_volume, "MDK"))
            return 1;
        if (quit)
            return 0;
        if (!prompt_for_cd())
            quit = 1;
        clearVideo();
    }
}

void find_cd_drive(void)
{
    DWORD mask, max_component, serial, flags;
    char root[12];
    int i;

    cd_drive = 0;
    mask = GetLogicalDrives();
    for (i = 2; i < 26; i++) {
        if (mask & (1 << i)) {
            root[0] = 'A' + i;
            root[1] = ':';
            root[2] = '\\';
            root[3] = 0;
            if (GetDriveTypeA(root) == DRIVE_CDROM) {
                cd_drive = root[0];
                break;
            }
        }
    }
    if (cd_drive)
        GetVolumeInformationA(root, cd_volume, sizeof cd_volume,
                             &serial, &max_component, &flags, NULL, 0);
}

int prompt_for_cd(void)
{
    int quit = 0;
    char mess[80], *format;
    start_frame();
    if (!gameInitialized)
        return 0;
    for (;;) {
        pumpEvents();
        update_clock();
        blink_counter += g_timing.g_frame_ticks;
        frame_count++;
        frame_hook();
        if (up_pressed() || down_pressed())
            quit = !quit;
        if (accept_key)
            return !quit;
        if (escape_key || accept_pressed())
            return 0;
        start_frame();
        gf_text_bigcen(0, 31, resource_find("CD_M1"));
        format = resource_find("CD_M2");
        sprintf(mess, format, cd_drive);
        gf_text_bigcen(0, 67, mess);
        draw_menu_text(!quit, 130, resource_find("CD_OK"));
        draw_menu_text(quit, 155, resource_find("CD_QUIT"));
        end_frame();
        timer_frame();
    }
}
