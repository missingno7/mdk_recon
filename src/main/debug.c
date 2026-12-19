/* Inferred path main/debug.c from the TU map. No retail source path in this range. */
#include "state.h"
#include "archive.h"

#include "config.h"

#define FATAL_EXIT_STATUS 999

void display_error(const char *);

static int errors_logged = 0;
static int show_errors = 1;

void debug_error(const char *message)
{
    FILE *log;

    if (!GAME_STATE.debug_enabled)
        return;
    log = fopen("debug.err", "at");
    if (!log)
        return;
    fprintf(log, "%s\n", message);
    fclose(log);
    errors_logged++;
}

void show_error(const char *message)
{
    if (show_errors) {
        show_errors = 0;
        display_error(message);
        show_errors = 1;
    } else {
        debug_error(message);
    }
}

void clear_error_log(void)
{
    remove("debug.err");
}

void report_debug_errors(void)
{
    if (!errors_logged)
        return;
    printf("Debug error messages in debug.err file\n");
}

void file_open_error(const char *name)
{
    char message[512];

    sprintf(message, "Error opening/accessing %s", name);
    show_error(message);
    QuitGame(FATAL_EXIT_STATUS);
}

void data_find_error(const char *name)
{
    char message[512];

    sprintf(message, "Error finding %s", name);
    show_error(message);
    QuitGame(FATAL_EXIT_STATUS);
}

void file_io_error(const char *name)
{
    char message[512];

    sprintf(message, "Error in data in %s", name);
    show_error(message);
    QuitGame(FATAL_EXIT_STATUS);
}

void FatalError(const char *message)
{
    show_error(message);
    QuitGame(FATAL_EXIT_STATUS);
}
