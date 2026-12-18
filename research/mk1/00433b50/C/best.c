{
    int n, j;
    byte *data;
    struct { byte r, g, b; } colours[3];
    int iw, ih, i;

    memblock_reset_level();
    if (stereo_enabled)
        set_stereo_distance(3);
    FlushMessageQueue();
    clearVideo();
    clear_frame_color();
    end_frame();
    clear_frame_color();
    memset(&stream, 0, sizeof(stream));
    memset(enemies, 0, sizeof(enemies));
    memset(aliens, 0, sizeof(aliens));
    for (i = 0; i < 399; i++)
        aliens[i].next = &aliens[i + 1];
    free_alien = aliens;
    if (level_index >= 4)
        stream.laststream = 1;
    else
        stream.laststream = 0;
    stream.fadepalettein = 0.0f;
    setup_material_textures(0);
    load_mats_level_mem("STREAM\\STREAM.MTI", (Allocate)memblock_level);
    binfile_init_level("STREAM\\STREAM.BNI");
    binfile_get_raw("PAL", &data);
    memcpy(stream.lut + 192, data + 192, 576);
    memcpy(stream.lut, menu_palette, 192);
    binfile_get_bmsz("BG", &iw, &ih, &i, &stream.bg);
    binfile_get_bmsz("PLANET", &stream.planetdims[0], &stream.planetdims[1],
                     &stream.planetdims[2], &stream.planetbmp);
    LOAD_STREAM_SOUND(stream.wind, "WIND", 1);
    LOAD_STREAM_SOUND(stream.hitside, "HITSIDE", 0);
    LOAD_STREAM_SOUND(stream.rescue, "RESCUE", 0);
    LOAD_STREAM_SOUND(stream.apple, "APPLE", 0);
    LOAD_STREAM_SOUND(stream.hurt[0], "HURT1", 0);
    LOAD_STREAM_SOUND(stream.hurt[1], "HURT2", 0);
    LOAD_STREAM_SOUND(stream.hurt[2], "HURT3", 0);
    LOAD_STREAM_SOUND(stream.hurt[3], "HURT4", 0);
    LOAD_STREAM_SOUND(stream.hurt[4], "HURT5", 0);
    LOAD_STREAM_SOUND(stream.hurt[5], "HURT6", 0);
    LOAD_STREAM_SOUND(stream.hurt[6], "HURT7", 0);
    SOUND_SetSphereSpace();
    binfile_get_bmsz("LIGHT", &iw, &ih, &i, &stream.lightbmp);
    HUD_ReadBitmaps(hud_bitmap_names);
    LOAD_STREAM_MODEL(enemies[1], "KURT");
    LOAD_STREAM_MODEL(enemies[2], "BONES");
    LOAD_STREAM_MODEL(enemies[3], "PROFSHIP");
    if (stream.laststream) {
        binfile_get_raw("GUNTA", &data);
        strcpy(enemies[4].ename, "GUNTA");
    } else {
        binfile_get_raw("SWH150", &data);
        strcpy(enemies[4].ename, "SWH150");
    }
    setup_one_ob((char *)data, 1, &enemies[4]);
    alloc_enemy(&enemies[4]);
    if (stream.laststream)
        binfile_get_raw("GUNTANIM", (byte **)&stream.gunt_anim);
    else
        binfile_get_raw("SWHANM", (byte **)&stream.gunt_anim);
    binfile_get_raw("BONESANIM", (byte **)&stream.save_anim);
    binfile_get_raw("KURTANIM", (byte **)&stream.fly_anim);
    binfile_get_raw("FL_HVR", (byte **)&stream.hvr_anim);
    binfile_get_raw("FL_WAVE", (byte **)&stream.wave_anim);
    set_palette(stream.lut, 3);
    setup_material_textures(3);
    STREAM_CreateBackground();
    stream_light.xsize = 64;
    stream_light.ysize = 64;
    stream_light.opts = 1;
    stream_light.bitmap = stream.lightbmp;
    stream_light.texture = NULL;
    create_texture(&stream_light);
    game_state = 5;
    switch (skill) {
    case 0:
        stream.maxdangles = 6.0 + level_index;
        stream.maxradius = 17.0 - (level_index >> 1);
        stream.minradius = 10.0 - (level_index >> 1);
        break;
    case 1:
        stream.maxdangles = 8.0 + level_index;
        stream.maxradius = 17.0 - level_index;
        stream.minradius = 10.0 - (level_index >> 1);
        break;
    case 2:
        stream.maxdangles = 10.0 + level_index;
        stream.maxradius = 13.0 - (level_index >> 1);
        stream.minradius = 10.0 - (level_index >> 1);
        break;
    }
    stream.currentviewdepth = 0;
    stream.currentcreatedepth = 0;
    stream.mats[0][0] = stream.mats[0][5] = stream.mats[0][10] = 1.0f;
    stream.radius = 10.0f;
    stream.currentcolour = rand() & 63;
    stream.targetcolour = rand() & 63;
    STREAM_AddLayer();
    for (i = 1; i < STREAM_LAYERS - 1; i++)
        STREAM_AddLayer();
    zap_framerate(&g_timing);
    light_luts = memblock_level(6 * 64 * 256);
    {
        StreamColour templut[256];

        for (i = 0; i < 256; i++) {
            templut[i].rgba[0] = stream.lut[i * 3 + 2];
            templut[i].rgba[1] = stream.lut[i * 3 + 1];
            templut[i].rgba[2] = stream.lut[i * 3];
        }
        COL_GeneratePaletteTree(&bones_palette_tree, (byte *)templut);
    }
    {
        int a;

        colours[0].r = colour_ramp[0][0];
        colours[0].g = colour_ramp[0][1];
        colours[0].b = colour_ramp[0][2];
        a = 0;
        i = 0;
        while (i < 64) {
            a++;
            colours[1].r = colour_ramp[a][0];
            colours[1].g = colour_ramp[a][1];
            colours[1].b = colour_ramp[a][2];
            if (!colours[1].r && !colours[1].g && !colours[1].b)
                break;
            n = colour_ramp[a][3];
            for (j = 0; j < n; i++, j++) {
                colours[2].r = (colours[0].r * (n - j) + colours[1].r * j) / n;
                colours[2].g = (colours[0].g * (n - j) + colours[1].g * j) / n;
                colours[2].b = (colours[1].b * j + colours[0].b * (n - j)) / n;

                glass_rgba_or_stream_alpha[i].rgba[0] =
                    glass_rgba_or_stream_alpha[i + 64].rgba[0] =
                    glass_rgba_or_stream_alpha[i + 128].rgba[0] =
                    glass_rgba_or_stream_alpha[i + 192].rgba[0] =
                    glass_rgba_or_stream_alpha[i + 256].rgba[0] =
                    glass_rgba_or_stream_alpha[i + 320].rgba[0] = colours[2].r;
                glass_rgba_or_stream_alpha[i].rgba[1] =
                    glass_rgba_or_stream_alpha[i + 64].rgba[1] =
                    glass_rgba_or_stream_alpha[i + 128].rgba[1] =
                    glass_rgba_or_stream_alpha[i + 192].rgba[1] =
                    glass_rgba_or_stream_alpha[i + 256].rgba[1] =
                    glass_rgba_or_stream_alpha[i + 320].rgba[1] = colours[2].g;
                glass_rgba_or_stream_alpha[i].rgba[2] =
                    glass_rgba_or_stream_alpha[i + 64].rgba[2] =
                    glass_rgba_or_stream_alpha[i + 128].rgba[2] =
                    glass_rgba_or_stream_alpha[i + 192].rgba[2] =
                    glass_rgba_or_stream_alpha[i + 256].rgba[2] =
                    glass_rgba_or_stream_alpha[i + 320].rgba[2] = colours[2].b;
                glass_rgba_or_stream_alpha[i].rgba[3] = 90;
                glass_rgba_or_stream_alpha[i + 64].rgba[3] = 85;
                glass_rgba_or_stream_alpha[i + 128].rgba[3] = 80;
                glass_rgba_or_stream_alpha[i + 192].rgba[3] = 60;
                glass_rgba_or_stream_alpha[i + 256].rgba[3] = 40;
                glass_rgba_or_stream_alpha[i + 320].rgba[3] = 15;

                COL_GenerateTransparencyLUT(&bones_palette_tree, (byte *)&colours[2], 90,
                                            light_luts + i * 256);
                COL_GenerateTransparencyLUT(&bones_palette_tree, (byte *)&colours[2], 85,
                                            light_luts + (i + 64) * 256);
                COL_GenerateTransparencyLUT(&bones_palette_tree, (byte *)&colours[2], 80,
                                            light_luts + (i + 128) * 256);
                COL_GenerateTransparencyLUT(&bones_palette_tree, (byte *)&colours[2], 60,
                                            light_luts + (i + 192) * 256);
                COL_GenerateTransparencyLUT(&bones_palette_tree, (byte *)&colours[2], 40,
                                            light_luts + (i + 256) * 256);
                COL_GenerateTransparencyLUT(&bones_palette_tree, (byte *)&colours[2], 15,
                                            light_luts + (i + 320) * 256);
            }
            colours[0].r = colours[1].r;
            colours[0].g = colours[1].g;
            colours[0].b = colours[1].b;
        }
    }
    VIEW.vrp.x = VIEW.vrp.y = VIEW.vrp.z = 0.0f;
    memset(VIEW.norm_mat, 0, sizeof(VIEW.norm_mat));
    VIEW.norm_mat[0][0] = VIEW.norm_mat[1][1] = VIEW.norm_mat[2][2] = 1.0f;
    xform_set_scr(0);
    stream.kurt = STREAM_GetAlien(stream.currentviewdepth + 0.75, stream.currentviewdepth);
    stream.kurt->model = make_enemy_clone(&enemies[1]);
    stream.kurt->vpn = 90.0f;
    stream.kurt->vpnz = 0.0f;
    stream.kurt->tilt = 0.0f;
    make_xform_deg_xyzs(stream.kurt->tilt, stream.kurt->vpnz, stream.kurt->vpn,
                        stream.kurt->scale, stream.kurt->origin.x, stream.kurt->origin.y,
                        stream.kurt->origin.z, stream.kurt->rmat);
    stream.kurt->scale = 1.0f;
    stream.kurt->anim = stream.fly_anim;
    stream.kurt->iframeno = -1;
    stream.kurt->frameno = -1.0f;
    stream.kurt->animpause = -1;
    stream.kurt->framespd = 30.0f;
    stream.kurt->flags |= 8;
    stream.kurt->speed = 6.0f;
    stream.kurt->vel.x = 0.0f;
    stream.kurt->vel.y = 1.0;
    stream.kurt->vel.z = 0.0f;
    if (stream.laststream) {
        stream.gunter = STREAM_GetAlien(stream.currentviewdepth + 5.0, stream.currentviewdepth + 5);
        stream.gunter->model = make_enemy_clone(&enemies[4]);
        stream.gunter->vpn = 90.0f;
        stream.gunter->vpnz = 0.0f;
        stream.gunter->tilt = 0.0f;
        make_xform_deg_xyzs(stream.gunter->tilt, stream.gunter->vpnz, stream.gunter->vpn,
                            stream.gunter->scale, stream.gunter->origin.x, stream.gunter->origin.y,
                            stream.gunter->origin.z, stream.gunter->rmat);
        stream.gunter->scale = 1.0f;
        stream.gunter->anim = stream.gunt_anim;
        stream.gunter->iframeno = -1;
        stream.gunter->frameno = -1.0f;
        stream.gunter->animpause = -1;
        stream.gunter->framespd = 30.0f;
        stream.gunter->flags |= 8;
        stream.gunter->speed = 6.0f;
        stream.gunter->vel.x = 0.0f;
        stream.gunter->vel.y = 1.0;
        stream.gunter->vel.z = 0.0f;
    } else {
        double depth = stream.currentviewdepth + 16.0f;
        stream.power150 = STREAM_GetAlien(depth, stream.currentviewdepth + 16);
        stream.power150->model = make_enemy_clone(&enemies[4]);
        stream.power150->vpn = 0.0f;
        stream.power150->vpnz = 0.0f;
        stream.power150->tilt = 0.0f;
        make_xform_deg_xyzs(stream.power150->tilt, stream.power150->vpnz, stream.power150->vpn,
                            stream.power150->scale, stream.power150->origin.x, stream.power150->origin.y,
                            stream.power150->origin.z, stream.power150->rmat);
        stream.power150->scale = 1.0f;
        stream.power150->anim = stream.gunt_anim;
        stream.power150->iframeno = -1;
        stream.power150->frameno = -1.0f;
        stream.power150->animpause = -1;
        stream.power150->framespd = 30.0f;
        stream.power150->flags |= 8;
        stream.power150->speed = 5.48f;
        stream.power150->vel.x = 0.0f;
        stream.power150->vel.y = 1.0;
        stream.power150->vel.z = 0.0f;
    }
    stream.windsound = SOUND_SpotEffectDup(stream.wind);
    end_frame();
}
