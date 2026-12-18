{
    RGBQUAD *entry = palette_rgb + start;
    unsigned short *remap = palette_remap + start;
    int i;

    for (i = 0; i < count; i++) {
        *remap = pack_color(source[0], source[1], source[2]);
        entry->rgbRed = *source++;
        entry->rgbGreen = *source++;
        entry->rgbBlue = *source++;
        entry++;
        remap++;
    }

    if (palette_dirty_count) {
        palette_dirty_count = 256;
        palette_dirty_start = 0;
    } else {
        palette_dirty_count = count;
        palette_dirty_start = start;
    }
}
