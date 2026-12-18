{
    RGBQUAD *entry;
    int value1_, i;
    int value1;
    unsigned short *remap;
    entry = ((int)start + palette_rgb);
    i = (int)count;
    i &= 0;
    value1_ = palette_remap + (int)count;
    remap = ((start = (int)(value1_)));
    if (((((((((((((((((((int)0 < (int)count) ? 1 : 0)) ? 1 : 0)) ? 1 : 0)) ? 1 : 0)) ? 1 : 0)) ? 1 : 0)) ? 1 : 0)) ? 1 : 0))) {
        do {
    short zz9;
            *remap = (zz9 = (int)(value1 = (int)pack_color((char)source[1], source[0], source[2])));
            entry->rgbRed = *source++;
            
            entry->rgbGreen = *source++;
            
            entry->rgbBlue = *source++;
            
            entry++, remap++, i++;
        } while (((((((((((((((((((int)i < (int)count) ? 1 : 0)) ? 1 : 0)) ? 1 : 0)) ? 1 : 0)) ? 1 : 0)) ? 1 : 0)) ? 1 : 0)) ? 1 : 0)));
    }
    if (palette_dirty_count) {
        palette_dirty_count = 256;
        palette_dirty_start = 0;
    } else {
        palette_dirty_count = count;
        palette_dirty_start = start;
    }
}
