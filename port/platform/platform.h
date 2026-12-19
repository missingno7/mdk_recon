/* SDL window, bounded runs and per-user storage. */
#ifndef MDK_PLATFORM_H
#define MDK_PLATFORM_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

enum { MDK_SCREEN_WIDTH = 640, MDK_SCREEN_HEIGHT = 480 };

enum UiFilter { UI_SHARP, UI_LINEAR, UI_NEAREST };

typedef struct {
    enum UiFilter ui_filter;
    bool enhanced, fill, linear, depth, full_size, fullscreen;
    int scale, samples, anisotropy, vsync, width, height;
} VideoOptions;

extern VideoOptions video;
void mdk_video_option(const char *name, const char *value);
/* Load before command-line options. The launcher then changes to the user directory. */
void mdk_settings_load(const char *user, char *data, size_t size);
bool mdk_settings_save(const char *name, const char *value);

int mdk_platform_open(const char *title, char *err, unsigned err_size);
void mdk_platform_close(void);

/* Report an error at start-up: on stderr, and in a message box unless the program runs headless. */
void mdk_platform_error(const char *message);
void mdk_platform_headless(int on);
void mdk_platform_run_options(long frames, const char *screenshot);
/* Optional input source for scripted runs. Called on the game thread before polling. */
void mdk_platform_set_event_source(void (*source)(void));
int mdk_platform_result(void);
int mdk_platform_bounded(void);

/* The program's own folder, and the user's folder for settings and saves (created if needed). Both end with a
 * path separator; NULL if unavailable. */
const char *mdk_platform_base_dir(void);
const char *mdk_platform_user_dir(void);

#endif
