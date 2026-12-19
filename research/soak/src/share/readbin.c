/* Retail readers. Unrecovered source lines precede the two allocation sites. */
#include <stdio.h>
#include <stdlib.h>
#include "mdkmem.h"
#include "mdkfile.h"
#ifdef MDK_NATIVE
#include <string.h>
/* The destination slot can be a packed pointer. */
#define STORE_PIXELS(p) do { pixels = (p); memcpy(outPixels, &pixels, sizeof pixels); } while (0)
#else
#define STORE_PIXELS(p) (*outPixels = pixels = (p))
#endif




#include "mdkstate.h"

















































































































































































void read_bin_lbm_cd(const char *name, int *outWidth, int *outHeight, byte **outPixels, byte *palette)
{
    FILE *fp;
    byte *pixels;
    int n, width, height;
    unsigned short dim;

    fp = mdk_fopen_cd(name, "rb");
    if (!fp)
        file_open_error(name);

    n = fread(palette, 1, 768, fp);
    if (n != 768)
        file_io_error(name);
    n = fread(&dim, 2, 1, fp); /* Short reads leave the original dimension variables in use. */
    *outWidth = width = dim;
    n = fread(&dim, 2, 1, fp);
    *outHeight = height = dim;

    /* The unsigned short dimensions multiply as signed ints under the PC ABI. */
    STORE_PIXELS(MemAllocMsg(width * height, "bm", SOURCE, __LINE__));
    if (!pixels)
        QuitGame(1);
    n = fread(pixels, width, height, fp);
    if (n != height)
        file_io_error(name);
    fclose(fp);
}




















































































































































































void read_bin_file_cd(const char *name, byte **out)
{
    FILE *fp;
    byte *data;
    int size;

    fp = mdk_fopen_cd(name, "rb");
    if (!fp) {
        if (!gameInitialized) {
            fprintf(stderr, "Error opening %s - check manual\n", name);
            exit(1);
        }
        file_open_error(name);
    }
    if (fread(&size, sizeof(size), 1, fp) != 1)
        file_io_error(name);


    *out = data = MemAllocMsg(size, "bin", SOURCE, __LINE__);
    if (!data)
        QuitGame(1);
    if (fread(data, 1, size, fp) != size)
        file_io_error(name);
    fclose(fp);
}

void readBinAlloc(const char *name, byte **out, Allocate alloc)
{
    FILE *fp;
    byte *data;
    int size;

    fp = mdk_fopen_cd(name, "rb");
    if (!fp) {
        if (!gameInitialized) {
            fprintf(stderr, "Error opening %s - check manual\n", name);
            exit(1);
        }
        file_open_error(name);
    }
    if (fread(&size, sizeof(size), 1, fp) != 1) /* Size excludes the size word itself. */
        file_io_error(name);
    *out = data = alloc(size);
    if (fread(data, 1, size, fp) != size)
        file_io_error(name);
    fclose(fp);
}

void read_bin_file_hd_mem(const char *name, byte **out, Allocate alloc)
{
    FILE *fp;
    byte *data;
    int size;

    fp = mdk_fopen_hd(name, "rb");
    if (!fp) {
        if (!gameInitialized) {
            fprintf(stderr, "Error opening %s - check manual\n", name);
            exit(1);
        }
        file_open_error(name);
    }
    if (fread(&size, sizeof(size), 1, fp) != 1)
        file_io_error(name);
    *out = data = alloc(size);
    if (!data)
        QuitGame(1);
    if (fread(data, 1, size, fp) != size)
        file_io_error(name);
    fclose(fp);
}

void read_bin_file_level_mem(const char *name, byte **out, Allocate alloc)
{
    FILE *fp;
    byte *data;
    int size;

    fp = mdk_fopen_level(name, "rb");
    if (!fp)
        file_open_error(name);
    if (fread(&size, sizeof(size), 1, fp) != 1)
        file_io_error(name);
    *out = data = alloc(size);
    if (fread(data, 1, size, fp) != size)
        file_io_error(name);
    fclose(fp);
}

void read_bin_file_levelx_mem(const char *name, const char *base, byte **out, Allocate alloc)
{
    FILE *fp;
    byte *data;
    int size;

    fp = mdk_fopen_levelx(name, base, "rb");
    if (!fp)
        file_open_error(name);
    if (fread(&size, sizeof(size), 1, fp) != 1)
        file_io_error(name);
    *out = data = alloc(size);
    if (fread(data, 1, size, fp) != size)
        file_io_error(name);
    fclose(fp);
}

void read_bin_file_levelx_mem_size(const char *name, const char *base, byte **out, Allocate alloc, int *outSize)
{
    FILE *fp;
    byte *data;
    int size;

    fp = mdk_fopen_levelx(name, base, "rb");
    if (!fp)
        file_open_error(name);
    if (fread(&size, sizeof(size), 1, fp) != 1)
        file_io_error(name);
    *out = data = alloc(size);
    if (fread(data, 1, size, fp) != size)
        file_io_error(name);
    fclose(fp);
    *outSize = size;
}
