/* Launcher preferences live beside the game's independently rewritten MDK.CFG. */
#include "platform.h"
#include <SDL3/SDL_filesystem.h>
#include <SDL3/SDL_timer.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define SETTINGS "settings.cfg"

/* Read whole lines, including their original terminators. A long unknown line
 * must never turn into a second option or lose a suffix on a menu edit. */
typedef struct {
    char *text;
    size_t length, capacity;
} Line;

static bool next_line(FILE *file, Line *line)
{
    line->length = 0;
    int c;
    while ((c = fgetc(file)) != EOF) {
        if (line->length + 1 >= line->capacity) {
            size_t size = line->capacity ? line->capacity * 2 : 256;
            char *text = realloc(line->text, size);
            if (!text)
                return false;
            line->capacity = size;
            line->text = text;
        }
        line->text[line->length++] = (char)c;
        if (c == '\n')
            break;
    }
    if (!line->length)
        return false;
    line->text[line->length] = 0;
    return true;
}

void mdk_settings_load(const char *user, char *data, size_t size)
{
    char path[2048];
    if (size)
        data[0] = 0;
    if (!user || snprintf(path, sizeof path, "%s/" SETTINGS, user) >= (int)sizeof path)
        return;
    FILE *file = fopen(path, "rb");
    if (!file)
        return;
    Line line = {0};
    while (next_line(file, &line)) {
        char *key = line.text;
        size_t n = strcspn(key, "= \t\r\n;#");
        if (!n || key[n] != '=')
            continue;
        key[n] = 0;
        char *value = key + n + 1;
        value[strcspn(value, "\r\n")] = 0;
        if (!strcmp(key, "data")) {
            if (*value && strlen(value) < size)
                strcpy(data, value);
        } else {
            mdk_video_option(key, value);
        }
    }
    free(line.text);
    fclose(file);
}

/* The game runs in the user directory. Replace just the chosen key, including
 * any duplicate definitions. Never serialize the other running options. */
bool mdk_settings_save(const char *name, const char *value)
{
    FILE *old = fopen(SETTINGS, "rb");
    if (!old && errno != ENOENT)
        return false;
    char tmp[64];
    snprintf(tmp, sizeof tmp, SETTINGS ".%llu.tmp", (unsigned long long)SDL_GetPerformanceCounter());
    FILE *out = fopen(tmp, "wb");
    if (!out) {
        if (old)
            fclose(old);
        return false;
    }
    bool ok = fprintf(out, "%s=%s\n", name, value) > 0;
    if (old) {
        size_t n = strlen(name);
        Line line = {0};
        while (ok && next_line(old, &line)) {
            if (line.length > n && line.text[n] == '=' && !memcmp(line.text, name, n))
                continue;
            ok = fwrite(line.text, 1, line.length, out) == line.length;
        }
        ok = ok && feof(old) && !ferror(old);
        free(line.text);
        fclose(old);
    }
    if (fclose(out) == 0 && ok && SDL_RenamePath(tmp, SETTINGS))
        return true;
    remove(tmp);
    return false;
}
