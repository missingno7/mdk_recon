#include <stdio.h>
#include <string.h>
#include <ctype.h>
#include <io.h>
#include <sys/stat.h>
#include <sys/utime.h>
#include "state.h"
#include "config.h"
#include "mdkmem.h"
#include "mdkfile.h"






extern int NameMatches(const char *, const char *, int);





#define COPY_SIZE 65536L
#define PATH_SIZE 512
/* Modes 1-3 are CD only, default disk/CD lookup and temporary files. See 4-6 below. */
enum {
    CD_ONLY = 1,
    TEMP_FILES = 3,
    CACHE = 4,
    TEMP_CACHE = 5,
    HD_FIRST = 6
};

/* A drive specifier ending in ':' is left drive-relative. */
#define NEED_SLASH(c) (isalnum(c) || (c) == '_' || (c) == '~' || (c) == '$')

void SavePath(char *name, char *out)
{
    char *p;

    strcpy(out, config.hddata);
    p = out;

    if (*out) {
        p += strlen(out);
        if (NEED_SLASH(p[-1]))
            *p++ = '\\';
    }

    strcpy(p, "SAVES\\");
    strcat(p, name);
}

/* The right bound includes the dot, or the final character if
 * the filename has no extension. */
void get_fnptrs(char *path, char **name, char **inclusive_end)
{
    char *p;
    char *dot;

    p = path + strlen(path) - 1;
    dot = p;
    /* For bare names the backward scan stops after comparing a pointer before the buffer. */
    for (; p >= path; p--) {
        if (*p == '/' || *p == '\\')
            break;
        if (*p == '.')
            dot = p;
    }

    *name = p + 1;
    *inclusive_end = dot;
}

void get_scratchpath(char *name, char *out)
{
    if (*config.hddata) {
        strcpy(out, config.hddata);
        out += strlen(out);
        if (NEED_SLASH(out[-1]))
            *out++ = '\\';
        strcpy(out, "SCRATCH\\");
        strcat(out, name);
    } else {
        strcpy(out, "SCRATCH\\");
        strcat(out, name);
    }
}

void get_cdpath(char *name, char *out)
{
    char *base, *p;

    if (config.hduse == HD_FIRST)
        base = config.hddata;
    else
        base = config.cddata;

    if (!*base) {
        strcpy(out, name);
    } else {
        strcpy(out, base);
        p = out + strlen(out);
        if (NEED_SLASH(p[-1]))
            *p++ = '\\';

        strcpy(p, name);
    }
}

void HardDiskPath(char *name, char *out)
{
    char *p;
    if (!*config.hddata) {
        strcpy(out, name);
    } else {
        strcpy(out, config.hddata);
        p = out + strlen(out);
        if (NEED_SLASH(p[-1]))
            *p++ = '\\';

        strcpy(p, name);
    }
}
/* Preserve the source timestamps so the next cache check can
 * distinguish a changed file from an existing copy. */

void mdk_file_copy(char *src, char *dst, Progress progress)
{
    FILE *in;
    FILE *out;
    char *buffer;
    long total;
    long bytes_left;
    long bytes_copied;
    long count;
    struct stat info;
    struct utimbuf times;

    /* Both open failures go through the fatal dialog. */

    in = fopen(src, "rb");
    if (!in)
        file_open_error(src);

    out = fopen(dst, "wb");
    if (!out)
        file_open_error(dst);

    /* Determine total bytes before reporting progress. */
    fseek(in, 0, SEEK_END);
    bytes_left = ftell(in);
    rewind(in);
    total = bytes_left;

    buffer = MemAllocMsg(COPY_SIZE, "copybuff", SOURCE, __LINE__);

    bytes_copied = 0;
    while (bytes_left > 0) {
        if (progress)
            progress(bytes_copied, total);

        if (bytes_left > COPY_SIZE)
            count = COPY_SIZE;
        else
            count = bytes_left;

        if (fread(buffer, count, 1, in) != 1)
            file_io_error(src);
        if (fwrite(buffer, count, 1, out) != 1)
            file_io_error(dst);

        bytes_copied += count;
        bytes_left -= count;
    }

    mem_free(buffer, SOURCE, __LINE__);
    fclose(out);
    fclose(in);
    if (!stat(src, &info)) {
        times.actime = info.st_atime;
        times.modtime = info.st_mtime;
        utime(dst, &times);
    }
}
/* Debug cache freshness uses size and time. Alias matching checks the stored name. */
int SameFile(char *a, char *b)
{
    struct stat first, second;
    if (stat(a, &first))
        return 0;
    if (stat(b, &second))
        return 0;
    if (first.st_mtime != second.st_mtime)
        return 0;
    if (first.st_size != second.st_size)
        return 0;
    return 1;
}

FILE *mdk_fopen_cd(char *name, char *mode)
{
    char path[PATH_SIZE];
    FILE *fp;
    get_cdpath(name, path);
    fp = fopen(path, mode);
    if (!fp && config.hduse == HD_FIRST) {
        config.hduse = CD_ONLY;
        get_cdpath(name, path);
        config.hduse = HD_FIRST;
        fp = fopen(path, mode);
    }
    return fp;
}

