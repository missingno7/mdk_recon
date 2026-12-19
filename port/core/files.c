#include "core/files.h"

#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#include <sys/stat.h>
#define MDK_SEP '\\'
#else
#include <dirent.h>
#include <strings.h>
#include <sys/stat.h>
#define MDK_SEP '/'
#endif

#ifndef _WIN32
/* The game compares names with the Watcom/MSVC spellings (posix_abi.h). */
int stricmp(const char *a, const char *b)
{
    return strcasecmp(a, b);
}

int _stricmp(const char *a, const char *b)
{
    return strcasecmp(a, b);
}
#endif

static char root[1024];

static int is_file(const char *path)
{
    struct stat st;
    return stat(path, &st) == 0 && S_ISREG(st.st_mode);
}

/* Append one path component COMP (LEN bytes) to PATH. On case-sensitive systems, take the directory entry that
 * matches regardless of case. */
static int append(char *path, size_t size, const char *comp, size_t len)
{
    size_t used = strlen(path);
    if (used + 1 + len + 1 > size)
        return 0;
    path[used++] = MDK_SEP;
    memcpy(path + used, comp, len);
    path[used + len] = 0;
#ifndef _WIN32
    {
        struct stat st;
        DIR *dir;
        struct dirent *entry;
        if (stat(path, &st) == 0)
            return 1;
        path[used - 1] = 0;
        dir = opendir(path[0] ? path : "/");
        path[used - 1] = MDK_SEP;
        if (!dir)
            return 1;
        while ((entry = readdir(dir)) != NULL) {
            if (strlen(entry->d_name) == len && strncasecmp(entry->d_name, comp, len) == 0) {
                memcpy(path + used, entry->d_name, len);
                break;
            }
        }
        closedir(dir);
    }
#endif
    return 1;
}

int mdk_files_resolve(const char *name, char *path, size_t path_size)
{
    const char *p = name;
    if (strlen(root) + 1 > path_size)
        return 0;
    strcpy(path, root);
    while (*p) {
        size_t len = strcspn(p, "\\/");
        if (len && !append(path, path_size, p, len))
            return 0;
        p += len;
        if (*p)
            p++;
    }
    return is_file(path);
}

int mdk_files_set_root(const char *dir, char *err, size_t err_size)
{
    static const char *const required[] = { "MISC\\OPTIONS.BNI", "TRAVERSE", "STREAM", "FALL3D" };
    char saved[sizeof root], path[1024];
    size_t len = strlen(dir), i;
    struct stat st;
    if (len == 0 || len >= sizeof root) {
        snprintf(err, err_size, "no data folder given");
        return 0;
    }
    strcpy(saved, root);
    strcpy(root, dir);
    while (len > 1 && (root[len - 1] == '/' || root[len - 1] == '\\'))
        root[--len] = 0;
    for (i = 0; i < sizeof required / sizeof *required; i++) {
        int found = mdk_files_resolve(required[i], path, sizeof path);
        if (!found && i > 0)
            found = stat(path, &st) == 0 && S_ISDIR(st.st_mode);
        if (!found) {
            snprintf(err, err_size, "%s is not an MDK folder: %s is missing", dir, required[i]);
            strcpy(root, saved);
            return 0;
        }
    }
    return 1;
}

const char *mdk_files_root(void)
{
    return root;
}

FILE *mdk_files_open(const char *name)
{
    char path[1024];
    if (!root[0] || !mdk_files_resolve(name, path, sizeof path))
        return NULL;
    return fopen(path, "rb");
}

int mdk_files_read(const char *name, uint8_t **data, size_t *size)
{
    FILE *f = mdk_files_open(name);
    long length;
    *data = NULL;
    *size = 0;
    if (!f)
        return 0;
    if (fseek(f, 0, SEEK_END) != 0 || (length = ftell(f)) < 0 || fseek(f, 0, SEEK_SET) != 0) {
        fclose(f);
        return 0;
    }
    *data = malloc(length ? (size_t)length : 1);
    if (!*data || fread(*data, 1, (size_t)length, f) != (size_t)length) {
        free(*data);
        *data = NULL;
        fclose(f);
        return 0;
    }
    fclose(f);
    *size = (size_t)length;
    return 1;
}
