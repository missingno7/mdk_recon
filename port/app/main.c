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
#include "mdk_version.h"
#include "platform/platform.h"
#include <SDL3/SDL.h>
#define SDL_MAIN_HANDLED
#include <SDL3/SDL_main.h>

static const char *user_directory(void)
{
    const char *user = getenv("MDK_USER_DIR");
    return user && *user ? user : mdk_platform_user_dir();
}

static char configured_data[2048];

static void read_options(void)
{
    char path[2048], line[2048];
    const char *user = user_directory();
    if (!user || snprintf(path, sizeof path, "%s/settings.cfg", user) >= (int)sizeof path)
        return;
    FILE *f = fopen(path, "r");
    if (!f)
        return;
    while (fgets(line, sizeof line, f)) {
        /* Leave the PC game's "name = value" lines to read_config. */
        size_t key = strcspn(line, "= \t\r\n;#");
        if (!key || line[key] != '=')
            continue;
        line[strcspn(line, "\r\n")] = 0;
        line[key] = 0;
        if (!strcmp(line, "data") && line[key + 1])
            strcpy(configured_data, line + key + 1);
        else
            mdk_video_option(line, line + key + 1);
    }
    fclose(f);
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
    if (*configured_data && mdk_files_set_root(configured_data, err, err_size))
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
    /* A failed guess at a Steam or GOG path is not a useful diagnostic. */
    snprintf(err, err_size, "%s", first_err);
    return 0;
}

static void data_error(const char *detail)
{
    char message[1600];
    snprintf(message, sizeof message,
             "MDK could not find the game files. Install your copy of MDK, then put the mdk-port "
             "folder alongside MISC, TRAVERSE, FALL3D and STREAM. Open mdk-port and run mdk.exe again.%s%s",
             *detail ? "\n\n" : "", detail);
    mdk_platform_error(message);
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
    const char *user = user_directory();
    char *data = absolute_path(mdk_files_root());
    if (!data || !mdk_files_set_root(data, err, sizeof err)) {
        data_error(data ? err : "Windows could not open the game folder. Check the folder path.");
        free(data);
        return 1;
    }
    fprintf(stderr, "mdk: game files in %s\n", data);
    free(data);
    if (user)
        fprintf(stderr, "mdk: settings and saves in %s\n", user);
    if (!user || !SDL_CreateDirectory(user) || chdir(user) || !SDL_CreateDirectory("SAVES")) {
        snprintf(err, sizeof err, "MDK could not open your save folder. Check that you can create "
                 "files and folders in %s and that there is free disk space.",
                 user ? user : "your user profile");
        mdk_platform_error(err);
        return 1;
    }
    /* read_config checks mdk_cfg, then C:\MDK.CFG. Always give its first
     * lookup a local file, even on first launch, so writes stay here. */
    FILE *settings = fopen("MDK.CFG", "a+");
    if (!settings || fclose(settings)) {
        snprintf(err, sizeof err, "MDK could not open your settings file (MDK.CFG). "
                 "Check that you can write to the file in %s.", user);
        mdk_platform_error(err);
        return 1;
    }
#ifdef _WIN32
    int error = _putenv_s("mdk_cfg", "MDK.CFG");
#else
    int error = setenv("mdk_cfg", "MDK.CFG", 1);
#endif
    if (error) {
        mdk_platform_error("MDK could not select your settings file. Close other programs and try again.");
        return 1;
    }
    mdk_platform_run_options(frames, screenshot);
    int status = mdk_game_main(argc, argv);
    return status ? status : mdk_platform_result();
}

static void usage(FILE *out)
{
    fputs("MDK native port " MDK_VERSION "\n"
          "Usage: mdk [options] [game options]\n"
          "  --data DIR          Use the MDK folder containing MISC, TRAVERSE, FALL3D and STREAM\n"
          "  --renderer MODE     enhanced (default) or original\n"
          "  --view MODE         fill (default) or original\n"
          "  --window WxH        Initial window size, e.g. 1280x960\n"
          "  --fullscreen MODE   desktop or off (default)\n"
          "  --vsync MODE        on (default), off or adaptive\n"
          "  --frames N          Stop after N frames and suppress error dialogs for testing\n"
          "  --screenshot FILE   Write the final frame as a BMP, e.g. menu.bmp\n"
          "  --help              Show this help\n"
          "  --version           Show the port version\n", out);
}

int main(int argc, char **argv)
{
    const char *data = NULL;
    char *screenshot = NULL;
    char err[1200];
    long frames = -1;
    int count = 1, status = 1;
    SDL_SetMainReady();
    /* Informational requests need neither a game installation nor a user profile. */
    for (int i = 1; i < argc; ++i) {
        if (!strcmp(argv[i], "--version")) {
            puts("MDK native port " MDK_VERSION);
            return 0;
        }
        if (!strcmp(argv[i], "--help")) {
            usage(stdout);
            return 0;
        }
    }
    fprintf(stderr, "mdk: starting MDK native port " MDK_VERSION "\n");
    read_options();
    for (int i = 1; i < argc; ++i) {
        if (!strcmp(argv[i], "--data")) {
            if (i + 1 == argc)
                goto usage;
            data = argv[++i];
        } else if (!strcmp(argv[i], "--frames")) {
            if (i + 1 == argc)
                goto usage;
            char *end;
            errno = 0;
            frames = strtol(argv[++i], &end, 10);
            if (errno || *end || frames <= 0)
                goto usage;
        } else if (!strcmp(argv[i], "--screenshot")) {
            if (i + 1 == argc || screenshot)
                goto usage;
            screenshot = absolute_path(argv[++i]);
            if (!screenshot)
                goto usage;
        } else if (!strncmp(argv[i], "--", 2)) {
            char *name = argv[i] + 2;
            char *value = strchr(name, '=');
            if (value)
                *value++ = 0;
            else if (i + 1 < argc && strncmp(argv[i + 1], "--", 2))
                value = argv[++i];
            for (char *p = name; *p; ++p)
                if (*p == '-')
                    *p = '_';
            mdk_video_option(name, value ? value : "");
        } else {
            argv[count++] = argv[i];
        }
    }
    mdk_platform_headless(frames > 0);
    if (!find_data(data, err, sizeof err))
        data_error(err);
    else
        status = launch(count, argv, frames, screenshot);
    free(screenshot);
    return status;
usage:
    usage(stderr);
    free(screenshot);
    return 1;
}
