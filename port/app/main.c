/* Find an installed copy, then pass remaining arguments to the game. */
#ifndef _WIN32
#define _POSIX_C_SOURCE 200809L
#endif
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#include <direct.h>
#else
#include <unistd.h>
#endif

#include "core/files.h"
#include "game_main.h"
#include "platform/platform.h"
#include <SDL3/SDL.h>
#define SDL_MAIN_HANDLED
#include <SDL3/SDL_main.h>

/* data=DIR from mdk.cfg in the user's folder, into DIR. */
static int configured_data(char *dir, size_t size)
{
    char path[1024], line[1024];
    const char *user = mdk_platform_user_dir();
    FILE *f;
    int found = 0;
    if (!user || snprintf(path, sizeof path, "%smdk.cfg", user) >= (int)sizeof path)
        return 0;
    f = fopen(path, "r");
    if (!f)
        return 0;
    while (!found && fgets(line, sizeof line, f)) {
        line[strcspn(line, "\r\n")] = 0;
        if (strncmp(line, "data=", 5) == 0 && line[5] && strlen(line + 5) < size) {
            strcpy(dir, line + 5);
            found = 1;
        }
    }
    fclose(f);
    return found;
}

/* Try the candidate folders in order; the first that holds the game becomes the data folder. */
static int find_data(const char *given, char *err, size_t err_size)
{
    static const char *const known[] = {
        "C:/GOG Games/MDK", "C:/Program Files (x86)/GOG Galaxy/Games/MDK", "C:/Program Files/GOG Galaxy/Games/MDK",
        "C:/Program Files (x86)/Steam/steamapps/common/MDK", "C:/Program Files/Steam/steamapps/common/MDK",
    };
    char dir[1024], first_err[600] = "";
    const char *env = getenv("MDK_GAME_DATA"), *base = mdk_platform_base_dir();
    size_t i;
    if (given)  /* an explicit folder is not second-guessed */
        return mdk_files_set_root(given, err, err_size);
    if (env && *env && mdk_files_set_root(env, first_err, sizeof first_err))
        return 1;
    if (configured_data(dir, sizeof dir) && mdk_files_set_root(dir, err, err_size))
        return 1;
    if (base && snprintf(dir, sizeof dir, "%sgamedata", base) < (int)sizeof dir
        && mdk_files_set_root(dir, err, err_size))
        return 1;
    if (base && strlen(base) < sizeof dir) {
        strcpy(dir, base);
        for (;;) {
            size_t len = strlen(dir);
            while (len > 0 && (dir[len - 1] == '/' || dir[len - 1] == '\\'))
                dir[--len] = 0;
            if (len == 0 || mdk_files_set_root(dir, err, err_size))
                break;
            while (len > 0 && dir[len - 1] != '/' && dir[len - 1] != '\\')
                dir[--len] = 0;
            if (len == 0)
                break;
        }
        if (mdk_files_root()[0])
            return 1;
    }
    for (i = 0; i < sizeof known / sizeof *known; i++)
        if (mdk_files_set_root(known[i], err, err_size))
            return 1;
    if (first_err[0])
        snprintf(err, err_size, "MDK_GAME_DATA: %s", first_err);
    else
        snprintf(err, err_size, "The MDK game files were not found. Start the program with --data FOLDER, "
                 "or set MDK_GAME_DATA, or put data=FOLDER in %smdk.cfg.",
                 mdk_platform_user_dir() ? mdk_platform_user_dir() : "");
    return 0;
}

/* The PC code uses relative names for logs, screenshots and save files.
 * Make data and screenshot paths absolute before changing directories. */
static char *absolute_path(const char *path)
{
#ifdef _WIN32
    return _fullpath(NULL, path, 0);
#else
    char cwd[4096];
    if (!getcwd(cwd, sizeof cwd))
        return NULL;
    size_t size = strlen(cwd) + strlen(path) + 2;
    char *result = malloc(size);
    if (result) {
        if (path[0] == '/')
            strcpy(result, path);
        else
            snprintf(result, size, "%s/%s", cwd, path);
    }
    return result;
#endif
}

static int launch(int argc, char **argv, long frames, const char *screenshot)
{
    char err[1200];
    const char *user = getenv("MDK_USER_DIR");
    if (!user || !*user)
        user = mdk_platform_user_dir();
    char *data = absolute_path(mdk_files_root());
    if (!data || !mdk_files_set_root(data, err, sizeof err)) {
        free(data);
        mdk_platform_error("Cannot resolve the data directory");
        return 1;
    }
    free(data);
    if (!user || !SDL_CreateDirectory(user) || chdir(user) || !SDL_CreateDirectory("SAVES")) {
        mdk_platform_error("Cannot open the user directory");
        return 1;
    }
    /* read_config checks mdk_cfg, then C:\MDK.CFG. Always give its first
     * lookup a local file, even on first launch, so writes stay here. */
    FILE *settings = fopen("MDK.CFG", "a+");
    if (!settings) {
        mdk_platform_error("Cannot open the local MDK.CFG");
        return 1;
    }
    fclose(settings);
#ifdef _WIN32
    int error = _putenv_s("mdk_cfg", "MDK.CFG");
#else
    int error = setenv("mdk_cfg", "MDK.CFG", 1);
#endif
    if (error) {
        mdk_platform_error("Cannot set the configuration path");
        return 1;
    }
    mdk_platform_run_options(frames, screenshot);
    int status = mdk_game_main(argc, argv);
    return status ? status : mdk_platform_result();
}

int main(int argc, char **argv)
{
    const char *data = NULL;
    char *screenshot = NULL;
    char err[1200];
    long frames = -1;
    int count = 1, status = 1;
    SDL_SetMainReady();
    for (int i = 1; i < argc; ++i) {
        if (!strcmp(argv[i], "--data") && i + 1 < argc) {
            data = argv[++i];
        } else if (!strcmp(argv[i], "--frames") && i + 1 < argc) {
            char *end;
            errno = 0;
            frames = strtol(argv[++i], &end, 10);
            if (errno || *end || frames <= 0)
                goto usage;
        } else if (!strcmp(argv[i], "--screenshot") && i + 1 < argc && !screenshot) {
            screenshot = absolute_path(argv[++i]);
            if (!screenshot)
                goto usage;
        } else if (!strncmp(argv[i], "--", 2)) {
            goto usage;
        } else {
            argv[count++] = argv[i];
        }
    }
    mdk_platform_headless(frames > 0);
    if (!find_data(data, err, sizeof err))
        mdk_platform_error(err);
    else
        status = launch(count, argv, frames, screenshot);
    free(screenshot);
    return status;
usage:
    fprintf(stderr, "Usage: %s [--data DIR] [--frames N] [--screenshot FILE.bmp] [game options]\n", argv[0]);
    free(screenshot);
    return 1;
}
