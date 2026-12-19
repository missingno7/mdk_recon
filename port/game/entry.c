/* Keep the original argument parser and startup sequence in main/main.c. */
#include "game_main.h"
#include "window.h"
#include "core/files.h"
#include <stdlib.h>
#include <string.h>

int WINAPI WinMain(HINSTANCE, HINSTANCE, char *, int);

int mdk_game_main(int argc, char **argv)
{
    size_t bytes = 1;
    for (int i = 1; i < argc; ++i)
        bytes += strlen(argv[i]) + 1;
    char *command = malloc(bytes);
    if (!command)
        return 1;
    char *end = command;
    for (int i = 1; i < argc; ++i) {
        if (i > 1)
            *end++ = ' ';
        size_t length = strlen(argv[i]);
        memcpy(end, argv[i], length);
        end += length;
    }
    *end = 0;
    int status = WinMain(NULL, NULL, command, 1);
    free(command);
    return status;
}

/* The launcher checks the installed data before starting the game. */
int verify_cd(void)
{
    return mdk_files_root()[0] != 0;
}
