{
    RGBQUAD *entry = palette_rgb + start;
    short value;
    PALETTEENTRY entries[256];
    unsigned short *remap = palette_remap + start;
    int i, level, component;

    if (!(brightness == 0)) {
        {
            float value = brightness << 4;
            component = value;
        }
        for (i = 0; i < count; i++) {
            {
                int value = (entry->rgbRed = *source++) + component;
                level = (float)(value);
            }
            if (level > 255) level = 255;
            entries[i].peRed = level;
            level = (entry->rgbGreen = *source++) + component;
            if (level > 255) level = 255;
            {
                value = level;
                entries[i].peGreen = value;
            }
            level = (entry->rgbBlue = *source++) + component;
            if (level > 255) level = 255;
            entry++;
            entries[i].peBlue = level;
            *remap++ = pack_color(entries[i].peRed, entries[i].peGreen,
                                  entries[i].peBlue);
        }
    } else {
        for (i = 0; i < count; i++) {
            *remap++ = pack_color(source[0], source[1], source[2]);
            entries[i].peRed = (int)(entry->rgbRed = *source++);
            entries[i].peGreen = entry->rgbGreen = *source++;
            entries[i].peBlue = entry->rgbBlue = *source++;
            entry++;
        }
    }
    if (direct_draw_palette)
        direct_draw_palette->lpVtbl->SetEntries(direct_draw_palette, 0, start,
                                                count, entries);
}