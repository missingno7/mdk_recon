#include <stdio.h>
#include <string.h>
#include <ctype.h>
#include <io.h>
#include <sys/stat.h>
#include <sys/utime.h>

#include "config.h"
#include "mdkmem.h"
#include "mdkfile.h"






extern int NameMatches(char *, char *, int);





#define COPY_SIZE 65536L
#define PATH_SIZE 512

enum {
    CD_ONLY = 1,
    TEMP_FILES = 3,
    CACHE = 4,
    TEMP_CACHE = 5,
    HD_FIRST = 6
};

/* A drive specifier ending in ':' is left drive-relative. */
#define NEED_SLASH(c) (isalnum(c) || (c) == '_' || (c) == '~' || (c) == '$')
/* UNRESOLVED: unplaced CONST pool */
void SavePath(char *name, char *out)
{
    char *p;

    strcpy(out, hddata);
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
void SplitName(char *path, char **name, char **end)
{
    char *p;
    char *dot;

    p = path + strlen(path) - 1;
    dot = p;

    for (; p >= path; p--) {
        if (*p == '/' || *p == '\\')
            break;
        if (*p == '.')
            dot = p;
    }

    *name = p + 1;
    *end = dot;
}
/* UNRESOLVED: unplaced CONST pool */
void ScratchPath(char *name, char *out)
{
    if (*hddata) {
        strcpy(out, hddata);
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

void DataPath(char *name, char *out)
{
    char *base, *p;

    if (hduse == HD_FIRST)
        base = hddata;
    else
        base = cddata;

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
    if (!*hddata) {
        strcpy(out, name);
    } else {
        strcpy(out, hddata);
        p = out + strlen(out);
        if (NEED_SLASH(p[-1]))
            *p++ = '\\';

        strcpy(p, name);
    }
}
/* Preserve the source timestamps so the next cache check can
 * distinguish a changed file from an existing copy. */
/* UNRESOLVED: unplaced CONST pool */
void CopyFileData(char *src, char *dst, Progress progress)
{
    FILE *in;
    FILE *out;
    char *buffer;
    long total;
    long left;
    long done;
    long count;
    struct stat info;
    struct utimbuf times;

    /* Both open failures go through the fatal dialog. */

    in = fopen(src, "rb");
    if (!in)
        fatal_open_error(src);

    out = fopen(dst, "wb");
    if (!out)
        fatal_open_error(dst);

    /* Determine total bytes before reporting progress. */
    fseek(in, 0, SEEK_END);
    left = ftell(in);
    rewind(in);
    total = left;

    buffer = MemAllocMsg(COPY_SIZE, "copybuff", SOURCE, __LINE__);

    done = 0;
    while (left > 0) {
        if (progress)
            progress(done, total);

        if (left > COPY_SIZE)
            count = COPY_SIZE;
        else
            count = left;

        if (fread(buffer, count, 1, in) != 1)
            fatal_read_error(src);
        if (fwrite(buffer, count, 1, out) != 1)
            fatal_read_error(dst);

        done += count;
        left -= count;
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

FILE *OpenData(char *name, char *mode)
{
    char path[PATH_SIZE];
    FILE *fp;
    DataPath(name, path);
    fp = fopen(path, mode);
    if (!fp && hduse == HD_FIRST) {
        hduse = CD_ONLY;
        DataPath(name, path);
        hduse = HD_FIRST;
        fp = fopen(path, mode);
    }
    return fp;
}
/* UNRESOLVED: unplaced CONST pool */
void FindData(char *name, char *path)
{
    FILE *fp;
    DataPath(name, path);
    fp = fopen(path, "rb");
    if (!fp && hduse == HD_FIRST) {
        hduse = CD_ONLY;
        DataPath(name, path);
        hduse = HD_FIRST;
        fp = fopen(path, "rb");
    }
    if (!fp)
        *path = 0;
    else
        fclose(fp);
}

FILE *OpenHardDisk(char *name, char *mode)
{
    char path[PATH_SIZE];
    FILE *fp;
    HardDiskPath(name, path);
    fp = fopen(path, mode);
    if (fp)
        return fp;
    return OpenData(name, mode);
}

FILE *OpenDirect(char *name, char *mode)
{
    return fopen(name, mode);
}
/* UNRESOLVED: needs ScratchPath_, CopyFileData_ */
FILE *OpenScratch(char *name, char *mode)
{
    char scratch[PATH_SIZE], source[PATH_SIZE];
    char *start, *end;
    FILE *fp;
    if (hduse != CACHE && hduse != TEMP_CACHE)
        return OpenData(name, mode);
    SplitName(name, &start, &end);
    ScratchPath(start, scratch);
    DataPath(name, source);
    if (!debug_enabled || SameFile(scratch, source)) {
        fp = fopen(scratch, mode);
        if (fp)
            return fp;
    }
    CopyFileData(source, scratch, NULL);
    return fopen(scratch, mode);
}
/* UNRESOLVED: needs ScratchPath_, CopyFileData_ */
FILE *OpenNamedScratch(char *name, char *alias, char *mode)
{
    char scratch[PATH_SIZE], source[PATH_SIZE], header[256];
    char *start, *end;
    FILE *fp;
    if (hduse == CD_ONLY || hduse == HD_FIRST)
        return OpenData(name, mode);
    SplitName(name, &start, &end);
    ScratchPath(alias, scratch);
    DataPath(name, source);
    if (!debug_enabled || SameFile(scratch, source)) {
        fp = fopen(scratch, mode);
        if (fp) {
            if (fread(header, sizeof(header), 1, fp) == 1 &&
                NameMatches(header + 4, start, end - start + 1)) {
                rewind(fp);
                return fp;
            }
            fclose(fp);
        }
    }
    CopyFileData(source, scratch, NULL);
    return fopen(scratch, mode);
}
/* UNRESOLVED: needs OpenNamedScratch_ */
FILE *file_open(char *name, char *alias, char *mode)
{
    if (hduse != CACHE && hduse != TEMP_CACHE)
        return OpenData(name, mode);
    return OpenNamedScratch(name, alias, mode);
}
/* UNRESOLVED: needs ScratchPath_, CopyFileData_ */
void CacheData(char *name, Progress progress)
{
    char scratch[PATH_SIZE], source[PATH_SIZE];
    char *start, *end;
    if (progress)
        progress(0, 1);
    SplitName(name, &start, &end);
    ScratchPath(start, scratch);
    DataPath(name, source);
    if (!debug_enabled || SameFile(scratch, source))
        if (!access(scratch, 0))
            return;
    CopyFileData(source, scratch, progress);
}
/* UNRESOLVED: unplaced CONST pool */
void CacheNamedData(char *name, char *alias, Progress progress)
{
    char scratch[PATH_SIZE], source[PATH_SIZE], header[256];
    char *end, *start;
    FILE *fp;
    if (progress)
        progress(0, 1);
    SplitName(name, &start, &end);
    ScratchPath(alias, scratch);
    DataPath(name, source);
    if (!debug_enabled || SameFile(scratch, source)) {
        fp = fopen(scratch, "rb");
        if (fp) {
            if (fread(header, sizeof(header), 1, fp) == 1 &&
                NameMatches(header + 4, start, end - start + 1)) {
                fclose(fp);
                return;
            }
            fclose(fp);
        }
    }
    CopyFileData(source, scratch, progress);
}

/* UNRESOLVED: unplaced CONST pool */
void ClearScratch(void)
{
    char path[PATH_SIZE];
    struct find_t file;
    char *p;
    if (hduse != TEMP_FILES && hduse != TEMP_CACHE)
        return;

    if (!*hddata) {
        strcpy(path, "SCRATCH\\");
    } else {
        strcpy(path, hddata);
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
