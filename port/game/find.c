/* The game enumerates *.SAV, *.* and prefix*.gif. */
#include "mdkfile.h"
#include <ctype.h>
#include <dirent.h>
#include <string.h>

static int equal_name(const char *a, const char *b, size_t count)
{
    while (count--)
        if (toupper((unsigned char)*a++) != toupper((unsigned char)*b++))
            return 0;
    return 1;
}

unsigned _dos_findfirst(const char *path, unsigned attrib, struct find_t *find)
{
    char directory[512];
    const char *name = path;
    (void)attrib;
    find->directory = NULL;
    for (const char *p = path; *p; ++p)
        if (*p == '/' || *p == '\\') name = p + 1;
    size_t length = (size_t)(name - path);
    if (length >= sizeof directory || strlen(name) >= sizeof find->pattern)
        return 1;
    memcpy(directory, path, length);
    directory[length] = 0;
    strcpy(find->pattern, name);
    find->directory = opendir(length ? directory : ".");
    return _dos_findnext(find);
}

unsigned _dos_findnext(struct find_t *find)
{
    const char *star = strchr(find->pattern, '*');
    struct dirent *entry;
    if (!find->directory || !star) return 1;
    size_t prefix = (size_t)(star - find->pattern);
    size_t suffix = strcmp(star, "*.*") ? strlen(star + 1) : 0;
    while ((entry = readdir(find->directory)) != NULL) {
        const char *name = entry->d_name;
        size_t length = strlen(name);
        if (name[0] == '.' || length >= sizeof find->name || length < prefix + suffix)
            continue;
        if (equal_name(name, find->pattern, prefix) &&
            equal_name(name + length - suffix, star + 1, suffix)) {
            strcpy(find->name, name);
            return 0;
        }
    }
    _dos_findclose(find);
    return 1;
}

unsigned _dos_findclose(struct find_t *find)
{
    if (find->directory)
        closedir(find->directory);
    find->directory = NULL;
    return 0;
}
