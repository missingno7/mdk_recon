#include "platform.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define VIDEO_DEFAULTS { .enhanced = true, .fill = true, .linear = true, .full_size = true, .scale = 100, \
                         .anisotropy = 8, .vsync = 1, .width = 1280, .height = 960 }
static const VideoOptions defaults = VIDEO_DEFAULTS;
VideoOptions video = VIDEO_DEFAULTS;

static int number(const char *s, int low, int high)
{
    char *end;
    long n = strtol(s, &end, 10);
    return *s >= '0' && *s <= '9' && !*end && low <= n && n <= high ? (int)n : -1;
}

void mdk_video_option(const char *name, const char *value)
{
    bool valid = true;
    if (!strcmp(name, "window")) {
        char *end;
        long w = strtol(value, &end, 10);
        int h = (*end == 'x' || *end == 'X') ? number(end + 1, 1, 16384) : -1;
        valid = value[0] >= '0' && value[0] <= '9' && w > 0 && w <= 16384 && h > 0;
        video.width = valid ? (int)w : defaults.width;
        video.height = valid ? h : defaults.height;
    } else if (!strcmp(name, "ui_filter")) {
        valid = !strcmp(value, "sharp") || !strcmp(value, "linear") || !strcmp(value, "nearest");
        video.ui_filter = !strcmp(value, "nearest") ? UI_NEAREST :
                          !strcmp(value, "linear") ? UI_LINEAR : defaults.ui_filter;
    } else if (!strcmp(name, "vsync")) {
        valid = !strcmp(value, "off") || !strcmp(value, "adaptive") || !strcmp(value, "on");
        video.vsync = !strcmp(value, "off") ? 0 : !strcmp(value, "adaptive") ? -1 : defaults.vsync;
    } else if (!strcmp(name, "render_scale")) {
        int n = number(value, 1, 400);
        valid = n > 0;
        video.scale = valid ? n : defaults.scale;
    } else if (!strcmp(name, "anisotropy")) {
        int n = number(value, 1, 16);
        valid = n > 0;
        video.anisotropy = valid ? n : defaults.anisotropy;
    } else if (!strcmp(name, "msaa")) {
        int n = number(value, 0, 8);
        valid = n == 0 || n == 2 || n == 4 || n == 8;
        video.samples = valid ? n : defaults.samples;
    } else {
        const struct {
            const char *name, *on, *off;
            bool *setting, fallback;
        } choices[] = {
            {"renderer", "enhanced", "original", &video.enhanced, defaults.enhanced},
            {"view", "fill", "original", &video.fill, defaults.fill},
            {"texture_filter", "linear", "nearest", &video.linear, defaults.linear},
            {"texture_size", "full", "game", &video.full_size, defaults.full_size},
            {"depth", "on", "off", &video.depth, defaults.depth},
            {"fullscreen", "desktop", "off", &video.fullscreen, defaults.fullscreen}
        };
        valid = false;
        for (size_t i = 0; i < sizeof choices / sizeof *choices; ++i) {
            if (strcmp(choices[i].name, name))
                continue;
            bool on = !strcmp(value, choices[i].on);
            valid = on || !strcmp(value, choices[i].off);
            *choices[i].setting = valid ? on : choices[i].fallback;
            break;
        }
    }
    if (!valid)
        fprintf(stderr, "mdk: ignoring invalid option %s=%s\n", name, value);
}
