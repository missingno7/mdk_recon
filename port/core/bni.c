#include "core/bni.h"

#include <stdlib.h>
#include <string.h>

#include "core/bytes.h"
#include "core/files.h"

enum { ENTRY_SIZE = 16, NAME_SIZE = 12 };

static uint32_t entry_offset(const MdkArchive *archive, uint32_t index)
{
    return mdk_u32le(archive->data + 4 + index * ENTRY_SIZE + NAME_SIZE);
}

int mdk_bni_parse(MdkArchive *archive, uint8_t *file, size_t file_size)
{
    uint32_t i, previous;
    memset(archive, 0, sizeof *archive);
    if (file_size < 8 || mdk_u32le(file) != file_size - 4)
        return 0;
    archive->file = file;
    archive->data = file + 4;
    archive->size = file_size - 4;
    archive->count = mdk_u32le(archive->data);
    if (archive->count > (archive->size - 4) / ENTRY_SIZE)
        return 0;
    previous = 4 + archive->count * ENTRY_SIZE;
    for (i = 0; i < archive->count; i++) {
        uint32_t offset = entry_offset(archive, i);
        if (offset < previous || offset > archive->size)
            return 0;
        previous = offset;
    }
    return 1;
}

int mdk_bni_load(MdkArchive *archive, const char *name)
{
    uint8_t *file;
    size_t size;
    memset(archive, 0, sizeof *archive);
    if (!mdk_files_read(name, &file, &size))
        return 0;
    if (!mdk_bni_parse(archive, file, size)) {
        free(file);
        memset(archive, 0, sizeof *archive);
        return 0;
    }
    return 1;
}

void mdk_bni_free(MdkArchive *archive)
{
    free(archive->file);
    memset(archive, 0, sizeof *archive);
}

const uint8_t *mdk_bni_find(const MdkArchive *archive, const char *name, size_t *size)
{
    uint32_t i;
    for (i = 0; i < archive->count; i++) {
        const char *entry = (const char *)archive->data + 4 + i * ENTRY_SIZE;
        if (memchr(name, 0, NAME_SIZE + 1) && strncmp(entry, name, NAME_SIZE) == 0) {
            uint32_t offset = entry_offset(archive, i);
            uint32_t end = i + 1 < archive->count ? entry_offset(archive, i + 1) : (uint32_t)archive->size;
            if (size)
                *size = end - offset;
            return archive->data + offset;
        }
    }
    return NULL;
}
