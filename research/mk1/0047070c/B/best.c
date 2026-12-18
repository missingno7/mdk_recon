{
    PALETTEENTRY entries[256];
    RGBQUAD *entry;
    int component, i, level;
    int value1;
    unsigned short *remap;
    int value5;
    entry = palette_rgb + start;
    remap = palette_remap; remap += start;
    if (!brightness) {
        for (component = 0; component < count; component++) {
            *remap = pack_color(source[0], source[1], source[2]);
            entries[component].peRed = entry->rgbRed = *source++;
            
            entries[component].peGreen = entry->rgbGreen = *source++;
            
            entries[component].peBlue = entry->rgbBlue = *source++;
            entry++;
            remap++;
        }
    } else {
    int j;
        value1 = brightness << 4;
        level = value1;
        for (j = 0; j < count; j++) {
            i = (entry->rgbRed = *source++) + level;
            
            if (i > 255) {
                i = 255;
            }
            entries[ j].peRed = i;
            i = (entry->rgbGreen = *source++) + level;
            
            if (i > 255) {
                i = 255;
            }
            entries[ j].peGreen = i;
            i = (entry->rgbBlue = *source++) + level;
            
            if (i > 255) {
                i = 255;
                entries[ j].peBlue = i;
            }
            *remap = pack_color(entries[ j].peBlue, (short)(entries[ i].peRed), entries[ j].peBlue);
            entry++;
            remap++;
        }
    }
    if (direct_draw_palette) {
        value5 = direct_draw_palette;
        direct_draw_palette->lpVtbl->SetEntries(value5, 0, start, count, entries);
    }
}
