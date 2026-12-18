{
    byte *record;
    int i, j, step;
    int hn, total, level, red, an, arenaIndex, green, k;
    short alpha;
    byte *workptr;
    arena_struct *arena;
    char path[256];
    byte palette[768];
    char name[32];
    switch (skill) {
        case 0:
        town_ticks = town_duration = last_time_left = 81000;
        break;
        case 1:
        town_ticks = town_duration = last_time_left = 54000;
        break;
        case 2:
        town_ticks = town_duration = last_time_left = 36000;
        break;
    }
    level = level_order[level_index];
    loading.active = 1;
    loading.text = "LOAD_MSG";
    sprintf(path, "MISC\\LOAD_%d.LBB", level);
    
    read_bin_lbm_cd(path, &loading.pict_width, &loading.pict_height, &loading.pict, palette);
    
    setPalette(palette);
    step = 0;
    total = 13;
    loading_update_one(step, total);
    
    sprintf(path, "%s\\LEVEL%d\\LEVEL%dS.MTI", travname, level, level);
    load_mats_levelx_mem(path, "TLEVEL.MTI", (Allocate)memblock_level);
    loading_update_one(++step, total);
    
    sprintf(path, "%s\\TRAVSPRT.BNI", travname);
    binfile_init_level(path);
    loading_update_one(++step, total);
    
    sprintf(path, "%s\\LEVEL%d\\LEVEL%d.CMI", travname, level, level);
    read_bin_file_levelx_mem_size(path, "TLEVEL.CMI", &command_table, (Allocate)memblock_level, &command_size);
    loading_update_one(++step, total);
    trav_init_sounds();
    loading_update_one(++step, total);
    
    sprintf(path, "%s\\LEVEL%d\\LEVEL%d.DTI", travname, level, level);
    read_bin_file_levelx_mem(path, "TLEVEL.DTI", &g_dti, (Allocate)memblock_level);
    loading_update_one(++step, total);
    
    sprintf(path, "%s\\LEVEL%d\\LEVEL%dO.MTO", travname, level, level);
    load_overlay_init(path, "TLEVEL.mto");
    
    loading_update_one(++step, total);
    workptr = DTI_SECTION(7);
    g_arena_palette_count = *(int *)workptr;
    g_base_palette = workptr + 4;
    g_base_palette[0] = g_base_palette[1] = g_base_palette[2] = 0;
    workptr = DTI_SECTION(4);
    an = *(int *)workptr;
    workptr += 4;
    damp_loc.pos.x = *(float *)workptr;
    workptr += 4;
    damp_loc.pos.y = *(float *)workptr;
    workptr += 4;
    damp_loc.pos.z = *(float *)workptr;
    workptr += 4;
    damp_vpn = *(float *)workptr;
    workptr += 4;
    g_sky_top_color = *(int *)workptr;
    workptr += 4;
    g_sky_bottom_color = *(int *)workptr;
    workptr += 4;
    g_sky_horizon_row = *(int *)workptr;
    workptr += 4;
    g_sky_offset = *(int *)workptr;
    workptr += 4;
    g_sky_wrap_width = *(int *)workptr;
    workptr += 4;
    g_sky_height = *(int *)workptr;
    workptr += 4;
    secondary_top = *(int *)workptr;
    workptr += 4;
    secondary_bottom = *(int *)workptr;
    workptr += 4;
    sky_size = (g_sky_wrap_width + 4) * g_sky_height;
     EXTEND_COLOUR(g_sky_top_color);
    EXTEND_COLOUR(g_sky_bottom_color);
    if (secondary_top > 0) {
        second_sky = 1;
         EXTEND_COLOUR(secondary_top);
        
        EXTEND_COLOUR(secondary_bottom);
    } else {
        second_sky = 0;
    }
    for (i = 0; i < 4; ++i) {
        red = *(int *)workptr;
        workptr += 4;
        green = *(int *)workptr;
        workptr += 4;
        k = *(int *)workptr;
        workptr += 4;
        alpha = *(int *)workptr;
        workptr += 4;
        glass_rgba_or_stream_alpha[ i][3] = alpha;
        glass_rgba_or_stream_alpha[ i][0] = k;
        glass_rgba_or_stream_alpha[ i][1] = green;
        glass_rgba_or_stream_alpha[ i][2] = red;
    }
    damp_lastloc = damp_loc.pos;
    record = DTI_SECTION(6);
    num_arenas = *(int *)record;
    record += 4;
     arena_list.g_arenas = memblock_level(num_arenas * sizeof(arena_struct));
    memset(arena_list.g_arenas, 0, num_arenas * sizeof(arena_struct));
    damp_arena = &arena_list.g_arenas[ an];
    CHUNK_Init();
    loading_update_one(++step, total);
    for (arenaIndex = 0; arenaIndex < num_arenas; ++arenaIndex) {
        arena = &arena_list.g_arenas[ arenaIndex];
        arena->chunk.next = arena->chunk.prev = (chunk *)&arena->chunk;
        arena->chunk.arena = arena;
        memcpy(arena->name, record, 8);
        record += 8;
        arena->tfvertbase = NULL;
        arena->palette = NULL;
        workptr = g_dti + *(int *)record;
        record += 4;
        arena->nhot = *(int *)workptr;
        arena->hotlist = (struct hotspot_struct *)(workptr + 4);
        arena->normalzang = *(float *)record;
        record += 4;
        if (arena->name[0] != 'c' && arena->name[0] != 'C') {
            arena->flags |= 3;
        }
    }
    loading_update_one(++step, total);
    memset(enemies, 0, sizeof(enemies));
    memset(aliens, 0, sizeof(aliens));
    for (j = 0; j < 399; ++j) {
        aliens[ j].next = &aliens[ j + 1];
    }
    free_alien = aliens;
    memset(bullets, 0, sizeof(bullets));
    
    memset(fans, 0, sizeof(fans));
    for (j = 0; j < 31; ++j) {
        fans[ j].next = &fans[ j + 2600];
    }
    free_fan = fans;
    setup_all_ob(command_table, cmdtab_get_obtab(), 80, enemies);
    
    for (i = 0; i < 80; ++i) {
        sprintf(name, "%sD", enemies[ i].ename);
        for (j = 0; j < 80; ++j) {
            if (strmatch(name, enemies[ j].ename)) {
                break;
            }
        }
        if (j != 80) {
            enemies[ i].debris = &enemies[ j];
        }
    }
    for (an = 0; an < num_arenas; ++an) {
        arena = &arena_list.g_arenas[ an];
        for (hn = 0; hn < arena->nhot; ++hn) {
    char *namptr;
    struct hotspot_struct *hot;
            hot = &arena->hotlist[hn];
            namptr = (char *)&hot->area.max;
            if (hot->type == 2) {
                for (k = 0; k < 80; ++k) {
                    if (strmatch(namptr, enemies[ k].ename)) {
                        break;
                    }
                }
                if (k == 80) {
    char msg[80];
                    sprintf(msg, "HotGen %s not found", namptr);
                    debug_error(msg);
                } else {
                    hot->id |= k << 16;
                }
            } else if (hot->type == 4) {
                for (k = 0; k < 80; ++k) {
                    if (strmatch(enemies[ k].ename, namptr)) {
                        break;
                    }
                }
                if (k == 80) {
    char msg[80];
                    sprintf(msg, "HotPick %s not found", namptr);
                    debug_error(msg);
                } else {
                    hot->id = k;
                }
            }
        }
    }
    for (an = 0; an < num_arenas; ++an) {
        arena = &arena_list.g_arenas[ an];
        arena->control.model = enemies;
        arena->control.arena = arena;
        arena->control.cmdptr = cmdtab_get_arena_control(arena->name);
    }
    fix_connect();
    loading_update_one(++step, total);
    {
        workptr = DTI_SECTION(8);
        g_sky_pixels = workptr;
    }
    loading_update_one(++step, total);
    binfile_get_raw("SNIPERS1", &scope_main);
    binfile_get_file("SNIPERS2", &scope_detail);
    binfile_get_abb("SNIPERGA", &scope_glass);
    HUD_ReadBitmaps(hud_bitmaps);
    loading_update_one(++step, total);
    read_damp_anims();
    read_pickup_anims();
    loading_update_one(++step, total);
    binfile_get_abb("BOMBTARG", &bomb_target);
    binfile_get_abb("CROSS", &crosshair);
    binfile_get_raw("H150_I", &icon_h150);
    binfile_get_raw("H150_R", &reload_h150);
    binfile_get_raw("SW_THUMP", &thump);
    binfile_get_raw("SW_DUM_M", &dummy_map);
    binfile_get_raw("SW_DUM_I", &dummy_icon);
    binfile_get_raw("SW_INTER", &intercept);
    binfile_get_raw("SW_NUKE", &nuke);
    binfile_get_raw("X_STRIKB", &strike);
    if (effects_detail) {
        binfile_get_bmsz("BHOLE", &hole_width, &hole_height, &hole_pixels, &hole_bitmap);
    } else {
        binfile_get_bmsz("BHOLE2", &hole_width, &hole_height, &hole_pixels, &hole_bitmap);
    }
    
    loading_update_one(++step, total);
    loading.active = 0;
    mem_free(loading.pict, SOURCE, 2600);
}