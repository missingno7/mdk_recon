/* Inferred path main/stream.c from the PC function group. */
#include "stream_render.h"
#include "state.h"
#include "plane.h"
#include "control.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include "inasm.h"
#include "video.h"
/* Eight intervals of eight palette entries, followed by the black sentinel. */
RampStop colour_ramp[] = {
    { 90, 206, 222, 0 }, { 33, 123, 140, 8 }, { 8, 49, 123, 8 },
    { 132, 165, 198, 8 }, { 140, 123, 132, 8 }, { 231, 198, 214, 8 },
    { 132, 165, 198, 8 }, { 8, 49, 123, 8 }, { 90, 206, 222, 8 },
    { 0, 0, 0, 0 }
};
int stream_frame = 0;
Point3D stream_camera_up = { 0, 0, -1 };
BLIT stream_planet_blit = { 0, 0, 0, 0, 64, 64, NULL, blit_skull_row, NULL };
StreamSurface *stream_background_surface = NULL;
#include "fields.h"


typedef char StreamColourSize[(sizeof(void *) != 4 || (sizeof(StreamColour) == 4)) ? 1 : -1];

/* 00433b50 */
/* UNRESOLVED: shape */ void STREAM_init(void)
{
    /* rebase plain level_index, FIELD skill */
    int n, j;
    byte *data;
    byte lut[9];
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
    setup_one_ob(data, 1, &enemies[4]);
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
    switch (FIELD(skill)) {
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
    for (i = 1; i < 31; i++)
        STREAM_AddLayer();
    zap_framerate(&g_timing);
    light_luts = memblock_level(6 * 64 * 256);
    {
        byte templut[1024];

        for (i = 0; i < 256; i++) {
            templut[i * 4] = stream.lut[i * 3 + 2];
            templut[i * 4 + 1] = stream.lut[i * 3 + 1];
            templut[i * 4 + 2] = stream.lut[i * 3];
        }
        COL_GeneratePaletteTree(&bones_palette_tree, templut);
    }
    {
        int a;

        lut[0] = colour_ramp[0].red;
        lut[1] = colour_ramp[0].green;
        lut[2] = colour_ramp[0].blue;
        a = 0;
        i = 0;
        while (i < 64) {
            a++;
            lut[3] = colour_ramp[a].red;
            lut[4] = colour_ramp[a].green;
            lut[5] = colour_ramp[a].blue;
            if (!lut[3] && !lut[4] && !lut[5])
                break;
            n = colour_ramp[a].steps;
            for (j = 0; j < n; i++, j++) {
                lut[6] = (lut[0] * (n - j) + lut[3] * j) / n;
                lut[7] = (lut[1] * (n - j) + lut[4] * j) / n;
                lut[8] = (lut[5] * j + lut[2] * (n - j)) / n;
                STORE_STREAM_CHANNEL(0);
                STORE_STREAM_CHANNEL(1);
                STORE_STREAM_CHANNEL(2);
                glass_rgba_or_stream_alpha.stream[i].rgba[3] = 90;
                glass_rgba_or_stream_alpha.stream[i + 64].rgba[3] = 85;
                glass_rgba_or_stream_alpha.stream[i + 128].rgba[3] = 80;
                glass_rgba_or_stream_alpha.stream[i + 192].rgba[3] = 60;
                glass_rgba_or_stream_alpha.stream[i + 256].rgba[3] = 40;
                glass_rgba_or_stream_alpha.stream[i + 320].rgba[3] = 15;

                COL_GenerateTransparencyLUT(&bones_palette_tree, lut + 6, 90,
                                            light_luts + i * 256);
                COL_GenerateTransparencyLUT(&bones_palette_tree, lut + 6, 85,
                                            light_luts + (i + 64) * 256);
                COL_GenerateTransparencyLUT(&bones_palette_tree, lut + 6, 80,
                                            light_luts + (i + 128) * 256);
                COL_GenerateTransparencyLUT(&bones_palette_tree, lut + 6, 60,
                                            light_luts + (i + 192) * 256);
                COL_GenerateTransparencyLUT(&bones_palette_tree, lut + 6, 40,
                                            light_luts + (i + 256) * 256);
                COL_GenerateTransparencyLUT(&bones_palette_tree, lut + 6, 15,
                                            light_luts + (i + 320) * 256);
            }
            lut[0] = lut[3];
            lut[1] = lut[4];
            lut[2] = lut[5];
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

/* 004347b0 */
alien_data *STREAM_GetAlien(float depth, int layer)
{
    alien_data *alien;

    if (!free_alien) {
        debug_error("No Aliens available in stream!");
        GAME_STATE.quit_game = 1;
        return NULL;
    }

    alien = free_alien;
    free_alien = alien->next;
    memset(alien, 0, sizeof(*alien));
    alien->next = stream.aliens[layer & 31];
    stream.aliens[layer & 31] = alien;
    alien->flooroff = depth;
    alien->atype = layer & 31;
    STREAM_GetPosInStream(&alien->pos, depth);
    return alien;
}

/* 00434838 */
void STREAM_AddLayer(void)
{
    Plane3D *wall = NULL;
    float *matrix = stream.mats[stream.currentcreatedepth & 31];
    float turn[12];
    Point3D *ring = stream.points[stream.currentcreatedepth & 31];
    Point3D *back = stream.points[(stream.currentcreatedepth - 1) & 31];
    Point3D offset;
    float angle = 0.0f, sine, cosine;
    byte *colour = stream.colours[(stream.currentcreatedepth - 1) & 31];
    int i;

    if (stream.laststream && stream.currentcreatedepth > 186.0) {
        if (!stream.planet)
            stream.planet = STREAM_CreatePlanet(stream.currentcreatedepth - 3);
        return;
    }

    if (stream.currentcreatedepth != stream.currentviewdepth) {
        float *source = stream.mats[(stream.currentcreatedepth - 1) & 31];
        wall = stream.planes[(stream.currentcreatedepth - 1) & 31];
        make_xform_deg(stream.del, stream.dtw, stream.daz, 1, 0, 10, 0, turn);
        matmult(source, turn, matrix);
        mat_normalise3x4(matrix);
        while (stream.aliens[stream.currentcreatedepth & 31])
            STREAM_FreeAlien(stream.aliens[stream.currentcreatedepth & 31]);
        if (rand() & 3)
            STREAM_CreateLightBlob(stream.currentcreatedepth - 1, NULL, -3.0f);
    }

    for (i = 0; i < STREAM_POINTS; i++) {
        sincosd(angle, &sine, &cosine);
        angle += 22.5;
        offset.x = stream.radius * sine * ((rand() - 0x4000 + 163840.0) * (1.0 / 163840.0));
        offset.z = stream.radius * cosine * ((rand() - 0x4000 + 163840.0) * (1.0 / 163840.0));
        offset.y = 0.0f;
        transformPoint(matrix, &offset, &ring[i]);
    }

    if (wall) {
        Point3D edge, side;
        int j, shade, start, c;

        shade = (int)((1.0 - stream.colourfade) * stream.currentcolour +
                      stream.targetcolour * stream.colourfade);
        start = stream.currentcreatedepth;
        for (i = 0; i < STREAM_POINTS; i++) {
            j = (i + 1) & (STREAM_POINTS - 1);
            c = start++ & 31;
            if (c >= 16)
                c = 31 - c;
            *colour++ = (shade + c) & 63;
            c = start++ & 31;
            if (c >= 16)
                c = 31 - c;
            *colour++ = (shade + c) & 63;

            edge.x = ring[j].x - back[i].x;
            edge.y = ring[j].y - back[i].y;
            edge.z = ring[j].z - back[i].z;
            side.x = back[j].x - ring[j].x;
            side.y = back[j].y - ring[j].y;
            side.z = back[j].z - ring[j].z;
            inasm_MAT_cross(&edge, &side, (Point3D *)&wall[2 * i]);
            matvec_normalise((Point3D *)&wall[2 * i]);
            wall[2 * i].D = -DOT(wall[2 * i], back[i]);

            edge.x = ring[i].x - back[i].x;
            edge.y = ring[i].y - back[i].y;
            edge.z = ring[i].z - back[i].z;
            side.x = ring[j].x - ring[i].x;
            side.y = ring[j].y - ring[i].y;
            side.z = ring[j].z - ring[i].z;
            inasm_MAT_cross(&edge, &side, (Point3D *)&wall[2 * i + 1]);
            matvec_normalise((Point3D *)&wall[2 * i + 1]);
            wall[2 * i + 1].D = -DOT(wall[2 * i + 1], back[i]);
        }
        stream.colourfade += 0.1;
        if (stream.colourfade > 1.0) {
            stream.colourfade = 0.0f;
            stream.currentcolour = stream.targetcolour;
            stream.targetcolour = rand() & 63;
        }
    }

    stream.currentcreatedepth++;
    if (stream.laststream && stream.currentcreatedepth > 168.0) {
        TEND_TO_ZERO(stream.daz);
        TEND_TO_ZERO(stream.del);
        TEND_TO_ZERO(stream.dtw);
    } else {
        stream.daz += (rand() - 0x4000) / 16384.0;
        stream.del += (rand() - 0x4000) / 16384.0;
        stream.dtw += (rand() - 0x4000) / 16384.0;
    }
    if (fabs(stream.daz) > stream.maxdangles)
        stream.daz *= 0.8;
    if (fabs(stream.del) > stream.maxdangles)
        stream.del *= 0.8;
    if (fabs(stream.dtw) > stream.maxdangles)
        stream.dtw *= 0.8;
    stream.radius += (rand() - 0x4000) / 16384.0;
    if (stream.radius < stream.minradius)
        stream.radius = stream.minradius;
    else if (stream.radius > stream.maxradius)
        stream.radius = stream.maxradius;
    xform_set_scr(0);
}

/* 00434f64 */
alien_data *STREAM_CreateLightBlob(float depth, Point3D *offset, float speed)
{
    alien_data *alien;
    float local[12];

    alien = STREAM_GetAlien(depth, (int)depth);
    alien->model = NULL;
    if (offset) {
        alien->origin = *offset;
    } else {
        alien->origin.x = (rand() - 0x4000) / 4096.0;
        alien->origin.z = (rand() - 0x4000) / 4096.0;
    }
    alien->origin.y = (depth - (int)depth) * 10.0;
    memset(local, 0, sizeof(local));
    local[0] = local[5] = local[10] = 1.0f;
    local[3] = alien->origin.x;
    local[7] = alien->origin.y;
    local[11] = alien->origin.z;
    matmult(stream.mats[(int)depth & 31], local, alien->rmat);
    alien->scale = rand() / 8192.0 + 4.0;
    alien->cmdptr = (byte *)&stream_light;
    if (speed > 0.0) {
        alien->speed = speed + rand() / 8192.0;
    } else if (speed < 0.0) {
        alien->speed = speed - rand() / 8192.0;
    } else {
        alien->speed = 0.0f;
    }
    return alien;
}

/* 004350dc */
alien_data *STREAM_CreatePlanet(float depth)
{
    int layer = (int)depth;
    alien_data *alien = STREAM_GetAlien(depth, layer);
    float local[12];

    alien->model = NULL;
    alien->origin.x = 0.0f;
    alien->origin.z = 0.0f;
    alien->origin.y = (depth - layer) * 10.0;
    memset(local, 0, sizeof(local));
    local[0] = local[5] = local[10] = 1.0f;
    local[3] = alien->origin.x;
    local[7] = alien->origin.y;
    local[11] = alien->origin.z;
    matmult(stream.mats[layer & 31], local, alien->rmat);
    alien->scale = 36.0f;
    alien->cmdptr = stream.planetbmp;
    alien->speed = 0.0f;
    return alien;
}

/* 004351a0 */
void STREAM_FreeAlien(alien_data *alien)
{
    alien_data **link = &stream.aliens[(unsigned short)(alien->atype & 31)];

    while (*link && *link != alien)
        link = &(*link)->next;

    if (*link) {
        *link = alien->next;
        alien->next = free_alien;
        free_alien = alien;
        if (alien->model) {
            free_enemy_clone(alien->model);
            alien->model = NULL;
        }
    } else {
        debug_error("Alien not in list to be freed");
    }
}

/* 00435210 */
void STREAM_finit(void)
{
    int i;
    alien_data *alien;

    release_texture(&stream_light);
    STREAM_ReleaseBackground();
    HUD_FreeBitmaps();
    free_mats();
    binfile_finit();

    for (i = 0; i < 80; i++) {
        if (enemies[i].ename[0])
            free_enemy(&enemies[i]);
    }

    for (i = 0; i < STREAM_LAYERS; i++) {
        alien = stream.aliens[i];
        if (alien) {
            for (; alien; alien = alien->next) {
                if (alien->model) {
                    free_enemy_clone(alien->model);
                    alien->model = NULL;
                }
            }
        }
    }
    SOUND_StopDup(stream.windsound);
    memblock_reset_level();
}

/* 004352ac */
int STREAM_action(void)
{
    Point3D eye, target;
    byte palette[768];
    alien_data *next, *alien;
    int i, layer, red, component;

    stream_frame++;
    if (player.health > 0 && (stream.currentviewdepth > 177.0 || player.health == 1)) {
        if (!stream.bones && !stream.laststream) {
            stream.bones = STREAM_GetAlien(stream.kurt->flooroff, stream.kurt->atype);
            stream.bones->model = make_enemy_clone(&enemies[2]);
            memcpy(stream.bones->rmat, stream.kurt->rmat, sizeof(stream.kurt->rmat));
            stream.bones->pos = stream.kurt->pos;
            stream.bones->vpn = stream.kurt->vpn;
            stream.bones->vpnz = stream.kurt->vpnz;
            {
                alien_data *kurt = stream.kurt;
                stream.bones->tilt = kurt->tilt;
                stream.bones->scale = 1.0f;
                kurt->flags &= ~8;
            }
            alien = stream.bones;
            stream.kurt->anim = alien->anim = stream.save_anim;
            stream.kurt->iframeno = stream.bones->iframeno = -1;
            stream.kurt->frameno = stream.bones->frameno = 0.0f;
            stream.kurt->animpause = stream.bones->animpause = -2;
            stream.kurt->framespd = stream.bones->framespd = 30.0f;
            SOUND_SpotEffectOne(stream.rescue, 0);
        }
        if (stream.bones && stream.bones->iframeno > 80)
            stream.fadeout = 1;
        if (stream.laststream && stream.currentcreatedepth >= 186.0)
            stream.fadeout = 1;
    }

    if (stream.fadepalettein != 1.0 || stream.fadeout) {
        if (stream.fadeout) {
            stream.fadepalettein = stream.fadepalettein - (double)g_timing.g_frame_dt;
            if (stream.fadepalettein < 0.0) {
                stream.fadepalettein = 0.0f;
                if (stream.laststream || player.health <= 0)
                    memset(palette, 0, sizeof(palette));
                else
                    memset(palette, 255, sizeof(palette));
                write_palette(0, 256, palette);
                return 1;
            }
        } else {
            stream.fadepalettein = (double)stream.fadepalettein + g_timing.g_frame_dt;
            if (stream.fadepalettein >= 1.0) {
                stream.fadepalettein = 1.0f;
                setPalette(stream.lut);
                goto update_aliens;
            }
        }

        if (player.health <= 0) {
            if (stream.fadepalettein > 1.0) {
                red = (2.0 - stream.fadepalettein) * 255.0;
                for (i = 0; i < 768; i += 3) {
                    component = stream.lut[i] + red;
                    if (component > 255)
                        palette[i] = 255;
                    else
                        palette[i] = component;
                    palette[i + 1] = stream.lut[i + 1];
                    palette[i + 2] = stream.lut[i + 2];
                }
            } else {
                byte level = stream.fadepalettein * 256.0;

                for (i = 0; i < 768; i += 3) {
                    palette[i] = level;
                    palette[i + 1] = stream.lut[i + 1] * stream.fadepalettein;
                    palette[i + 2] = stream.lut[i + 2] * stream.fadepalettein;
                }
            }
            write_palette(0, 256, palette);
        } else if (stream.laststream) {
            for (i = 0; i < 768; i++)
                palette[i] = stream.lut[i] * stream.fadepalettein;
            write_palette(0, 256, palette);
        } else {
            for (i = 0; i < 768; i++)
                palette[i] = stream.lut[i] * stream.fadepalettein + (1.0 - stream.fadepalettein) * 255.0;
            write_palette(0, 256, palette);
        }
    }

update_aliens:
    for (layer = stream.currentviewdepth; layer < stream.currentcreatedepth; layer++) {
        for (alien = stream.aliens[layer & 31]; alien; alien = next) {
            next = alien->next;
            if (alien->stream_frame != stream_frame) {
                alien->stream_frame = stream_frame;
                if (alien == stream.kurt)
                    STREAM_HandlePlayer();
                else if (alien == stream.prof)
                    STREAM_HandleProf(alien);
                else if (alien == stream.gunter)
                    STREAM_HandleGunter(alien);
                else if (alien == stream.power150)
                    STREAM_HandlePower150(alien);
                else if (alien != stream.bones)
                    STREAM_HandleLightBlob(alien);
            }
        }
    }

    if (stream.bones)
        STREAM_HandleBones();
    STREAM_GetPosInStream(&eye, stream.kurt->flooroff - 0.75);
    STREAM_GetPosInStream(&target, stream.kurt->flooroff + 2.0);
    target.x += (stream.kurt->pos.x - target.x) * 1.375;
    target.y += (stream.kurt->pos.y - target.y) * 1.375;
    target.z += (stream.kurt->pos.z - target.z) * 1.375;
    eye.x = eye.x * 0.4 + target.x * 0.6;
    eye.y = eye.y * 0.4 + target.y * 0.6;
    eye.z = eye.z * 0.4 + target.z * 0.6;
    STREAM_CreateCamera(&eye, stream.kurt->flooroff + 2.0);
    SOUND_Process(VIEW.norm_mat[0]);

    if (FIELD(drawscreen)) {
        if (stereo_enabled) {
            save_stereo_camera();
            set_eye(-1);
            STREAM_RenderFrame();
            restore_stereo_camera();
            set_eye(1);
        }
        STREAM_RenderFrame();
        end_frame();
    }
    timer_frame();
    return 0;
}

/* 0043592c */
void STREAM_RenderFrame(void)
{
    STREAM_DrawBG();
    begin_scene();
    begin_batch(&main_batch);
    STREAM_Draw();
    end_batch(&main_batch);
    end_scene();
    HandleMessages(FIELD(drawscreen));
    draw_hud();
}

/* Each tunnel layer has three rows of four floats. */
#define STREAM_LAYER_MATRIX(layer) \
    ((float *)((byte *)&stream.mats + ((layer) & (STREAM_LAYERS - 1)) * 3 * sizeof(float[4])))

/* 0043596c */
void STREAM_HandleLightBlob(alien_data *alien)
{
    if (alien->speed != 0.0) {
        if (!STREAM_MoveAlienToLayer(alien, (int)(alien->flooroff += alien->speed * g_timing.g_frame_dt))) {
            STREAM_FreeAlien(alien);
            return;
        }
    }

    alien->origin.y = (alien->flooroff - (int)alien->flooroff) * 10.0;
    transformPoint(STREAM_LAYER_MATRIX((int)alien->flooroff), &alien->origin, &alien->pos);
    alien->origin.y = 0.0f;
    alien->rmat[3] = alien->pos.x;
    alien->rmat[7] = alien->pos.y;
    alien->rmat[11] = alien->pos.z;
}

/* 00435a34 */
void STREAM_HandleGunter(alien_data *alien)
{
    if (!STREAM_MoveAlienToLayer(alien, (int)(alien->flooroff += alien->speed * g_timing.g_frame_dt))) {
        STREAM_FreeAlien(alien);
        stream.gunter = NULL;
        return;
    }

    animate_alien(alien);
    STREAM_GetLookMatInStream(alien->rmat, alien->flooroff, alien->flooroff + 1.0);
    alien->origin.y = (alien->flooroff - (int)alien->flooroff) * 10.0;
    transformPoint(STREAM_LAYER_MATRIX((int)alien->flooroff), &alien->origin, &alien->pos);
    alien->origin.y = 0.0f;
    alien->rmat[3] = alien->pos.x;
    alien->rmat[7] = alien->pos.y;
    alien->rmat[11] = alien->pos.z;
}

/* 00435b18 */
void STREAM_HandlePower150(alien_data *alien)
{
    unsigned coord_bits;

    if (!STREAM_MoveAlienToLayer(alien, (int)(alien->flooroff += alien->speed * g_timing.g_frame_dt))) {
        STREAM_FreeAlien(alien);
        stream.power150 = NULL;
        return;
    }

    animate_alien(alien);
    STREAM_GetLookMatInStream(alien->rmat, alien->flooroff, alien->flooroff + 1.0);
    alien->origin.y = (alien->flooroff - (int)alien->flooroff) * 10.0;
    transformPoint(STREAM_LAYER_MATRIX((int)alien->flooroff), &alien->origin, &alien->pos);
    alien->origin.y = 0.0f;

    /* Preserve all 32 bits of each translation coordinate. */
    coord_bits = *(const unsigned *)&alien->pos.x;
    *(unsigned *)&alien->rmat[3] = coord_bits;
    coord_bits = *(const unsigned *)&alien->pos.y;
    *(unsigned *)&alien->rmat[7] = coord_bits;
    coord_bits = *(const unsigned *)&alien->pos.z;
    *(unsigned *)&alien->rmat[11] = coord_bits;

    if (DISTANCE(&alien->pos, &stream.kurt->pos) < 5.0f) {
        player.health = 150;
        SOUND_SpotEffectOne(stream.apple, 1);
        STREAM_FreeAlien(alien);
        stream.power150 = NULL;
    }
}

#undef STREAM_LAYER_MATRIX

/* 00435c4c */
void STREAM_HandlePlayer(void)
{
    float look[12], local[12];
    float fraction;
    int steer;

    control_stream();
    steer = 1;
    if (stream.bones || player.health <= 0)
        steer = 0;
    if (stream.kurt->speed < 6.0) {
        stream.kurt->speed += 1.0 * g_timing.g_frame_dt;
        if (stream.kurt->speed > 6.0)
            stream.kurt->speed = 6.0f;
    }

    stream.kurt->flooroff += stream.kurt->speed * g_timing.g_frame_dt;
    if (stream.currentviewdepth + 1 < stream.kurt->flooroff - 0.75) {
        STREAM_MoveAlienToLayer(stream.kurt, stream.currentviewdepth + 1);
        if (stream.bones)
            STREAM_MoveAlienToLayer(stream.bones, stream.currentviewdepth + 1);
        stream.currentviewdepth++;
        STREAM_AddLayer();
    }

    animate_alien(stream.kurt);
    STREAM_GetLookMatInStream(look, stream.kurt->flooroff, stream.kurt->flooroff + 1.0);
    if (steer) {
        stream.kurt->vel.x = stream.kurt->vel.x * 0.75 + look[1] * 0.25;
        stream.kurt->vel.y = stream.kurt->vel.y * 0.75 + look[5] * 0.25;
        stream.kurt->vel.z = stream.kurt->vel.z * 0.75 + look[9] * 0.25;
        matvec_normalise(&stream.kurt->vel);
        stream.kurt->origin.x += (stream.kurt->vel.x * look[0] + stream.kurt->vel.y * look[4] +
                           stream.kurt->vel.z * look[8]) * 100.0 * g_timing.g_frame_dt;
        stream.kurt->origin.z += (stream.kurt->vel.x * look[2] + stream.kurt->vel.y * look[6] +
                           stream.kurt->vel.z * look[10]) * 100.0 * g_timing.g_frame_dt;
    } else {
        MOVE_TOWARD(stream.kurt->origin.x, 0.0, 6.25 * g_timing.g_frame_dt);
        MOVE_TOWARD(stream.kurt->origin.z, 0.0, 6.25 * g_timing.g_frame_dt);
    }

    if (steer && control.stream_x_accel < 0) {
        stream.kurt->vpn += control.stream_x_accel * g_timing.g_frame_dt;
        if (stream.kurt->vpn < 45.0)
            stream.kurt->vpn = 45.0f;
    } else if (steer && control.stream_x_accel > 0) {
        stream.kurt->vpn += control.stream_x_accel * g_timing.g_frame_dt;
        if (stream.kurt->vpn > 135.0)
            stream.kurt->vpn = 135.0f;
    } else {
        if (stream.kurt->vpn < 90.0) {
            stream.kurt->vpn += 180.0 * g_timing.g_frame_dt;
            if (stream.kurt->vpn > 90.0)
                stream.kurt->vpn = 90.0;
        } else {
            stream.kurt->vpn -= 180.0 * g_timing.g_frame_dt;
            if (stream.kurt->vpn < 90.0)
                stream.kurt->vpn = 90.0;
        }
    }
    if (steer && control.stream_y_accel < 0) {
        stream.kurt->vpnz += control.stream_y_accel * g_timing.g_frame_dt;
        if (stream.kurt->vpnz < -45.0)
            stream.kurt->vpnz = -45.0f;
    } else if (steer && control.stream_y_accel > 0) {
        stream.kurt->vpnz += control.stream_y_accel * g_timing.g_frame_dt;
        if (stream.kurt->vpnz > 45.0)
            stream.kurt->vpnz = 45.0f;
    } else {
        if (stream.kurt->vpnz < 0.0) {
            stream.kurt->vpnz += 180.0 * g_timing.g_frame_dt;
            if (stream.kurt->vpnz > 0.0)
                stream.kurt->vpnz = 0.0;
        } else {
            stream.kurt->vpnz -= 180.0 * g_timing.g_frame_dt;
            if (stream.kurt->vpnz < 0.0)
                stream.kurt->vpnz = 0.0;
        }
    }

    if (stream.kurt->vpn != 90.0)
        stream.kurt->origin.x += cos_deg(stream.kurt->vpn) * 25.0 * g_timing.g_frame_dt;
    if (stream.kurt->vpnz != 0.0)
        stream.kurt->origin.z += sind(stream.kurt->vpnz) * 25.0 * g_timing.g_frame_dt;

    stream.kurt->lastpos = stream.kurt->pos;
    make_xform_deg_xyzs(stream.kurt->tilt, stream.kurt->vpnz, stream.kurt->vpn, stream.kurt->scale,
                       stream.kurt->origin.x, stream.kurt->origin.y, stream.kurt->origin.z, local);
    matmult(look, local, stream.kurt->rmat);
    STORE_STREAM_POSITION(stream.kurt);

    if (steer) {
        fraction = STREAM_DetectCollisions(&stream.kurt->pos, stream.kurt->flooroff);
        if (fraction >= 0.0) {
            float mod, daz, del;

            mod = 45.0 / sqrt(stream.kurt->origin.x * stream.kurt->origin.x + stream.kurt->origin.z * stream.kurt->origin.z);
            daz = stream.kurt->origin.x * mod;
            del = -stream.kurt->origin.z * mod;
            stream.kurt->vpn = 90.0 + daz;
            stream.kurt->vpnz = del;
            stream.kurt->origin.x *= 1.0 - fraction;
            stream.kurt->origin.z *= 1.0 - fraction;
            local[3] = stream.kurt->origin.x;
            local[7] = stream.kurt->origin.y;
            local[11] = stream.kurt->origin.z;
            matmult(look, local, stream.kurt->rmat);
            STORE_STREAM_POSITION(stream.kurt);
            SOUND_SpotEffectOne(stream.hitside, 0);
            SOUND_SpotEffectOne(stream.hurt[rndint(7)], 1);
            if (player.health > 0) {
                switch (config.skill) {
                case 0:
                    player.health -= 2;
                    break;
                case 1:
                    player.health -= rndint(2) + 2;
                    break;
                case 2:
                    player.health -= rndint(2) * 2 + 4;
                    break;
                }

                if (player.health <= 0) {
                    if (stream.laststream) {
                        player.health = 0;
                        stream.fadeout = 1;
                        stream.fadepalettein = 2.0f;
                    } else {
                        player.health = 1;
                    }
                }
            }
            stream.kurt->speed *= 0.9;
            if (stream.kurt->speed < 4.5)
                stream.kurt->speed = 4.5f;
        }
    }
}

/* 0043637c */
float STREAM_DetectCollisions(Point3D *pos, float depth)
{
    Point3D centre, delta;
    int basepos;
    Plane3D *wall;
    float distance;
    int i;

    basepos = (int)depth & 31;
    wall = stream.planes[basepos];
    STREAM_GetPosInStream(&centre, depth);
    delta.x = centre.x - pos->x;
    delta.y = centre.y - pos->y;
    delta.z = centre.z - pos->z;
    for (i = 0; i < STREAM_PLANES; i++) {
        if ((distance = DIST(wall[i], *pos) - 1.5) <= 0.0) {
            distance /= -DOT(wall[i], delta);
            return distance;
        }
    }
    return -1.0f;
}

/* 00436440 */
int STREAM_MoveAlienToLayer(alien_data *alien, int layer)
{
    int slot = layer & 31;
    alien_data *previous;

    if (layer < stream.currentviewdepth || layer >= stream.currentcreatedepth)
        return 0;
    if (slot != alien->atype) {
        previous = stream.aliens[alien->atype];
        if (previous == alien) {
            stream.aliens[alien->atype] = alien->next;
        } else {
            while (previous && previous->next != alien)
                previous = previous->next;
            if (!previous)
                return 0;
            previous->next = alien->next;
        }
        alien->next = stream.aliens[slot];
        stream.aliens[slot] = alien;
        alien->atype = slot;
    }
    return 1;
}

/* 004364bc */
void STREAM_HandleBones(void)
{
    stream.bones->pos = stream.kurt->pos;
    memcpy(stream.bones->rmat, stream.kurt->rmat, sizeof(stream.bones->rmat));
    animate_alien(stream.bones);
}

/* 0043650c */
void STREAM_HandleProf(alien_data *alien)
{
    float local[12], look[12];
    int layer;

    if (alien->speed != 0.0)
        alien->flooroff += alien->speed * g_timing.g_frame_dt;
    if (alien->flooroff < stream.kurt->flooroff + 5.0) {
        alien->flooroff = stream.kurt->flooroff + 5.0;
        alien->speed = stream.kurt->speed;
    }
    if (!STREAM_MoveAlienToLayer(alien, (int)alien->flooroff)) {
        STREAM_FreeAlien(alien);
        return;
    }

    animate_alien(alien);
    layer = (int)alien->flooroff & 31;
    STREAM_GetLookMatInStream(look, alien->flooroff - 4.0, alien->flooroff - 3.0);
    look[3] = stream.mats[layer][3];
    look[7] = stream.mats[layer][7];
    look[11] = stream.mats[layer][11];
    alien->origin.y = (alien->flooroff - (int)alien->flooroff) * 10.0;
    make_xform_deg(0.0f, 0.0f, alien->vpn, 1.0f, alien->origin.x,
                   alien->origin.y, alien->origin.z, local);
    matmult(look, local, alien->rmat);
    alien->origin.y = 0.0f;
    alien->pos.x = alien->rmat[3];
    alien->pos.y = alien->rmat[7];
    alien->pos.z = alien->rmat[11];
}

/* 00436668 */
void STREAM_GetPosInStream(Point3D *pos, float depth)
{
    int layer = (int)depth;
    float *first, *second;

    depth -= layer;
    first = stream.mats[layer & 31];
    second = stream.mats[(layer + 1) & 31];
    pos->x = (second[3] - first[3]) * depth + first[3];
    pos->y = (second[7] - first[7]) * depth + first[7];
    pos->z = (second[11] - first[11]) * depth + first[11];
}

/* 004366f4 */
void STREAM_GetLookMatInStream(float *mat, float depth, float target_depth)
{
    Point3D from, at, right, up, forward;

    STREAM_GetPosInStream(&from, depth);
    STREAM_GetPosInStream(&at, target_depth);
    forward.x = at.x - from.x;
    forward.y = at.y - from.y;
    forward.z = at.z - from.z;
    matvec_normalise(&forward);
    up.x = -VIEW.norm_mat[1][0];
    up.y = -VIEW.norm_mat[1][1];
    up.z = -VIEW.norm_mat[1][2];
    inasm_MAT_cross(&forward, &up, &right);
    matvec_normalise(&right);
    inasm_MAT_cross(&right, &forward, &up);

    mat[0] = right.x;
    mat[4] = right.y;
    mat[8] = right.z;
    mat[1] = forward.x;
    mat[5] = forward.y;
    mat[9] = forward.z;
    mat[2] = up.x;
    mat[6] = up.y;
    mat[10] = up.z;
    mat[3] = from.x;
    mat[7] = from.y;
    mat[11] = from.z;
}

/* 00436828 */
void STREAM_CreateCamera(Point3D *position, float depth)
{
    Point3D at, forward, right;
    double vertical_offset;

    VIEW.width = VIEW.defwidth = 2.4f;
    VIEW.size[0] = 600;
    VIEW.size[1] = 360;
    VIEW.topleft[0] = VIEW.topleft[1] = 0;
    VIEW.centre[0] = 300;
    VIEW.centre[1] = 180;

    STREAM_GetPosInStream(&at, depth);
    forward.x = at.x - position->x;
    forward.y = at.y - position->y;
    forward.z = at.z - position->z;
    matvec_normalise(&forward);
    inasm_MAT_cross(&stream_camera_up, &forward, &right);
    matvec_normalise(&right);
    inasm_MAT_cross(&forward, &right, &stream_camera_up);

    camera.scale[0] = 1.0 / (VIEW.width * 0.5f);
    camera.scale[1] = 1.0 / (VIEW.width * 360.0f * (1.0f / 600.0f) * 0.5);
    camera.scale[2] = 1.0f;
    VIEW.vrp = *position;

    VIEW.norm_mat[0][0] = right.x;
    VIEW.norm_mat[0][1] = right.y;
    VIEW.norm_mat[0][2] = right.z;
    VIEW.norm_mat[0][3] = -POINT_DOT(right, *position);
    VIEW.norm_mat[1][0] = stream_camera_up.x;
    VIEW.norm_mat[1][1] = stream_camera_up.y;
    VIEW.norm_mat[1][2] = stream_camera_up.z;
    VIEW.norm_mat[1][3] = -POINT_DOT(stream_camera_up, *position);
    VIEW.norm_mat[2][0] = forward.x;
    VIEW.norm_mat[2][1] = forward.y;
    VIEW.norm_mat[2][2] = forward.z;
    VIEW.norm_mat[2][3] = -POINT_DOT(forward, *position);

    VIEW.orth_mat[0][0] = right.x * camera.scale[0];
    VIEW.orth_mat[0][1] = right.y * camera.scale[0];
    VIEW.orth_mat[0][2] = right.z * camera.scale[0];
    VIEW.orth_mat[0][3] = -POINT_DOT(right, *position) * camera.scale[0];
    VIEW.orth_mat[1][0] = stream_camera_up.x * camera.scale[1];
    VIEW.orth_mat[1][1] = stream_camera_up.y * camera.scale[1];
    VIEW.orth_mat[1][2] = stream_camera_up.z * camera.scale[1];
    vertical_offset = -POINT_DOT(stream_camera_up, *position) * camera.scale[1];
    VIEW.orth_mat[1][3] = vertical_offset;
    VIEW.orth_mat[2][0] = forward.x;
    VIEW.orth_mat[2][1] = forward.y;
    VIEW.orth_mat[2][2] = forward.z;
    VIEW.orth_mat[2][3] = -POINT_DOT(forward, *position);
}

/* 00436b00 */
void STREAM_Draw(void)
{
    Plane3D *wall;
    Point3D2D *current;
    int near_ring;
    int shade;
    int start;
    int ring;
    Point3D origin;
    int colours[2][STREAM_POINTS];
    Point3D2D *previous;
    byte *colour;
    int depth;
    int n;
    Point3D2D *swap;
    alien_data *alien;
    int i;
    int *colour_swap;
    Point3D2D projected[2][STREAM_POINTS];
    Point3D2D clip;
    int *previous_colour;
    int *current_colour;
    BspObject objects[64];

    ring = (stream.currentcreatedepth - 1) & 31;
    near_ring = stream.currentviewdepth & 31;
    depth = stream.currentcreatedepth - 1 - stream.currentviewdepth;
    memset(objects, 0, sizeof(objects));
    previous = projected[0];
    current = projected[1];
    current_colour = colours[0];
    previous_colour = colours[1];
    n = 0;
    for (i = 0; i < STREAM_POINTS; i++) {
        project_point(VIEW.orth_mat[0], &stream.points[ring][i], &previous[i]);
        previous_colour[i] = -1349;
    }
    while (ring != near_ring) {
        start = n;
        depth--;
        if (depth > 25)
            shade = -1349;
        else if (depth > 20)
            shade = -1285;
        else if (depth > 15)
            shade = -1221;
        else if (depth > 10)
            shade = -1157;
        else if (depth > 5)
            shade = -1093;
        else
            shade = -1029;

        ring = (ring - 1) & 31;
        colour = stream.colours[ring];
        wall = stream.planes[ring];
        for (i = 0; i < STREAM_POINTS; i++) {
            project_point(VIEW.orth_mat[0], &stream.points[ring][i], &current[i]);
            current_colour[i] = shade - *colour++;
        }
        for (i = 0; i < STREAM_POINTS - 1; i++) {
            STREAM_DrawTri(&current[i], &previous[i + 1], &current[i + 1], wall++,
                           current_colour[i], previous_colour[i + 1], current_colour[i + 1]);
            STREAM_DrawTri(&current[i], &previous[i], &previous[i + 1], wall++,
                           current_colour[i], previous_colour[i], previous_colour[i + 1]);
        }
        STREAM_DrawTri(&current[STREAM_POINTS - 1], &previous[0], &current[0], wall++,
                       current_colour[STREAM_POINTS - 1], previous_colour[0], current_colour[0]);
        STREAM_DrawTri(&current[STREAM_POINTS - 1], &previous[STREAM_POINTS - 1], &previous[0], wall++,
                       current_colour[STREAM_POINTS - 1], previous_colour[STREAM_POINTS - 1], previous_colour[0]);

        for (alien = stream.aliens[ring]; alien; alien = alien->next) {
            if (alien->model) {
                objects[n].owner.alien = alien;
                objects[n].next = &objects[n + 1];
                objects[n].func = draw_alien;
                objects[n].flags = 0;
                objects[n].partflags = 0;
                matmult(VIEW.orth_mat[0], alien->rmat, alien->tform);
                n++;
            } else {
                objects[n].next = &objects[n + 1];
                objects[n].owner.alien = alien;
                if (alien == stream.planet)
                    objects[n].func = STREAM_DrawPlanet;
                else
                    objects[n].func = STREAM_DrawLight;
                objects[n].flags = 1;
                objects[n].partflags = 0;
                origin.x = alien->rmat[3];
                origin.y = alien->rmat[7];
                origin.z = alien->rmat[11];
                project_point(VIEW.orth_mat[0], &origin, &clip);
                objects[n].avgz = clip.z;
                n++;
            }
        }
        if (n != start) {
            objects[n - 1].next = NULL;
            DrawObjects(&objects[start], 0);
        }
        swap = current;
        current = previous;
        previous = swap;
        colour_swap = current_colour;
        current_colour = previous_colour;
        previous_colour = colour_swap;
    }
}

/* 00436f10 */
void STREAM_DrawLight(BspObject *object)
{
    alien_data *alien = object->owner.alien;
    Point3D origin;
    Point3D2D pos;
    struct Vertex vertex[4];
    TexUV uv[4];
    matdef **old_materials;
    matdef *light;
    int diameter, half;

    origin.x = alien->rmat[3];
    origin.y = alien->rmat[7];
    origin.z = alien->rmat[11];
    project_point(VIEW.orth_mat[0], &origin, &pos);
    if (pos.z < 0.05)
        return;

    diameter = (int)(VIEW.size[0] * alien->scale / (pos.z * VIEW.width));
    half = diameter >> 3;
    vertex[0].x = pos.sx - half;
    vertex[0].y = pos.sy - half;
    vertex[1].x = pos.sx + half;
    vertex[2].y = pos.sy + half;
    if (vertex[0].x >= 600 || vertex[1].x <= 0 || vertex[0].y >= 360 || vertex[2].y <= 0)
        return;

    vertex[0].position[2] = vertex[1].position[2] = vertex[2].position[2] = vertex[3].position[2] = pos.z;
    if (vertex[0].x < 0) {
        uv[2].u = uv[0].u = -(vertex[0].x * 256.0f / diameter);
        vertex[0].x = vertex[2].x = 0;
    } else {
        vertex[2].x = vertex[0].x;
        uv[0].u = uv[2].u = 0;
    }
    if (vertex[1].x > 600) {
        uv[3].u = uv[1].u = 64.0f - (vertex[1].x - 600.0f) * 256.0f / diameter;
        vertex[1].x = vertex[3].x = 600;
    } else {
        vertex[3].x = vertex[1].x;
        uv[3].u = uv[1].u = 64;
    }
    if (vertex[0].y < 0) {
        uv[1].v = uv[0].v = -(vertex[0].y * 256.0f / diameter);
        vertex[0].y = vertex[1].y = 0;
    } else {
        uv[0].v = uv[1].v = 0;
        vertex[1].y = vertex[0].y;
    }
    if (vertex[2].y > 360) {
        uv[3].v = uv[2].v = 64.0f - (vertex[2].y - 360.0f) * 256.0f / diameter;
        vertex[2].y = vertex[3].y = 360;
    } else {
        vertex[3].y = vertex[2].y;
        uv[3].v = uv[2].v = 64;
    }

    light = &stream_light;
    old_materials = materials.active_textures;
    materials.active_textures = &light;
    d3d_submit_triangle(0, 0, &vertex[0], &vertex[1], &vertex[2], &uv[0], &uv[1], &uv[2], 0);
    d3d_submit_triangle(0, 0, &vertex[1], &vertex[3], &vertex[2], &uv[1], &uv[3], &uv[2], 0);
    materials.active_textures = old_materials;
}

/* 004371f0 */
void STREAM_DrawPlanet(BspObject *object)
{
    alien_data *alien = object->owner.alien;
    Point3D origin;
    Point3D2D pos;

    origin.x = alien->rmat[3];
    origin.y = alien->rmat[7];
    origin.z = alien->rmat[11];
    project_point(VIEW.orth_mat[0], &origin, &pos);
    if (pos.z < 0.05)
        return;

    stream_planet_blit.x = (int)pos.sx;
    stream_planet_blit.y = (int)pos.sy;
    stream_planet_blit.image_width = stream.planetdims[0];
    stream_planet_blit.image_height = stream.planetdims[1];
    stream_planet_blit.width = (int)(VIEW.size[0] * alien->scale / (pos.z * VIEW.width));
    stream_planet_blit.height = stream_planet_blit.width;
    stream_planet_blit.image = alien->cmdptr;
    suspend_scene();
    blit_scaled_to_frame(&stream_planet_blit);
    resume_scene();
}

/* 004372c0 */
int STREAM_DrawTri(Point3D2D *a, Point3D2D *b, Point3D2D *c, Plane3D *wall,
                   int colour_a, int colour_b, int colour_c)
{
    if (VIEW.vrp.x * wall->A + VIEW.vrp.y * wall->B + VIEW.vrp.z * wall->C + wall->D < 0.0)
        return 1;
    STREAM_DrawClippedTri(a, b, c, colour_a, colour_b, colour_c);
    return 0;
}

/* Declared with the types of this file. Including d3d_execute.h makes the compiled code of STREAM_Draw vary
 * from run to run. */
void d3d_submit_colored_triangle(Point3D2D *, Point3D2D *, Point3D2D *, int,
                                 StreamColour *, StreamColour *, StreamColour *);
void d3d_submit_colored_fan(Point3D2D *, StreamColour *, int, int);

/* 0043731c */
/* Clipping of a triangle with a colour at each corner, against the near plane and then the four sides of the view. */
#define LERP(a, b, t) ((a) + (t) * ((b) - (a)))

#define BLEND_RGBA(ca, cb, dst) \
    (dst)->rgba[0] = (byte)LERP((ca)->rgba[0], (cb)->rgba[0], edge_fraction); \
    (dst)->rgba[1] = (byte)LERP((ca)->rgba[1], (cb)->rgba[1], edge_fraction); \
    (dst)->rgba[2] = (byte)LERP((ca)->rgba[2], (cb)->rgba[2], edge_fraction); \
    (dst)->rgba[3] = (byte)LERP((ca)->rgba[3], (cb)->rgba[3], edge_fraction);

#define COPY_NEAR(a, colour_a, out, colour_out) \
    if (!((a)->clipflags & CLIP_NEAR)) { \
        ++count; \
        remaining_clip |= (a)->clipflags; \
        *(out) = *(a); \
        *(colour_out) = *(colour_a); \
        ++(out); \
        ++(colour_out); \
    }

#define COPY_INSIDE(plane, a, colour_a, out, colour_out) \
    if (!((a)->clipflags & (plane))) { \
        *(out) = *(a); \
        *(colour_out) = *(colour_a); \
        remaining_clip |= (a)->clipflags; \
        ++(out); \
        ++(colour_out); \
        ++count; \
    }

/* A new near-plane vertex may still lie outside a side plane. */
#define INTERSECT_NEAR(a, b, colour_a, colour_b, out, colour_out) \
    if (((a)->clipflags ^ (b)->clipflags) & CLIP_NEAR) { \
        edge_fraction = (0.05 - (a)->z) / ((b)->z - (a)->z); \
        (out)->x = LERP((a)->x, (b)->x, edge_fraction); \
        (out)->y = LERP((a)->y, (b)->y, edge_fraction); \
        (out)->z = 0.05; \
        BLEND_RGBA(colour_a, colour_b, colour_out) \
        if ((out)->x < -(out)->z) { \
            remaining_clip |= ((out)->clipflags = CLIP_LEFT); \
        } else if ((out)->x > (out)->z) { \
            remaining_clip |= ((out)->clipflags = CLIP_RIGHT); \
        } else if ((out)->y > (out)->z) { \
            remaining_clip |= ((out)->clipflags = CLIP_TOP); \
        } else if ((out)->y < -(out)->z) { \
            remaining_clip |= ((out)->clipflags = CLIP_BOTTOM); \
        } else { \
            (out)->clipflags = 0; \
            xform_pt3D2D(out); \
        } \
        ++count; \
        ++(out); \
        ++(colour_out); \
    }

#define LEFT_FRACTION(a, b) \
    (-(a)->z - (a)->x) / (((b)->z - (a)->z) + ((b)->x - (a)->x))
#define RIGHT_FRACTION(a, b) \
    ((a)->z - (a)->x) / (((b)->x - (a)->x) - ((b)->z - (a)->z))
#define TOP_FRACTION(a, b) \
    ((a)->z - (a)->y) / (((b)->y - (a)->y) - ((b)->z - (a)->z))
#define BOTTOM_FRACTION(a, b) \
    (-(a)->z - (a)->y) / (((b)->y - (a)->y) + ((b)->z - (a)->z))

/* New vertices on an X plane still need the two Y tests. */
#define PROJECT_SIDE(out) \
    if ((out)->y > (out)->z) { \
        remaining_clip |= ((out)->clipflags = CLIP_TOP); \
    } else if ((out)->y < -(out)->z) { \
        remaining_clip |= ((out)->clipflags = CLIP_BOTTOM); \
    } else { \
        (out)->clipflags = 0; \
        xform_pt3D2D(out); \
    }

#define PROJECT_VERTICAL(out) \
    (out)->clipflags = 0; \
    xform_pt3D2D(out);

#define INTERSECT_PLANE(plane, ratio, depth, project, a, b, colour_a, colour_b, out, colour_out) \
    if (((a)->clipflags ^ (b)->clipflags) & (plane)) { \
        edge_fraction = ratio(a, b); \
        (out)->x = LERP((a)->x, (b)->x, edge_fraction); \
        (out)->y = LERP((a)->y, (b)->y, edge_fraction); \
        (out)->z = depth; \
        BLEND_RGBA(colour_a, colour_b, colour_out) \
        ++(colour_out); \
        project(out) \
        ++(out); \
        ++count; \
    }

/* Treat the closing edge separately so sequential edges can use pointer increments. */
#define CLIP_POLYGON(plane, ratio, depth, project) \
    if (remaining_clip & (plane)) { \
        first = in = points[active]; \
        out = points[other]; \
        first_colour = colour_in = colours[active]; \
        colour_out = colours[other]; \
        edges = count; \
        count = 0; \
        remaining_clip = 0; \
        while (--edges) { \
            COPY_INSIDE(plane, in, colour_in, out, colour_out) \
            INTERSECT_PLANE(plane, ratio, depth, project, in, in + 1, \
                            colour_in, colour_in + 1, out, colour_out) \
            ++in; \
            ++colour_in; \
        } \
        COPY_INSIDE(plane, in, colour_in, out, colour_out) \
        INTERSECT_PLANE(plane, ratio, depth, project, in, first, colour_in, first_colour, out, colour_out) \
        if (count < 3) \
            return; \
        other = active; \
        active ^= 1; \
    }

void STREAM_DrawClippedTri(Point3D2D *a, Point3D2D *b, Point3D2D *c,
                           int colour_a, int colour_b, int colour_c)
{
    /* Each side pass writes the other bank of points and colours. */
    StreamColour initial[3];
    Point3D2D points[2][10];
    StreamColour colours[2][10];
    float edge_fraction;
    int active, other;
    Point3D2D *out, *in, *first;
    int edges, count, remaining_clip;
    StreamColour *colour_out, *colour_in, *first_colour;
    enum { CLIP_TOP = 1, CLIP_BOTTOM = 2, CLIP_RIGHT = 4, CLIP_LEFT = 8, CLIP_NEAR = 16 };

    /* Both submission paths still need the original colour code for A. */
    colour_b = -1029 - colour_b;
    colour_c = -1029 - colour_c;
    initial[0] = glass_rgba_or_stream_alpha.stream[-1029 - colour_a];
    initial[1] = glass_rgba_or_stream_alpha.stream[colour_b];
    initial[2] = glass_rgba_or_stream_alpha.stream[colour_c];

    if (!GAME_STATE.drawscreen)
        return;
    if (a->clipflags & b->clipflags & c->clipflags)
        return;

    remaining_clip = a->clipflags | b->clipflags | c->clipflags;
    if (!remaining_clip) {
        /* Vertex reads z and the two screen coordinates from the projected record. */
        d3d_submit_colored_triangle(a, b, c, colour_a,
                                    &initial[0], &initial[1], &initial[2]);
        return;
    }

    /* The near pass reads the three inputs directly and seeds bank zero. */
    if (remaining_clip & CLIP_NEAR) {
        count = 0;
        out = points[0];
        colour_out = colours[0];
        remaining_clip = 0;

        if (!(a->clipflags & CLIP_NEAR)) {
            remaining_clip = a->clipflags;
            count = 1;
            *out = *a;
            *colour_out = initial[0];
            ++out;
            ++colour_out;
        }
        INTERSECT_NEAR(a, b, &initial[0], &initial[1], out, colour_out)
        COPY_NEAR(b, &initial[1], out, colour_out)
        INTERSECT_NEAR(b, c, &initial[1], &initial[2], out, colour_out)
        COPY_NEAR(c, &initial[2], out, colour_out)
        INTERSECT_NEAR(c, a, &initial[2], &initial[0], out, colour_out)
    } else {
        points[0][0] = *a;
        points[0][1] = *b;
        points[0][2] = *c;
        colours[0][0] = initial[0];
        colours[0][1] = initial[1];
        colours[0][2] = initial[2];
        count = 3;
    }

    active = 0;
    other = 1;
    CLIP_POLYGON(CLIP_LEFT, LEFT_FRACTION, -out->x, PROJECT_SIDE)
    CLIP_POLYGON(CLIP_RIGHT, RIGHT_FRACTION, out->x, PROJECT_SIDE)
    CLIP_POLYGON(CLIP_TOP, TOP_FRACTION, out->y, PROJECT_VERTICAL)
    CLIP_POLYGON(CLIP_BOTTOM, BOTTOM_FRACTION, -out->y, PROJECT_VERTICAL)

    if (remaining_clip)
        return;

    in = points[active];
    colour_in = colours[active];
    if (count != 3)
        d3d_submit_colored_fan(in, colour_in, colour_a, count);
    else
        d3d_submit_colored_triangle(in, in + 1, in + 2, colour_a,
                                    colour_in, colour_in + 1, colour_in + 2);
}

#undef CLIP_POLYGON
#undef INTERSECT_PLANE
#undef PROJECT_VERTICAL
#undef PROJECT_SIDE
#undef BOTTOM_FRACTION
#undef TOP_FRACTION
#undef RIGHT_FRACTION
#undef LEFT_FRACTION
#undef INTERSECT_NEAR
#undef COPY_INSIDE
#undef COPY_NEAR
#undef BLEND_RGBA
#undef LERP

/* 00438a70 */
void STREAM_CreateBackground(void)
{
    unsigned short pixels[256], *destination;
    SurfaceDesc desc;
    byte *src;
    unsigned x, y;
    long result;

    for (x = 0; x < 256; x++)
        pixels[x] = pack_color(texture_palette[x][0], texture_palette[x][1],
                                    texture_palette[x][2]);

    memset(&desc, 0, sizeof(desc));
    desc.size = sizeof(desc);
    desc.flags = 7;
    desc.width = 600;
    desc.height = 360;
    desc.caps = 0x800;
    stream_background_surface = NULL;
    result = direct_draw->vtbl->create_surface(direct_draw, &desc,
                                                      &stream_background_surface, NULL);
    if (result) {
        debug_error("Error making bg surface");
    surface_error:
        debug_error(d3d_error_string(result));
        return;
    }

    memset(&desc, 0, sizeof(desc));
    desc.size = sizeof(desc);
    result = stream_background_surface->vtbl->lock(stream_background_surface, NULL, &desc, 1, NULL);
    if (result)
        goto surface_error;
    destination = desc.pixels;
    src = stream.bg;
    for (y = 0; y < desc.height; y++) {
        for (x = 0; x < desc.width; x++)
            *destination++ = pixels[*src++];
        destination += (desc.pitch >> 1) - 600;
    }
    stream_background_surface->vtbl->unlock(stream_background_surface, desc.pixels);
}

/* 00438bcc */
void STREAM_ReleaseBackground(void)
{
    if (stream_background_surface) {
        stream_background_surface->vtbl->release(stream_background_surface);
        stream_background_surface = NULL;
    }
}

/* 00438bfc */
void STREAM_DrawBG(void)
{
    static int x = 0, y = 0;
    static float cam_lastmat[3][4] = {
        {1, 0, 0, 0}, {0, 1, 0, 0}, {0, 0, 1, 0}
    };
    float dy, dx;
    RECT dest, src;

    dy = (VIEW.norm_mat[1][2] * cam_lastmat[2][2] -
          VIEW.norm_mat[2][2] * cam_lastmat[1][2]) * 0.5;
    dx = (VIEW.norm_mat[0][0] * cam_lastmat[1][0] -
          VIEW.norm_mat[1][0] * cam_lastmat[0][0]) * 0.5;
    y += dy * 360;
    x += dx * 600;
    if (GAME_STATE.stereo)
        x -= stereo_offset;
    memcpy(cam_lastmat, VIEW.norm_mat, sizeof(cam_lastmat));

    if (x < 0)
        x = 600 - (-x % 600);
    else if (x >= 600)
        x %= 600;
    if (y < 0)
        y = 360 - (-y % 360);
    else if (y >= 360)
        y %= 360;

    if (!x) {
        dest.top = video_top;
        dest.left = video_left;
        dest.right = video_left + 600;
        dest.bottom = video_top + 360 - y;
        src.top = y;
        src.bottom = 360;
        src.left = 0;
        src.right = 600;
        STREAM_BLT();
        if (y) {
            dest.top = video_top + 360 - y;
            dest.bottom = video_top + 360;
            src.top = 0;
            src.bottom = y;
            STREAM_BLT();
        }
    } else {
        dest.top = video_top;
        dest.left = video_left;
        dest.right = video_left + 600 - x;
        dest.bottom = video_top + 360 - y;
        src.left = x;
        src.top = y;
        src.bottom = 360;
        src.right = 600;
        STREAM_BLT();
        if (y) {
            dest.top = video_top + 360 - y;
            dest.bottom = video_top + 360;
            src.bottom = y;
            src.top = 0;
            STREAM_BLT();
        }
        dest.left = video_left + 600 - x;
        dest.right = video_left + 600;
        src.left = 0;
        src.right = x;
        STREAM_BLT();
        if (y) {
            src.top = y;
            dest.top = video_top;
            dest.bottom = dest.top + 360 - src.top;
            src.bottom = 360;
            STREAM_BLT();
        }
    }
}

/* 00438f50 */
void mat_normalise3x4(float *mat)
{
    float *col;

    col = mat;
    do {
        float length = col[0] * col[0] + col[4] * col[4] + col[8] * col[8];
        length = 1.0 / sqrt(length);
        col[0] *= length;
        col[4] *= length;
        col[8] *= length;
        col++;
    } while (col != mat + 3);
}

/* 00438f9c */
void matvec_normalise(Point3D *vec)
{
    double length_squared = vec->x * vec->x + vec->y * vec->y + vec->z * vec->z;
    float inv;

    if (length_squared > 0.0)
        inv = 1.0 / sqrt(length_squared);
    else
        inv = 1.0f;

    vec->x *= inv;
    vec->y *= inv;
    vec->z *= inv;
}
