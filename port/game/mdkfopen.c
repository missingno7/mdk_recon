/* An installed copy needs neither the CD cache nor the temporary overlays.
 * All game data goes through the read-only resolver. The launcher selects
 * the user's directory for settings, game saves, logs and GIFs. */
#include "core/files.h"
#include "mdkfile.h"
#include <string.h>

FILE *mdk_fopen_cd(const char *name, char *mode)
{
    if (!strcmp(mode, "rt")) {
        char path[1024];
        return mdk_files_resolve(name, path, sizeof path) ? fopen(path, "r") : NULL;
    }
    return !strcmp(mode, "rb") ? mdk_files_open(name) : NULL;
}

FILE *mdk_fopen_hd(const char *name, char *mode)
{
    return mdk_fopen_cd(name, mode);
}

FILE *mdk_fopen_level(const char *name, char *mode)
{
    return mdk_fopen_cd(name, mode);
}

FILE *mdk_fopen_levelo(char *name, char *alias, char *mode)
{
    return mdk_fopen_cd(name, mode);
}

FILE *mdk_fopen_levelx(const char *name, const char *alias, char *mode)
{
    return mdk_fopen_cd(name, mode);
}

void verify_copy_level(char *name, Progress progress)
{
    if (progress)
        progress(1, 1);
}

void verify_copy_levelx(char *name, char *alias, Progress progress)
{
    verify_copy_level(name, progress);
}

void ClearScratch(void)
{
}

FILE *OpenDirect(char *name, char *mode)
{
    return fopen(name, mode);
}

void SavePath(char *name, char *out)
{
    strcpy(out, "SAVES/");
    strcat(out, name);
}
