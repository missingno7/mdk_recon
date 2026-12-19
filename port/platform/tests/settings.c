/* CTest runs this in a private user directory. No SDL initialization or window. */
#include "platform/platform.h"
#undef NDEBUG
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void)
{
    const char *user = getenv("MDK_USER_DIR");
    char data[256];
    VideoOptions defaults = video;
    assert(user && *user);
    remove("settings.cfg");
    mdk_settings_load(user, data, sizeof data);
    assert(!*data && video.scale == 100);
    assert(mdk_settings_save("render_scale", "125"));

    const char keep[] = "# profile\r\ndata=D:/Games/MDK Gold\r\nskill = 2\n;comment\n"
                        "render_scale_extra=future\r\nvsync=off\n";
    FILE *file = fopen("settings.cfg", "ab");
    assert(file);
    fputs(keep, file);
    fputs("render_scale=150\n#future=", file);
    for (int i = 0; i < 4096; ++i)
        fputc('a', file);
    fputs("render_scale=200", file);
    assert(fclose(file) == 0);

    mdk_settings_load(user, data, sizeof data);
    assert(!strcmp(data, "D:/Games/MDK Gold") && video.scale == 150 && video.vsync == 0);
    mdk_video_option("vsync", "adaptive");
    mdk_video_option("depth", "on");
    assert(mdk_settings_save("render_scale", "175"));
    assert(video.vsync == -1 && video.depth);

    file = fopen("settings.cfg", "rb");
    assert(file);
    char text[8192] = {0};
    size_t n = fread(text, 1, sizeof text, file);
    assert(n < sizeof text && feof(file));
    fclose(file);
    assert(strstr(text, keep) && !strstr(text, "depth="));
    assert(!strstr(text, "render_scale=125") && !strstr(text, "render_scale=150"));
    char *tail = strstr(text, "#future=");
    assert(tail && strlen(tail) == 8 + 4096 + strlen("render_scale=200"));
    assert(!strcmp(tail + 8 + 4096, "render_scale=200"));

    video = defaults;
    mdk_settings_load(user, data, sizeof data);
    assert(video.scale == 175 && !video.depth && video.vsync == 0);
    mdk_video_option("vsync", "adaptive");
    assert(mdk_settings_save("vsync", "on"));
    mdk_settings_load(user, data, sizeof data);
    assert(video.vsync == 1 && video.scale == 175);
    return 0;
}
