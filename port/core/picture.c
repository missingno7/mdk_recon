#include "core/picture.h"

#include "core/bytes.h"

int mdk_picture_parse(MdkPicture *picture, const uint8_t *data, size_t size)
{
    if (!data || size < 772)
        return 0;
    picture->palette = data;
    picture->width = mdk_u16le(data + 768);
    picture->height = mdk_u16le(data + 770);
    picture->pixels = data + 772;
    return picture->width && picture->height && (size_t)picture->width * picture->height <= size - 772;
}