void FindData(char *name, char *path)
{
    FILE *fp;
    get_cdpath(name, path);
    fp = fopen(path, "rb");
    if (!fp && config.hduse == HD_FIRST) {
        config.hduse = CD_ONLY;
        get_cdpath(name, path);
        config.hduse = HD_FIRST;
        fp = fopen(path, "rb");
    }
    if (!fp)
        *path = 0;
    else
        fclose(fp);
}

FILE *mdk_fopen_hd(char *name, char *mode)
{
    char path[PATH_SIZE];
    FILE *fp;
    HardDiskPath(name, path);
    fp = fopen(path, mode);
    if (fp)
        return fp;
    return mdk_fopen_cd(name, mode);
}

FILE *OpenDirect(char *name, char *mode)
{
    return fopen(name, mode);
}

FILE *mdk_fopen_level(char *name, char *mode)
{
    char scratch[PATH_SIZE], source[PATH_SIZE];
    char *start, *end;
    FILE *fp;
    if (config.hduse != CACHE && config.hduse != TEMP_CACHE)
        return mdk_fopen_cd(name, mode);
    get_fnptrs(name, &start, &end);
    get_scratchpath(start, scratch);
    get_cdpath(name, source);
    if (!GAME_STATE.debug_enabled || SameFile(scratch, source)) {
        fp = fopen(scratch, mode);
        if (fp)
            return fp;
    }
    mdk_file_copy(source, scratch, NULL);
    return fopen(scratch, mode);
}

FILE *mdk_fopen_levelo(char *name, char *alias, char *mode)
{
    char scratch[PATH_SIZE], source[PATH_SIZE], header[CACHE_HEADER_BYTES];
    char *start, *end;
    FILE *fp;
    if (config.hduse == CD_ONLY || config.hduse == HD_FIRST)
        return mdk_fopen_cd(name, mode);
    get_fnptrs(name, &start, &end);
    get_scratchpath(alias, scratch);
    get_cdpath(name, source);
    if (!GAME_STATE.debug_enabled || SameFile(scratch, source)) {
        fp = fopen(scratch, mode);
        if (fp) {
            if (fread(header, sizeof(header), 1, fp) == 1 &&
                NameMatches(header + CACHE_NAME_OFFSET, start, end - start + 1)) {
                rewind(fp);
                return fp;
            }
            fclose(fp);
        }
    }
    mdk_file_copy(source, scratch, NULL);
    return fopen(scratch, mode);
}

FILE *mdk_fopen_levelx(char *name, char *alias, char *mode)
{
    if (config.hduse != CACHE && config.hduse != TEMP_CACHE)
        return mdk_fopen_cd(name, mode);
    return mdk_fopen_levelo(name, alias, mode);
}

void verify_copy_level(char *name, Progress progress)
{
    char scratch[PATH_SIZE], source[PATH_SIZE];
    char *start, *end;
    if (progress)
        progress(0, 1);
    get_fnptrs(name, &start, &end);
    get_scratchpath(start, scratch);
    get_cdpath(name, source);
    if (!GAME_STATE.debug_enabled || SameFile(scratch, source))
        if (!access(scratch, 0))
            return;
    mdk_file_copy(source, scratch, progress);
}

void verify_copy_levelx(char *name, char *alias, Progress progress)
{
    char scratch[PATH_SIZE], source[PATH_SIZE], header[CACHE_HEADER_BYTES];
    char *end, *start;
    FILE *fp;
    if (progress)
        progress(0, 1);
    get_fnptrs(name, &start, &end);
    get_scratchpath(alias, scratch);
    get_cdpath(name, source);
    if (!GAME_STATE.debug_enabled || SameFile(scratch, source)) {
        fp = fopen(scratch, "rb");
        if (fp) {
            if (fread(header, sizeof(header), 1, fp) == 1 &&
                NameMatches(header + CACHE_NAME_OFFSET, start, end - start + 1)) {
                fclose(fp);
                return;
            }
            fclose(fp);
        }
    }
    mdk_file_copy(source, scratch, progress);
}


void ClearScratch(void)
{
    char path[PATH_SIZE];
    struct find_t file;
    char *p;
    if (config.hduse != TEMP_FILES && config.hduse != TEMP_CACHE)
        return;

    if (!*config.hddata) {
        strcpy(path, "SCRATCH\\");
    } else {
        strcpy(path, config.hddata);
        p = path + strlen(path);
        if (NEED_SLASH(p[-1]))
            *p++ = '\\';
        strcpy(p, "SCRATCH\\");
    }
    p = path + strlen(path);
    strcpy(p, "*.*");
    if (!_dos_findfirst(path, 0, &file)) {
        do {
            strcpy(p, file.name);
            remove(path);
        } while (!_dos_findnext(&file));
    }
    _dos_findclose(&file);
}
