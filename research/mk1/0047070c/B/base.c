{
    PALETTEENTRY entries[256];
    RGBQUAD *entry;
    unsigned short *remap;
    int i, level, component;

    entry = palette_rgb;
    entry += start;
    remap = palette_remap;
    remap += start;

    if (brightness == 0) {
        for (i = 0; i < count; i++) {
            *remap = pack_color(source[0], source[1], source[2]);
            entries[i].peRed = entry->rgbRed = *source++;
            entries[i].peGreen = entry->rgbGreen = *source++;
            entries[i].peBlue = entry->rgbBlue = *source++;
            entry++;
            remap++;
        }
    } else {
        int j;

        level = brightness << 4;
        for (j = 0; j < count; j++) {
            component = (entry->rgbRed = *source++) + level;
            if (component > 255) component = 255;
            entries[j].peRed = component;
            component = (entry->rgbGreen = *source++) + level;
            if (component > 255) component = 255;
            entries[j].peGreen = component;
            component = (entry->rgbBlue = *source++) + level;
            if (component > 255) component = 255;
            entries[j].peBlue = component;
            *remap = pack_color(entries[j].peRed, entries[j].peGreen, entries[j].peBlue);
            entry++;
            remap++;
        }
    }
    if (direct_draw_palette)
        direct_draw_palette->lpVtbl->SetEntries(direct_draw_palette, 0,
            start, count, entries);
}
