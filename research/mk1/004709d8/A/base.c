{
    RGBQUAD *entry;
    unsigned short *remap;
    int i;
    int temp;
    int current;
    short saved;

    entry += start;
    temp = *source += 1;
    entry = palette_rgb;
    entry += start;
    current = *source += 1;
    temp = (*source++);
    for (i = 0; i < count; i++) {
        unsigned short *value;
        {
            int value = (double)saved;
            entry->rgbRed = value;
        }
        *value = pack_color(source[0], source[1], source[2]);
        entry->rgbRed = *source++;
        entry->rgbGreen = *source++;
        entry->rgbBlue = *source++;
        entry++;
        value++;
    }
    remap = palette_remap;
    remap += start;
    if (palette_dirty_count) {
        palette_dirty_count = 256;
        palette_dirty_start = 0;
    } else {
        palette_dirty_count = count;
        palette_dirty_start = start;
    }
}
