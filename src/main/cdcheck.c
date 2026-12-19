/* Inferred path main/cdcheck.c from the TU map. No retail source path in this range. */
#include "win_api.h"
#include <stdio.h>
#include <string.h>

#include "gf_text.h"
#include "video.h"
#include "archive.h"
#include "mdkstate.h"
extern void frame_hook(void);

char cd_volume[32];
int cd_drive;

void find_cd_drive(void);
int cd_dialog(void);

/* Mac name. WinMain's call is patched out of the shipped image (D14, D58).
 * D51 reviews the boundary of this otherwise uncalled entry. */
int verify_cd(void)
{
    int quit = 0;
    for (;;) {
        cd_drive = 0;
        memset(cd_volume, 0, sizeof cd_volume);
        find_cd_drive();
        if (!cd_drive) {
            show_error(gf_text_find("CD_NONE"));
            return 0;
        }
        if (strmatchul(cd_volume, "MDK"))
            return 1;
        if (quit)
            return 0;
        if (!cd_dialog())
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
    /* The original stops at the first CD-ROM drive even when the disc is in a later one. Preserve that
     * search order. Drive indices 2 through 25 represent C through Z. */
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

int cd_dialog(void)
{
    int quit = 0;
    char mess[80], *format;
    /* The original starts a frame before the font check and formats the resource text into an 80-byte
     * buffer. */
    start_frame();
    if (!gameInitialized)
        return 0;
    for (;;) {
        pumpEvents();
        mouse_key_read();
        GAME_STATE.blink_counter += g_timing.ticks;
        GAME_STATE.frame_count++;
        frame_hook();
        if (options_up() || options_down())
            quit = !quit;
        if (FIELD(accept_key))
            return !quit;
        if (escape_key || options_click())
            return 0;
        start_frame();
        gf_text_bigcen(0, 31, gf_text_find("CD_M1"));
        format = gf_text_find("CD_M2");
        sprintf(mess, format, cd_drive);
        gf_text_bigcen(0, 67, mess);
        options_text_bigcen(!quit, 130, gf_text_find("CD_OK"));
        options_text_bigcen(quit, 155, gf_text_find("CD_QUIT"));
        end_frame();
        timer_frame();
    }
}
