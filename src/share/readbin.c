/* Retail readers. Unrecovered source lines precede the two allocation sites. */
#include <stdio.h>
#include <stdlib.h>
#include "mdkmem.h"
#include "mdkfile.h"











extern int gameInitialized;
















































































































































































/* UNRESOLVED: unplaced CONST pool */
void readBitmap(const char *name, int *outWidth, int *outHeight, byte **outPixels, byte *palette)
{
    FILE *fp;
    byte *pixels;
    int n, width, height;
    unsigned short dim;

    fp = OpenData(name, "rb");
    if (!fp)
        fatal_open_error(name);

    n = fread(palette, 1, 768, fp);
    if (n != 768)
        fatal_read_error(name);
    n = fread(&dim, 2, 1, fp);
    *outWidth = width = dim;
    n = fread(&dim, 2, 1, fp);
    *outHeight = height = dim;


    *outPixels = pixels = MemAllocMsg(width * height, "bm", SOURCE, __LINE__);
    if (!pixels)
        QuitGame(1);
    n = fread(pixels, width, height, fp);
    if (n != height)
        fatal_read_error(name);
    fclose(fp);
}



















































































































































































/* UNRESOLVED: unplaced CONST pool */
void readBin(const char *name, byte **out)
{
    FILE *fp;
    byte *data;
    int size;

    fp = OpenData(name, "rb");
    if (!fp) {
        if (!gameInitialized) {
            fprintf(stderr, "Error opening %s - check manual\n", name);
            exit(1);
        }
        fatal_open_error(name);
    }
    if (fread(&size, sizeof(size), 1, fp) != 1)
        fatal_read_error(name);


    *out = data = MemAllocMsg(size, "bin", SOURCE, __LINE__);
    if (!data)
        QuitGame(1);
    if (fread(data, 1, size, fp) != size)
        fatal_read_error(name);
    fclose(fp);
}
/* UNRESOLVED: unplaced CONST pool */
void readBinAlloc(const char *name, byte **out, Allocate alloc)
{
    FILE *fp;
    byte *data;
    int size;

    fp = OpenData(name, "rb");
    if (!fp) {
        if (!gameInitialized) {
            fprintf(stderr, "Error opening %s - check manual\n", name);
            exit(1);
        }
        fatal_open_error(name);
    }
    if (fread(&size, sizeof(size), 1, fp) != 1)
        fatal_read_error(name);
    *out = data = alloc(size);
    if (fread(data, 1, size, fp) != size)
        fatal_read_error(name);
    fclose(fp);
}
/* UNRESOLVED: unplaced CONST pool */
void readBinLocal(const char *name, byte **out, Allocate alloc)
{
    FILE *fp;
    byte *data;
    int size;

    fp = OpenHardDisk(name, "rb");
    if (!fp) {
        if (!gameInitialized) {
            fprintf(stderr, "Error opening %s - check manual\n", name);
            exit(1);
        }
        fatal_open_error(name);
    }
    if (fread(&size, sizeof(size), 1, fp) != 1)
        fatal_read_error(name);
    *out = data = alloc(size);
    if (!data)
        QuitGame(1);
    if (fread(data, 1, size, fp) != size)
        fatal_read_error(name);
    fclose(fp);
}
/* UNRESOLVED: unplaced CONST pool */
void readBinLevel(const char *name, byte **out, Allocate alloc)
{
    FILE *fp;
    byte *data;
    int size;

    fp = OpenScratch(name, "rb");
    if (!fp)
        fatal_open_error(name);
    if (fread(&size, sizeof(size), 1, fp) != 1)
        fatal_read_error(name);
    *out = data = alloc(size);
    if (fread(data, 1, size, fp) != size)
        fatal_read_error(name);
    fclose(fp);
}
/* UNRESOLVED: unplaced CONST pool */
void file_load_whole(const char *name, const char *base, byte **out, Allocate alloc)
{
    FILE *fp;
    byte *data;
    int size;

    fp = file_open(name, base, "rb");
    if (!fp)
        fatal_open_error(name);
    if (fread(&size, sizeof(size), 1, fp) != 1)
        fatal_read_error(name);
    *out = data = alloc(size);
    if (fread(data, 1, size, fp) != size)
        fatal_read_error(name);
    fclose(fp);
}
/* UNRESOLVED: unplaced CONST pool */
void file_load_whole_with_size(const char *name, const char *base, byte **out, Allocate alloc, int *outSize)
{
    FILE *fp;
    byte *data;
    int size;

    fp = file_open(name, base, "rb");
    if (!fp)
        fatal_open_error(name);
    if (fread(&size, sizeof(size), 1, fp) != 1)
        fatal_read_error(name);
    *out = data = alloc(size);
    if (fread(data, 1, size, fp) != size)
        fatal_read_error(name);
    fclose(fp);
    *outSize = size;
}
