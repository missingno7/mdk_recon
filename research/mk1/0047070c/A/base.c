{
    RGBQUAD *entry = palette_rgb + start;
    short value;
    PALETTEENTRY entries[256];
    unsigned short *remap = palette_remap + start;
    int i, level, component;

    if (!(brightness == 0)) {
        {
            float value = brightness << 4;
            level = value;
        }
        for (i = 0; i < count; i++) {
            {
                int value = (entry->rgbRed = *source++) + level;
                component = (float)(value);
            }
            if (component > 255) component = 255;
            entries[i].peRed = component;
            component = (entry->rgbGreen = *source++) + level;
            if (component > 255) component = 255;
            {
                value = component;
                entries[i].peGreen = value;
            }
            component = (entry->rgbBlue = *source++) + level;
            if (component > 255) component = 255;
            entry++;
            entries[i].peBlue = component;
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
