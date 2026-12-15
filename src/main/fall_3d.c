#include <stdio.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include "stats.h"
#include "stream.h"

void SOUND_SetVolume(s3d *snd, int vol);
#include "fall_3d.h"
#include "inasm.h"
typedef struct ColourTree ColourTree;
void COL_GeneratePaletteTree(ColourTree *, Colour *);
void COL_GenerateTransparencyLUT(ColourTree *, Colour *, int, byte *);
STREAMER *STREAMER_Free(STREAMER *, STREAMER *);
void free_enemy_clone(badguy *enemy);
void HUD_FreeBitmaps(void);
void explosion_textures_finit(void);
void sound_free_base1(void);
void options_init_fx(void);
void expand_video_pixels(unsigned short *, byte *, unsigned);

extern ColourTree bones_palette_tree;
extern byte *light_luts;
/* Five glass colours, 24 haze levels, then eight steps to white. */
extern Colour glass_rgba_or_stream_alpha[];
/* Haze, the two view vectors and radar_ring follow oba_names in the PC image.
 * Externs describe references while storage ownership remains open. */
extern byte haze_blend[24];
extern int stereo_offset;
#include "blit.h"








void FALL3D_Init(void);
int FALL3D_Action(void);
void FALL3D_RenderAliens(void);
alien_data *FALL3D_HandleMissile(alien_data *me);
alien_data *FALL3D_HandlePickup(alien_data *me);
alien_data *FALL3D_HandleRadar(alien_data *me);
alien_data *FALL3D_HandlePlayer(alien_data *me);
void FALL3D_RenderLandscape(void);

/* PS1 fall3d, with PC floating point fields confirmed by the x87 accesses. */
#pragma pack(1)
typedef struct fall3d {
    void *fly_anim, *hit_anim, *bones_anim;
    alien_data *kurt, *bones;
    int lastfreefall, bonessound;
    int introsize[3][3];
    byte *introgfx[3], *introlut;
    int citysize[3];
    byte *citygfx[8];
    float cityframe;
    int picksize[3];
    byte *pickgfx;
    int flaresize[4][3];
    byte *flaregfx[4], *clouds[16];
    int cloudframe, cloudcolour;
    byte *base_bang;
    float camfallspeed, time, fade, fadespeed, fadetarget;
    float radarspeed, missileaimoffset;
    int missilesperradar, missilegap, radargap;
    byte *bg, *lut, *pod;
    int lastpodline;
    byte *cloudLUTs, *flareLUTs;
    struct {
        ssam *explode[2], *radar[2], *missile[2], *pickups[3], *kurt[12];
        ssam *windloop, *citygrind, *bones;
    } sounds;
    s3d *windsound, *citygrindsound;
    int npickups, timetillnextpickup, timetillnextradar;
    int nmissiles, timetillnextmissile, introtime;
    char *poweruplist;
} FALL3D;
#pragma pack()
extern FALL3D fall;
typedef char FallSize[sizeof(fall) == 480 ? 1 : -1];

extern float invulnerable_time;
extern int stereo_enabled;
extern char *hud_bitmap_names[];
/* PC enemy slots selected by the fall model table and the clone callers. */
#define fall_radar_model enemies[2]
extern byte named_parts[];
typedef char *ModelName;
static ModelName oba_names[] = {
    "KURT", "MISSILE", "CHUTE", "BONES", "SW_BONES", "SW_GATT", "SW_HGREN",
    "SW_HBOMB", "SW_HOME", "SW_LGREN", "SW_SGREN", "SW_SHOT", "SW_H01",
    "SW_H25", "SW_H50", "SW_H100", "SW_DUMMY", "SW_H150", "SW_THUMP",
    "SW_TWIST", "SW_INTER", "SW_KEY", "EXPLODE", NULL
};
void FlushMessageQueue(void);
void STREAMER_InitStreamers(void);
void setup_material_textures(int);
void explosion_textures_init(void);
void read_pickup_anims(void);
matdef *CHUNK_FindBitmap(char *, byte **, int *);
void binfile_get_abb(char *, byte **);
void binfile_get_file(char *, byte **);
void FALL3D_SetupRadarModel(void);
void HUD_ReadBitmaps(char **names);
void sound_load_base1_level(char *name);
void zap_framerate(Timing *);
void FALL3D_GenerateLUTs(byte *);
void DRAW_SetSortType(int type);
void set_stereo_distance(int);

void FALL3D_StartWind(void)
{
    fall.windsound = SOUND_SpotEffectOne(fall.sounds.windloop, 0);
    SOUND_SetVolume(fall.windsound, 0);
}

void FALL3D_CityGrindVolume(void)
{
    double speed;
    float fr;
    int volume;

    if (!fall.citygrindsound)
        fall.citygrindsound = SOUND_SpotEffectOne(fall.sounds.citygrind, 0);

    speed = fall.time;
    if (speed < 30.0)
        fr = speed * 0.033333333333333333;
    else
        fr = 1.0f;

    volume = (int)((fr + 2.0) * 0.333333 * 32767.0);
    SOUND_SetVolume(fall.citygrindsound, volume);
}
void FALL3D_Init(void)
{
    char name[32];
    byte *data;
    int i, flags, index;

    memblock_reset_level();
    FlushMessageQueue();
    memset(&fall, 0, sizeof(fall));
    memset(enemies, 0, sizeof(enemies));
    memset(aliens, 0, sizeof(aliens));
    for (i = 0; i < 399; i++)
        aliens[i].next = &aliens[i + 1];
    free_alien = aliens;
    invulnerable_time = 0;
    if (level_index >= 4)
        fall.lastfreefall = 1;
    else
        fall.lastfreefall = 0;
    STREAMER_InitStreamers();
    setup_material_textures(0);
    sprintf(name, "FALL3D\\FALL3D_%d.MTI", level_index + 1);
    load_mats_level_mem(name, (Allocate)memblock_level);
    binfile_init_level("FALL3D\\FALL3D.BNI");
    read_pickup_anims();
    sprintf(name, "FALLP%d", level_index + 1);
    binfile_get_raw(name, &fall.lut);
    sprintf(name, "LEVEL%d", level_index + 1);
    CHUNK_FindBitmap(name, &fall.bg, fall.introsize[2]);
    sprintf(name, "POD%d", level_index + 1);
    CHUNK_FindBitmap(name, &fall.pod, fall.introsize[2]);
    fall.lastpodline = 1024;
    fall.lut[0] = fall.lut[1] = fall.lut[2] = 0;
    set_palette(fall.lut, 3);
    setup_material_textures(3);
    explosion_textures_init();
    binfile_get_raw("SPACEPAL", &fall.introlut);
    binfile_get_bmsz("SPACE", &fall.introsize[2][0], &fall.introsize[2][1],
                       &fall.introsize[2][2], &fall.introgfx[2]);
    binfile_get_bmsz("MOON", &fall.introsize[1][0], &fall.introsize[1][1],
                       &fall.introsize[1][2], &fall.introgfx[1]);
    binfile_get_bmsz("EARTH", &fall.introsize[0][0], &fall.introsize[0][1],
                       &fall.introsize[0][2], &fall.introgfx[0]);
    fall.introlut[0] = fall.introlut[1] = fall.introlut[2] = 0;
    for (i = 0; i < 8; i++) {
        sprintf(name, "L%d_C000%d", level_index + 1, i + 1);
        CHUNK_FindBitmap(name, &fall.citygfx[i], fall.citysize);
    }
    binfile_get_bmsz("PICK", &fall.picksize[0], &fall.picksize[1], &fall.picksize[2], &fall.pickgfx);
    binfile_get_bmsz("FLARE1", &fall.flaresize[0][0], &fall.flaresize[0][1],
                       &fall.flaresize[0][2], &fall.flaregfx[0]);
    binfile_get_bmsz("FLARE2", &fall.flaresize[1][0], &fall.flaresize[1][1],
                       &fall.flaresize[1][2], &fall.flaregfx[1]);
    binfile_get_bmsz("FLARE3", &fall.flaresize[2][0], &fall.flaresize[2][1],
                       &fall.flaresize[2][2], &fall.flaregfx[2]);
    binfile_get_bmsz("FLARE4", &fall.flaresize[3][0], &fall.flaresize[3][1],
                       &fall.flaresize[3][2], &fall.flaregfx[3]);
    binfile_get_abb("BANG", &fall.base_bang);
    for (i = 0; oba_names[i]; ++i) {
        binfile_get_raw(oba_names[i], &data);
        strcpy(enemies[named_parts[i] & 127].ename, oba_names[i]);
        index = named_parts[i] & 127;
        flags = named_parts[i] >> 7;
        setup_one_ob((char *)data, flags, &enemies[index]);
        alloc_enemy(&enemies[named_parts[i] & 127]);
    }
    FALL3D_SetupRadarModel();
    HUD_ReadBitmaps(hud_bitmap_names);
    sound_load_base1_level("FALL3D\\FALL3D.SNI");
    fall.sounds.windloop = SOUND_Lookup("WINDLOOP");
    fall.sounds.citygrind = SOUND_Lookup("C_GRIND");
    fall.sounds.bones = SOUND_Lookup("BONES");
    fall.sounds.explode[0] = SOUND_Lookup("EXPLODE1");
    fall.sounds.explode[1] = SOUND_Lookup("EXPLODE2");
    fall.sounds.radar[0] = SOUND_Lookup("R_START");
    fall.sounds.radar[1] = SOUND_Lookup("R_MOVE");
    fall.sounds.missile[0] = SOUND_Lookup("M_PASS");
    fall.sounds.missile[1] = SOUND_Lookup("M_LNCH");
    fall.sounds.pickups[0] = SOUND_Lookup("P_CHUTE");
    fall.sounds.pickups[1] = SOUND_Lookup("P_COLL");
    fall.sounds.pickups[2] = SOUND_Lookup("P_FALL");
    for (i = 0; i < 7; i++) {
        sprintf(name, "K_HIT%d", i + 1);
        fall.sounds.kurt[i] = SOUND_Lookup(name);
    }
    fall.sounds.kurt[7] = SOUND_Lookup("K_FINISH");
    fall.sounds.kurt[8] = SOUND_Lookup("K_COLL1");
    fall.sounds.kurt[9] = SOUND_Lookup("K_COLL2");
    fall.sounds.kurt[10] = SOUND_Lookup("K_SEEN");
    fall.windsound = fall.citygrindsound = NULL;
    binfile_get_raw("KURTANIM", (byte **)&fall.fly_anim);
    binfile_get_raw("KURT_HIT", (byte **)&fall.hit_anim);
    binfile_get_raw("BONESANM", (byte **)&fall.bones_anim);
    sprintf(name, "FALLPU_%d", level_index + 1);
    fall.poweruplist = NULL;
    binfile_get_raw(name, (byte **)&fall.poweruplist);
    if (!fall.poweruplist)
        debug_error("freefall powerup list not found");
    else
        while (fall.poweruplist[fall.npickups * 12])
            fall.npickups++;
    fall.camfallspeed = -200.0 / 3;
    fall.time = 0;
    for (i = 0; i < 16; i++) {
        sprintf(name, "ZOOM%4.4d", i);
        binfile_get_file(name, &fall.clouds[i]);
    }
    fall.cloudframe = 0;
    game_state = 2;
    zap_framerate(&g_timing);
    light_luts = memblock_level(53 * 256);
    FALL3D_GenerateLUTs(fall.introlut);
    fall.introtime = 150;
    VIEW.width = VIEW.defwidth = 2.4f;
    VIEW.size[0] = 600;
    VIEW.size[1] = 360;
    VIEW.topleft[0] = VIEW.topleft[1] = 0;
    VIEW.centre[0] = VIEW.size[0] / 2;
    VIEW.centre[1] = VIEW.size[1] / 2;
    xform_set_scr(0);
    FALL3D_StartWind();
    switch (skill) {
    case 0:
        fall.radarspeed = 2000.0 / 17 + level_index * (2000.0 / 17) * 0.1;
        fall.missileaimoffset = 7.5 - level_index;
        fall.missilesperradar = 2 + level_index / 5;
        fall.missilegap = 32 - level_index;
        fall.radargap = 63 - level_index * 3;
        break;
    case 1:
        fall.radarspeed = 2000.0 / 17 + level_index * (2000.0 / 17) * 0.2;
        fall.missileaimoffset = 6.5 - level_index;
        fall.missilesperradar = 2 + level_index / 3;
        fall.missilegap = 32 - level_index * 3;
        fall.radargap = 63 - level_index * 7;
        break;
    case 2:
        fall.radarspeed = 2000.0 / 17 + level_index * (2000.0 / 17) * 0.333333333333333333;
        fall.missileaimoffset = 5.5 - level_index;
        fall.missilesperradar = 2 + level_index / 2;
        fall.missilegap = 32 - level_index * 5;
        fall.radargap = 63 - level_index * 9;
        break;
    }
    clearVideo();
    setPalette(fall.introlut);
    if (level_index == 0)
        GenerateMessage("FALL_T1", 1, 3.0f);
    DRAW_SetSortType(0);
    if (stereo_enabled)
        set_stereo_distance(2);
}
void FALL3D_GenerateLUTs(byte *pal)
{
    int i, weight;
    Colour templut[256];

    for (i = 0; i < 256; ++i) {
        templut[i].r = pal[2];
        templut[i].g = pal[1];
        templut[i].b = pal[0];
        pal += 3;
    }
    COL_GeneratePaletteTree(&bones_palette_tree, templut);

    glass_rgba_or_stream_alpha[0].flags = 48;
    glass_rgba_or_stream_alpha[1].flags = 64;
    glass_rgba_or_stream_alpha[2].flags = 80;
    glass_rgba_or_stream_alpha[3].flags = 96;
    glass_rgba_or_stream_alpha[4].flags = 128;
    for (i = 0; i < 5; ++i) {
        glass_rgba_or_stream_alpha[i].r = glass_rgba_or_stream_alpha[i].b = 0;
        glass_rgba_or_stream_alpha[i].g = 255;
        COL_GenerateTransparencyLUT(&bones_palette_tree, &glass_rgba_or_stream_alpha[i],
                                   glass_rgba_or_stream_alpha[i].flags,
                                   light_luts + i * 256);
    }

    fall.cloudLUTs = light_luts + 4 * 256;
    templut[0].b = templut[0].g = templut[0].r = 255;
    for (i = 0; i < 24; ++i) {
        glass_rgba_or_stream_alpha[5 + i].r =
            glass_rgba_or_stream_alpha[5 + i].g =
            glass_rgba_or_stream_alpha[5 + i].b = 255;
        glass_rgba_or_stream_alpha[5 + i].flags = haze_blend[i];
        COL_GenerateTransparencyLUT(&bones_palette_tree, templut, haze_blend[i],
                                   fall.cloudLUTs + (i + 1) * 256);
    }
    for (i = 0; i < 8; ++i) {
        int red;

        weight = 8 - i;
        red = (255 * weight) >> 3;
        glass_rgba_or_stream_alpha[29 + i].r = templut[0].r = red;
        glass_rgba_or_stream_alpha[29 + i].b = templut[0].b = 255;
        glass_rgba_or_stream_alpha[29 + i].g = templut[0].g = 255;
        glass_rgba_or_stream_alpha[29 + i].flags = weight = (weight * haze_blend[20] + i * 255) >> 3;
        COL_GenerateTransparencyLUT(&bones_palette_tree, templut, weight,
                                   fall.cloudLUTs + (i + 25) * 256);
    }
}

alien_data *FALL3D_GetAlien(alien_data *parent)
{
    alien_data *me = free_alien;

    if (!me) {
        debug_error("No free aliens");
        quit_game = 1;
        return NULL;
    }

    free_alien = me->next;
    memset(me, 0, sizeof(*me));
    if (parent) {
        me->next = parent->next;
        parent->next = me;
    } else {
        me->next = NULL;
    }
    return me;
}

static alien_data *FALL3D_LoseAlien(alien_data *me)
{
    alien_data *first = fall.kurt;
    alien_data *next = me->next;

    if (me->arena) {
        STREAMER_Free((STREAMER *)me->arena, NULL);
        me->arena = NULL;
    }

    if (me == first) {
        fall.kurt = fall.kurt->next;
    } else {
        while (first->next) {
            if (me == first->next) {
                first->next = first->next->next;
                break;
            }
            first = first->next;
        }
    }

    if (me->model)
        free_enemy_clone(me->model);
    if (me->script)
        free_enemy_clone((badguy *)me->script);
    memset(me, 0, sizeof(me->next));
    me->next = free_alien;
    free_alien = me;
    return next;
}

void FALL3D_UnInit(void)
{
    int i;

    HUD_FreeBitmaps();
    explosion_textures_finit();
    free_mats();
    binfile_finit();
    for (i = 0; i < 80; ++i) {
        if (enemies[i].ename[0])
            free_enemy(&enemies[i]);
    }
    SOUND_Silence();
    SOUND_UnLoadAll();
    sound_free_base1();
    options_init_fx();
    while (fall.bones)
        fall.bones = FALL3D_LoseAlien(fall.bones);
    if (fall.kurt) {
        alien_data *next;
        do {
            next = FALL3D_LoseAlien(fall.kurt);
            fall.kurt = next;
        } while (next);
    }
    clearVideo();
    resetPalette();
    memblock_reset_level();
}

void FALL3D_FadeToBlack(float fadefrac, byte *lut)
{
    byte newlut[768];
    int i, scale;

    if (fadefrac < 0.0)
        fadefrac = 0;
    else if (fadefrac > 1.0)
        fadefrac = 1.0f;

    scale = inasm_fistp(fadefrac * 256.0f);
    for (i = 0; i < 768; ++i)
        newlut[i] = (lut[i] * scale) >> 8;
    write_palette(0, 256, newlut);
}
void FALL3D_FadeToWhite(float fadefrac, byte *lut, int incbackgrnd)
{
    int i, scale, shade;
    byte newlut[768];

    if (fadefrac < 0.0)
        fadefrac = 0;
    else if (fadefrac > 1.0)
        fadefrac = 1.0f;

    scale = inasm_fistp(fadefrac * 256.0f);
    shade = (256 - scale) * 255;
    if (incbackgrnd) {
        for (i = 0; i < 768; ++i)
            newlut[i] = (lut[i] * scale + shade) >> 8;
    } else {
        newlut[0] = lut[0];
        newlut[1] = lut[1];
        newlut[2] = lut[2];
        for (i = 3; i < 768; ++i)
            newlut[i] = (lut[i] * scale + shade) >> 8;
    }
    write_palette(0, 256, newlut);
}

void FALL3D_DrawIntroBackground(void)
{
    if (stereo) {
        if (stereo_offset < 0) {
            unsigned short *frame;
            int pitch, width, row;
            byte *src = fall.introgfx[2];
            width = 600 + stereo_offset;

            lockFrame(&frame, &pitch);
            pitch >>= 1;
            for (row = 0; row < 360; ++row) {
                expand_video_pixels(frame, src - stereo_offset, width);
                expand_video_pixels(frame + width, src, -stereo_offset);
                frame += pitch;
                src += 600;
            }
            unlockFrame();
        } else {
            unsigned short *frame;
            int pitch, row, width;
            byte *src = fall.introgfx[2], *tail;
            width = 600 - stereo_offset;

            lockFrame(&frame, &pitch);
            pitch >>= 1;
            tail = src + width;
            for (row = 0; row < 360; ++row) {
                expand_video_pixels(frame, tail, stereo_offset);
                expand_video_pixels(frame + stereo_offset, src, width);
                frame += pitch;
                tail += 600;
                src += 600;
            }
            unlockFrame();
        }
    } else {
        showBitmap(fall.introgfx[2]);
    }
}

void FALL3D_DrawIntroGlobe(float frac)
{
    BLIT blit;

    blit.y = (int)(frac * -90.0f + 270.0f);
    blit.x = 300;
    blit.image_width = fall.introsize[1][0];
    blit.image_height = fall.introsize[1][1];
    blit.width = blit.height = (int)(frac * 256.0f + 64.0f);
    blit.draw = blit_skull_row;
    blit.image = fall.introgfx[1];
    if (stereo)
        blit.x = (int)((frac * -0.1 + 0.8) * stereo_offset + 300.0);
    blit_scaled_to_frame(&blit);
}

void FALL3D_DrawIntroCity(float frac)
{
    BLIT blit;

    blit.y = (int)(488.0f - frac * 224.0f);
    blit.width = (int)(frac * 128.0f + 300.0f);
    blit.x = 300;
    blit.image_width = fall.introsize[0][0];
    blit.image_height = fall.introsize[0][1];
    blit.draw = blit_skull_row;
    blit.image = fall.introgfx[0];
    blit.height = (int)(frac * 42.0f + 100.0f);
    if (stereo)
        blit.x = (int)((frac * -0.1 + 0.6) * stereo_offset + 300.0);
    blit_scaled_to_frame(&blit);
}

/* Views of the packed free-fall fields in the shared alien record. */
#define FALL_POS(me) (*(Point3D *)(me)->motion)
#define FALL_VEL(me) (*(Point3D *)((me)->motion + 24))
#define FALL_YAW(me) (*(float *)((me)->motion + 0x3c))
#define FALL_SCALE(me) (*(float *)((me)->motion + 0x48))
#define FALL_MAT(me) ((float *)((me)->transform + 0x2c))
#define FALL_FRAME(me) (*(float *)((me)->transform + 0x5c))
#define FALL_IMAGE_FRAME(me) (*(short *)((me)->transform + 0x64))

enum FallAlienKind {
    FALL_PLAYER, FALL_MISSILE, FALL_EXPLOSION, FALL_RADAR, FALL_PICKUP, FALL_BONES
};

#define FALL_KIND(me) ((unsigned short)(me)->type)

#define FALL_KIND_FIELD(me) (*(unsigned short *)&(me)->type)
#define FALL_ACTIVE(me) (*((byte *)&(me)->type + 2))
#define FALL_COUNTDOWN(me) (*(short *)((me)->commandState + 4))
#define FALL_HISTORY(me) (*(Point3D *)((me)->commandState + 8))
#define FALL_BANK(me) (*(float *)((me)->motion + 0x44))
#define FALL_RADAR_TARGET(me) (*(TexUV *)((me)->motion + 12))
#define FALL_RADAR_DEPTH(me) (*(float *)((me)->motion + 20))

#define FALL_ANIM_FRAME(me) (*(short *)(me)->commandState)

extern Point3D fall_intro_view;
extern Point3D fall_world_up; /* Default up vector (0, 0, 1). */
void save_stereo_camera(void);
void restore_stereo_camera(void);
void set_eye(int);
void FALL3D_CreateCamera(Point3D *);
void animate_alien(alien_data *);
badguy *make_enemy_clone(badguy *enemy);
#define FALL_ANIM_RATE(me) (*(float *)((me)->transform + 0x60))

static void FALL3D_Intro(void)
{
    float introfrac, kurtfrac;
    int eye;

    introfrac = 1.0f - fall.introtime * (1.0f / 150.0f);
    fall.introtime -= g_timing.g_frame_ticks;
    if (fall.introtime > 90) {
        fall.fade = 1.0f - (fall.introtime - 90) * (1.0f / 60.0f);
        FALL3D_FadeToBlack(fall.fade, fall.introlut);
    } else if (fall.introtime < 60) {
        fall.fade = 1.0f - (60 - fall.introtime) * (1.0f / 60.0f);
        FALL3D_FadeToWhite(fall.fade, fall.introlut, 1);
    } else if (fall.fade != 1.0) {
        fall.fade = 1;
        setPalette(fall.introlut);
    }
    FALL3D_CreateCamera(&fall_intro_view);
    for (eye = 0; eye < 2; ++eye) {
        if (stereo) {
            if (!eye) {
                save_stereo_camera();
                set_eye(-1);
            } else {
                restore_stereo_camera();
                set_eye(1);
            }
        } else if (eye == 1)
            break;

        FALL3D_DrawIntroBackground();
        FALL3D_DrawIntroGlobe(introfrac);
        FALL3D_DrawIntroCity(introfrac);
        if (fall.introtime < 120) {
            if (fall.introtime <= 60)
                fall.cloudcolour = 12 << 8;
            else
                fall.cloudcolour = ((120 - fall.introtime) * 12 / 60) << 8;
            if (!eye && ++fall.cloudframe >= 16)
                fall.cloudframe = 0;
        }
        if (fall.introtime < 90) {
            if (!fall.kurt) {
                fall.kurt = FALL3D_GetAlien(NULL);
                fall.kurt->model = make_enemy_clone(&enemies[1]);
                FALL_KIND_FIELD(fall.kurt) = FALL_PLAYER;
                FALL_ACTIVE(fall.kurt) = 1;
                FALL_YAW(fall.kurt) = 90;
                fall.kurt->vpnz = -90;
                FALL_SCALE(fall.kurt) = 1;
                FALL_IMAGE_FRAME(fall.kurt) = -1;
                fall.kurt->anim = fall.fly_anim;
                FALL_FRAME(fall.kurt) = -1;
                fall.kurt->flags |= 8;
                FALL_ANIM_FRAME(fall.kurt) = -1;
                FALL_ANIM_RATE(fall.kurt) = 30;
                make_xform_deg_xyzs(FALL_BANK(fall.kurt), fall.kurt->vpnz, FALL_YAW(fall.kurt),
                                    FALL_SCALE(fall.kurt), FALL_POS(fall.kurt).x,
                                    FALL_POS(fall.kurt).y, FALL_POS(fall.kurt).z, FALL_MAT(fall.kurt));
            }
            if (!eye)
                animate_alien(fall.kurt);
            kurtfrac = (90 - fall.introtime) * (1.0f / 60.0f);
            if (kurtfrac > 1.0)
                kurtfrac = 1;
            kurtfrac = 1.0 - kurtfrac;
            kurtfrac = 1 - kurtfrac * kurtfrac;
            FALL_POS(fall.kurt).x = -30.0 + kurtfrac * 30.0;
            FALL_POS(fall.kurt).y = -10.0 + kurtfrac * 10.0;
            FALL_POS(fall.kurt).z = kurtfrac * -10.0;
            FALL_MAT(fall.kurt)[3] = FALL_POS(fall.kurt).x;
            FALL_MAT(fall.kurt)[7] = FALL_POS(fall.kurt).y;
            FALL_MAT(fall.kurt)[11] = FALL_POS(fall.kurt).z;
            FALL3D_RenderAliens();
        }
    }
    end_frame();
    SOUND_Process(&VIEW.norm_mat[0][0]);
    timer_frame();
    if (fall.introtime <= 0) {
        fall.introtime = 0;
        FALL3D_GenerateLUTs(fall.lut);
        fall.timetillnextradar = (rand() & 15) + 7;
        if (fall.npickups)
            fall.timetillnextpickup = (rand() & 31) + 31;
        fall.cloudcolour = 12 << 8;
        FALL_POS(fall.kurt).z = 5270;
        if (fall.lastfreefall) {
            fall.bones = FALL3D_GetAlien(fall.kurt);
            fall.bones->model = make_enemy_clone(&enemies[5]);
            FALL_KIND_FIELD(fall.bones) = FALL_BONES;
            FALL_ACTIVE(fall.bones) = 1;
            FALL_YAW(fall.bones) = 90;
            fall.bones->vpnz = -90;
            FALL_SCALE(fall.bones) = 1;
            FALL_IMAGE_FRAME(fall.bones) = -1;
            fall.bones->anim = fall.bones_anim;
            FALL_FRAME(fall.bones) = 0;
            fall.bones->flags |= 8;
            FALL_ANIM_FRAME(fall.bones) = -2;
            FALL_POS(fall.bones).z = 5290;
            FALL_ANIM_RATE(fall.bones) = 30;
            make_xform_deg_xyzs(FALL_BANK(fall.bones), fall.bones->vpnz, FALL_YAW(fall.bones),
                                FALL_SCALE(fall.bones), FALL_POS(fall.bones).x,
                                FALL_POS(fall.bones).y, FALL_POS(fall.bones).z, FALL_MAT(fall.bones));
        }
    }
}

void FALL3D_HandleAliens(void);
void FALL3D_RenderFrame(int);
alien_data *FALL3D_CreateMissile(void);
alien_data *FALL3D_CreatePickup(char *name);
alien_data *FALL3D_CreateRadar(void);
int FALL3D_Action(void)
{
    static Point3D campos;
    int skull, i, red;
    float step;

    SOUND_SetVolume(fall.windsound, fall.cloudcolour * 20480 / 3072);
    if (fall.introtime > 0) {
        FALL3D_Intro();
        return 0;
    }
    FALL3D_CityGrindVolume();
    fall.cityframe += g_timing.g_frame_dt_ticks * 0.5;
    while (fall.cityframe >= 8.0)
        fall.cityframe -= 8.0;
    skull = 0;
    if (fall.time < 1.0) {
        fall.fade = fall.time;
        FALL3D_FadeToWhite(fall.fade, fall.lut, 1);
        fall.fadetarget = 1;
        fall.fadespeed = 100000;
    } else if (player.health <= 0) {
        fall.fade -= g_timing.g_frame_dt;
        if (fall.fade <= 0) {
            fall.fade = 0;
            FALL3D_FadeToBlack(0, fall.lut);
            return 1;
        } else if (fall.fade < 1.0) {
            skull = 256;
            FALL3D_FadeToBlack(fall.fade, fall.lut);
        } else if (fall.fade >= 1.0) {
            skull = 256;
            for (i = 1; i < 255; ++i) {
                red = g_timing.g_frame_ticks * 5 + fall.lut[i * 3];
                if (red < 255)
                    fall.lut[i * 3] = red;
                else
                    fall.lut[i * 3] = 255;
                if (red < skull)
                    skull = red;
            }
            write_palette(0, 256, fall.lut);
        }
    } else if (fall.time > 31.0) {
        fall.fade = 1.0 - (fall.time - 31.0) * 0.5;
        FALL3D_FadeToBlack(fall.fade, fall.lut);
    } else if (fall.fade != fall.fadetarget) {
        step = fall.fadespeed * g_timing.g_frame_dt;
        if (fall.fade > fall.fadetarget) {
            fall.fade -= step;
            if (fall.fade < fall.fadetarget)
                fall.fade = fall.fadetarget;
        } else {
            fall.fade += step;
            if (fall.fade > fall.fadetarget)
                fall.fade = fall.fadetarget;
        }
        FALL3D_FadeToWhite(fall.fade, fall.lut, 0);
    } else if (fall.fadetarget == 1.0) {
        if (!(rand() & 31)) {
            fall.fadetarget = 0.9f;
            fall.fadespeed = 0.5f;
        }
    } else {
        fall.fadetarget = 1;
        fall.fadespeed = 0.5f;
    }

    if (fall.timetillnextradar && (fall.timetillnextradar -= g_timing.g_frame_ticks) <= 0) {
        FALL3D_CreateRadar();
        fall.timetillnextradar = 0;
    }
    if (fall.timetillnextpickup && (fall.timetillnextpickup -= g_timing.g_frame_ticks) <= 0) {
        --fall.npickups;
        FALL3D_CreatePickup(fall.poweruplist + 12 * fall.npickups);
        if (!fall.npickups)
            fall.timetillnextpickup = 0;
        else
            fall.timetillnextpickup = (rand() & 127) + 31;
    }
    if (fall.timetillnextmissile && (fall.timetillnextmissile -= g_timing.g_frame_ticks) <= 0) {
        FALL3D_CreateMissile();
        fall.fadetarget -= 0.2;
        if (fall.fadetarget < 0.5)
            fall.fadetarget = 0.5f;
        if (!--fall.nmissiles)
            fall.timetillnextmissile = 0;
        else
            fall.timetillnextmissile = (rand() & 31) + fall.missilegap;
    }
    fall.time += g_timing.g_frame_dt;
    FALL3D_HandleAliens();
    campos.x = FALL_POS(fall.kurt).x * 0.85;
    campos.y = FALL_POS(fall.kurt).y * 0.85;
    if (fall.time > 30.0) {
        campos.z += fall.camfallspeed * g_timing.g_frame_dt;
        fall.camfallspeed -= g_timing.g_frame_dt * (-100.0 / 3);
        if (fall.camfallspeed > 0.0)
            fall.camfallspeed = 0;
        fall.cloudcolour = inasm_fistp(fall.camfallspeed * -0.015 * 3072.0);
    } else
        campos.z = FALL_POS(fall.kurt).z + 10.0;
    FALL3D_CreateCamera(&campos);
    if (stereo) {
        save_stereo_camera();
        set_eye(-1);
        FALL3D_RenderFrame(skull);
        restore_stereo_camera();
        set_eye(1);
    }
    FALL3D_RenderFrame(skull);
    end_frame();
    SOUND_Process(&VIEW.norm_mat[0][0]);
    timer_frame();
    return fall.time > 33.0;
}

void HandleMessages(int draw);
void draw_hud(void);
void draw_pickups(void);

void FALL3D_RenderFrame(int skull)
{
    BLIT blit;
    int size;

    FALL3D_RenderLandscape();
    FALL3D_RenderAliens();
    HandleMessages(drawscreen);
    draw_hud();
    draw_pickups();
    if (skull > 0) {
        binfile_get_bmsz("SKULL", &blit.image_width, &blit.image_height, &size, &blit.image);
        blit.width = skull;
        blit.height = skull;
        blit.x = 300;
        blit.y = 180;
        blit.draw = blit_skull_row;
        blit.colour_map = 0;
        blit_scaled_to_frame(&blit);
    }
}
#pragma pack(1)
typedef struct {
    float depth;
    int kind;
    alien_data *alien;
    badguy *model;
} sorty;
#pragma pack()
int F3Dcompare(const sorty **s1, const sorty **s2)
{
    return (int)((*s1)->depth - (*s2)->depth);
}

extern float viewMatrix[12];
extern struct Batch main_batch;
extern matdef *explosion_materials[];
void STREAMER_Draw2(STREAMER *, float *);
void DRAW_objects_nosort(Object *, int, float *, unsigned long);
void FALL3D_RenderAliens(void)
{
    alien_data *me = fall.kurt;
    sorty sorts[400];
    sorty *sortptrs[400];
    int nsorts = 0, i;
    BLIT blit;
    Point3D2D projected;
    matdef **saved_materials;
    matdef *saved_frame;

    begin_scene();
    begin_batch(&main_batch);
    for (; me; me = me->next) {
        if (me->ordercmdptr) {
            sorts[nsorts].depth = FALL_POS(me).z - 0.00001;
            sorts[nsorts].kind = 1;
            sorts[nsorts].alien = me;
            sortptrs[nsorts] = &sorts[nsorts];
            ++nsorts;
        }
        if (me->arena) {
            sorts[nsorts].depth = 0;
            sorts[nsorts].kind = 4;
            sorts[nsorts].alien = me;
            sortptrs[nsorts] = &sorts[nsorts];
            ++nsorts;
        }
        if (me->cmdptr) {
            sorts[nsorts].depth = FALL_POS(me).z + 10.0;
            sorts[nsorts].kind = 5;
            sorts[nsorts].alien = me;
            sortptrs[nsorts] = &sorts[nsorts];
            ++nsorts;
        }
        if (me->death_command) {
            sorts[nsorts].depth = VIEW.vrp.z + 5.0;
            sorts[nsorts].kind = 3;
            sorts[nsorts].alien = me;
            sorts[nsorts].model = me->model;
            sortptrs[nsorts] = &sorts[nsorts];
            ++nsorts;
        }
        if (me->model) {
            sorts[nsorts].depth = FALL_POS(me).z;
            sorts[nsorts].kind = 2;
            sorts[nsorts].alien = me;
            sorts[nsorts].model = me->model;
            sortptrs[nsorts] = &sorts[nsorts];
            ++nsorts;
        }
        if (me->script) {
            sorts[nsorts].depth = FALL_POS(me).z + 2.0;
            sorts[nsorts].kind = 2;
            sorts[nsorts].alien = me;
            sorts[nsorts].model = (badguy *)me->script;
            sortptrs[nsorts] = &sorts[nsorts];
            ++nsorts;
        }
    }

    qsort(sortptrs, nsorts, sizeof(*sortptrs),
          (int (*)(const void *, const void *))F3Dcompare);
    for (i = 0; i < nsorts; ++i) {
        sorty *it = sortptrs[i];
        me = it->alien;
        project_point(viewMatrix, &FALL_POS(me), &projected);
        switch (it->kind) {
        case 1:
            if (projected.z > 0.0) {
                blit.x = inasm_fistp(projected.sx);
                blit.y = inasm_fistp(projected.sy);
                blit.width = blit.height = (int)((VIEW.size[0] * 32.0) / (projected.z * VIEW.width));
                blit.image_width = fall.picksize[0];
                blit.image_height = fall.picksize[1];
                blit.image = me->ordercmdptr;
                blit.draw = blit_skull_row;
                blit_scaled_to_frame(&blit);
            }
            break;
        case 2:
            matmult(viewMatrix, FALL_MAT(me), (float *)&me->saveId);
            saved_materials = materials.active_textures;
            materials.active_textures = it->model->matlkup;
            DRAW_objects(it->model->objlist, it->model->numobjs,
                             (float *)&me->saveId, me->objhideflags);
            materials.active_textures = saved_materials;
            break;
        case 3:
            matmult(viewMatrix, FALL_MAT(me), (float *)&me->saveId);
            saved_frame = it->model->matlkup[0];
            if (FALL_IMAGE_FRAME(me) < 0)
                FALL_IMAGE_FRAME(me) = 0;
            it->model->matlkup[0] = explosion_materials[FALL_IMAGE_FRAME(me)];
            saved_materials = materials.active_textures;
            materials.active_textures = it->model->matlkup;
            DRAW_objects_nosort(it->model->objlist, it->model->numobjs, (float *)&me->saveId, 0);
            materials.active_textures = saved_materials;
            it->model->matlkup[0] = saved_frame;
            break;
        case 4:
            STREAMER_Draw2((STREAMER *)me->arena, viewMatrix);
            break;
        case 5:
            break;
        }
    }
    end_batch(&main_batch);
    end_scene();
}

alien_data *FALL3D_HandleExplosion(alien_data *me);
alien_data *FALL3D_HandleBones(alien_data *me);

void FALL3D_HandleAliens(void)
{
    alien_data *me = fall.kurt;

    while (me) {
        switch (FALL_KIND(me)) {
        case FALL_PLAYER:
            me = FALL3D_HandlePlayer(me);
            break;
        case FALL_BONES:
            me = FALL3D_HandleBones(me);
            break;
        case FALL_MISSILE:
            me = FALL3D_HandleMissile(me);
            break;
        case FALL_EXPLOSION:
            me = FALL3D_HandleExplosion(me);
            break;
        case FALL_PICKUP:
            me = FALL3D_HandlePickup(me);
            break;
        case FALL_RADAR:
            me = FALL3D_HandleRadar(me);
            break;
        default:
            me = me->next;
            break;
        }
    }
}

void los2mat(float *, Point3D *, Point3D *);
void STREAMER_Update(STREAMER *);
int hit_vec_bbox_2(Point3D *, Point3D *, BoundBox *, Point3D *, int);
#define FALL_PREVIOUS_POS(me) (*(Point3D *)(me)->collision)
#define FALL_HITBOX(me) (*(BoundBox *)((me)->collision + 24))
#define FALL_TRAIL_LENGTH(me) (*(int *)&(me)->cmdptr)

alien_data *FALL3D_HandleMissile(alien_data *me)
{
    Point3D v;
    float length;

    FALL_PREVIOUS_POS(me) = FALL_POS(me);
    FALL_POS(me).x += FALL_VEL(me).x * g_timing.g_frame_dt;
    FALL_POS(me).y += FALL_VEL(me).y * g_timing.g_frame_dt;
    FALL_POS(me).z += FALL_VEL(me).z * g_timing.g_frame_dt;
    if (FALL_POS(me).z < FALL_POS(fall.kurt).z * 0.75)
        FALL_POS(me).z += FALL_VEL(me).z * 3.0f * g_timing.g_frame_dt;
    FALL_MAT(me)[3] = FALL_POS(me).x;
    FALL_MAT(me)[7] = FALL_POS(me).y;
    FALL_MAT(me)[11] = FALL_POS(me).z;
    if (fall.time < 30.0 &&
        hit_vec_bbox_2(&FALL_PREVIOUS_POS(me), &FALL_POS(me), &FALL_HITBOX(fall.kurt), &v, 0)) {
        FALL_POS(me) = v;
        FALL_ANIM_FRAME(fall.kurt) = -1;
        FALL_FRAME(fall.kurt) = -1;
        FALL_IMAGE_FRAME(fall.kurt) = -1;
        fall.kurt->anim = fall.hit_anim;
        fall.kurt->flags &= ~8;
        if (player.health > 0) {
            if (skill == 0)
                player.health -= 4;
            else {
                player.health -= 4 + rndint(8);
                if (skill == 2)
                    player.health -= 4 + rndint(8);
            }
            fall.fade = 3;
            if (player.health < 0) {
                player.health = 0;
                fall.kurt->flags |= 8;
            }
        }
        SOUND_SpotEffectOne(fall.sounds.explode[rand() & 1], 1);
        SOUND_SpotEffectOne(fall.sounds.kurt[rndint(7)], 0);
        FALL_KIND_FIELD(me) = FALL_EXPLOSION;
        FALL_ACTIVE(me) = 1;
        free_enemy_clone(me->model);
        me->model = make_enemy_clone(&enemies[24]);
        FALL_POS(me) = FALL_POS(fall.kurt);
        FALL_YAW(me) = rand() * 360.0 / 32768.0;
        me->vpnz = 90;
        FALL_SCALE(me) = 1;
        me->anim = NULL;
        FALL_IMAGE_FRAME(me) = -1;
        FALL_FRAME(me) = -1;
        make_xform_deg_xyzs(0, me->vpnz, FALL_YAW(me), FALL_SCALE(me),
                            FALL_POS(me).x, FALL_POS(me).y, FALL_POS(me).z, FALL_MAT(me));
        me->death_command = (void *)1;
        return FALL3D_HandleExplosion(me);
    }
    v.x = FALL_MAT(me)[2];
    v.y = FALL_MAT(me)[6];
    v.z = FALL_MAT(me)[10];
    los2mat(FALL_MAT(me), &FALL_VEL(me), &v);
    if (me->arena)
        STREAMER_Update((STREAMER *)me->arena);

    if (FALL_COUNTDOWN(me) < 0) {
        FALL_COUNTDOWN(me) -= g_timing.g_frame_ticks;
        if (FALL_COUNTDOWN(me) < -60)
            return FALL3D_LoseAlien(me);
    } else if (FALL_COUNTDOWN(me) == 0) {
        if (FALL_TRAIL_LENGTH(me))
            --FALL_TRAIL_LENGTH(me);
        v.z = FALL_POS(fall.kurt).z - FALL_POS(me).z;
        if (v.z <= -5.0) {
            SOUND_SpotEffectDup(fall.sounds.missile[0]);
            FALL_COUNTDOWN(me) = -1;
        } else {
            v.z *= 0.0044444444444444444; /* 1 / 225 */
            if (v.z < 10.0)
                FALL_HISTORY(me).z = v.z * (-200.0 / 3);
            else
                FALL_HISTORY(me).z = -2000.0 / 3;
            v.x = FALL_POS(fall.kurt).x + FALL_HISTORY(me).x - FALL_POS(me).x;
            v.y = FALL_POS(fall.kurt).y + FALL_HISTORY(me).y - FALL_POS(me).y;
            v.z = FALL_POS(fall.kurt).z + FALL_HISTORY(me).z - FALL_POS(me).z;
            length = v.x * v.x + v.y * v.y + v.z * v.z;
            if (length != 0.0) {
                length = 250.0 / sqrt(length);
                v.x *= length;
                v.y *= length;
                v.z *= length;
                FALL_VEL(me).x = FALL_VEL(me).x * 0.8 + v.x * 0.2;
                FALL_VEL(me).y = FALL_VEL(me).y * 0.8 + v.y * 0.2;
                FALL_VEL(me).z = FALL_VEL(me).z * 0.8 + v.z * 0.2;
            }
        }
    } else {
        if (FALL_TRAIL_LENGTH(me) != 8)
            ++FALL_TRAIL_LENGTH(me);
        if ((FALL_COUNTDOWN(me) -= g_timing.g_frame_ticks) <= 0)
            FALL_COUNTDOWN(me) = 0;
    }
    return me->next;
}

void los2mat(float *mat, Point3D *los, Point3D *vup)
{
    Point3D r3, r1, r2;
    float sq, inv;

    if (!vup)
        vup = &fall_world_up;
    r2 = *los;
    r3 = *vup;

    inasm_MAT_cross(&r2, &r3, &r1);

    sq = r1.x * r1.x + r1.y * r1.y + r1.z * r1.z;
    if (sq != 1.0 && sq > 0) {
        inv = 1.0f / sqrt(sq);
        r1.x *= inv;
        r1.y *= inv;
        r1.z *= inv;
    }

    sq = r2.x * r2.x + r2.y * r2.y + r2.z * r2.z;
    if (sq != 1.0 && sq > 0) {
        inv = 1.0f / sqrt(sq);
        r2.x *= inv;
        r2.y *= inv;
        r2.z *= inv;
    }

    inasm_MAT_cross(&r1, &r2, &r3);

    mat[0] = r1.x;
    mat[4] = r1.y;
    mat[8] = r1.z;
    mat[1] = r2.x;
    mat[5] = r2.y;
    mat[9] = r2.z;
    mat[2] = r3.x;
    mat[6] = r3.y;
    mat[10] = r3.z;
}

STREAMER *STREAMER_GetStreamer(STREAMER *);
void STREAMER_Init(STREAMER *, alien_data *, int);
void STREAMER_AddSection(STREAMER *, char *, int);

alien_data *FALL3D_CreateMissile(void)
{
    alien_data *me = FALL3D_GetAlien(fall.kurt);
    float ang;

    me->model = make_enemy_clone(&enemies[3]);
    FALL_KIND_FIELD(me) = FALL_MISSILE;
    FALL_ACTIVE(me) = 1;
    FALL_SCALE(me) = 1.0f;
    ang = rand() * 360.0 / 32768.0;
    FALL_VEL(me).x = sin(ang) * 250.0;
    FALL_VEL(me).y = cos(ang) * 250.0;
    FALL_VEL(me).z = 250.0f;
    FALL_COUNTDOWN(me) = 60;
    memset(FALL_MAT(me), 0, 12 * sizeof(float));
    FALL_MAT(me)[0] = FALL_MAT(me)[5] = FALL_MAT(me)[10] = 1.0f;

    FALL_HISTORY(me).x = (rand() - 0x4000) * fall.missileaimoffset / 16384.0;
    FALL_HISTORY(me).y = (rand() - 0x4000) * fall.missileaimoffset / 16384.0;
    FALL_HISTORY(me).z = 0;
    me->arena = (arena_struct *)STREAMER_GetStreamer(NULL);
    if (me->arena) {
        STREAMER_Init((STREAMER *)me->arena, me, 32);
        STREAMER_AddSection((STREAMER *)me->arena, NULL, 0);
    }
    SOUND_SpotEffectDup(fall.sounds.missile[1]);
    me->cmdptr = NULL;
    return me;
}

alien_data *FALL3D_HandleExplosion(alien_data *me)
{
    int frames;
    Point3D *kurt = &FALL_POS(fall.kurt);

    FALL_POS(me).z = kurt->z;
    FALL_FRAME(me) += g_timing.g_frame_dt_ticks;
    frames = me->model->matlkup[0]->opts >> 16;
    if (FALL_FRAME(me) >= frames)
        return FALL3D_LoseAlien(me);
    FALL_IMAGE_FRAME(me) = (int)FALL_FRAME(me);
    FALL_SCALE(me) = FALL_IMAGE_FRAME(me) * 2.0 / frames;
    make_xform_deg_xyzs(0, me->vpnz, FALL_YAW(me), FALL_SCALE(me),
                        FALL_POS(me).x, FALL_POS(me).y, FALL_POS(me).z, FALL_MAT(me));
    return me->next;
}

void make_xform_deg_xz(float angx, float angz, float tx, float ty, float tz, float *mat);
void GiveDampPowerupS(char *ptype);

alien_data *FALL3D_HandlePickup(alien_data *me)
{
    Point3D tpos;

    FALL_PREVIOUS_POS(me) = FALL_POS(me);
    FALL_POS(me).x += FALL_VEL(me).x * g_timing.g_frame_dt;
    FALL_POS(me).y += FALL_VEL(me).y * g_timing.g_frame_dt;
    FALL_POS(me).z += FALL_VEL(me).z * g_timing.g_frame_dt;
    if (me->script)
        FALL_YAW(me) += g_timing.g_frame_dt * 30.0;
    make_xform_deg_xz(0, FALL_YAW(me), FALL_POS(me).x, FALL_POS(me).y,
                      FALL_POS(me).z, FALL_MAT(me));

    FALL_COUNTDOWN(me) -= g_timing.g_frame_ticks;
    if (FALL_COUNTDOWN(me) <= 0) {
        FALL_COUNTDOWN(me) = 0;
        if (!me->script) {
            me->script = make_enemy_clone(&enemies[4]);
            SOUND_SpotEffectDup(fall.sounds.pickups[0]);
        }
        if (FALL_VEL(me).z < -50.0) {
            FALL_VEL(me).z += g_timing.g_frame_dt * (200.0 / 3.0);
            if (FALL_VEL(me).z > -50.0)
                FALL_VEL(me).z = -50.0f;
        }
        if (FALL_POS(me).z > VIEW.vrp.z)
            return FALL3D_LoseAlien(me);
        if (hit_vec_bbox_2(&FALL_PREVIOUS_POS(me), &FALL_POS(me), &FALL_HITBOX(fall.kurt), &tpos, 0)) {
            SOUND_SpotEffectDup(fall.sounds.pickups[1]);
            SOUND_SpotEffectOne(fall.sounds.kurt[8 + rndint(2)], 0);
            GiveDampPowerupS(me->context);
            return FALL3D_LoseAlien(me);
        }
    }
    return me->next;
}

int find_named_enemy(char *name);

alien_data *FALL3D_CreatePickup(char *name)
{
    alien_data *me = FALL3D_GetAlien(fall.kurt);
    int index = find_named_enemy(name);

    if (index <= 1) {
        debug_error("Cannot find pickup model in fall3d");
        index = 1;
    }
    me->model = make_enemy_clone(&enemies[index]);
    FALL_KIND_FIELD(me) = FALL_PICKUP;
    FALL_ACTIVE(me) = 1;
    FALL_SCALE(me) = 1.0f;
    FALL_VEL(me).x = 0;
    FALL_VEL(me).y = 0;
    FALL_VEL(me).z = -400.0f / 3.0f;
    FALL_POS(me).x = (rand() - 0x4000) * (1000.0 / 17.0) * 0.95 / 16384.0;
    FALL_POS(me).y = (rand() - 0x4000) * (600.0 / 17.0) * 0.95 / 16384.0;
    FALL_POS(me).z = FALL_POS(fall.kurt).z + 15.0;
    memset(FALL_MAT(me), 0, 12 * sizeof(float));
    FALL_MAT(me)[0] = FALL_MAT(me)[5] = FALL_MAT(me)[10] = 1.0f;
    FALL_COUNTDOWN(me) = (rand() & 63) + 30;
    me->context = name;
    SOUND_SpotEffectDup(fall.sounds.pickups[2]);
    return me;
}

void FALL3D_GetRadarTarget(alien_data *me)
{
    TexUV targets[12];
    alien_data *ptr;
    int ntarg = 0, i;

    for (ptr = fall.kurt; ptr && ntarg < 12; ptr = ptr->next) {
        switch (FALL_KIND(ptr)) {
        case FALL_PLAYER:
        case FALL_PICKUP:
            targets[ntarg].u = FALL_POS(ptr).x;
            targets[ntarg].v = FALL_POS(ptr).y;
            ++ntarg;
            break;
        }
    }

    for (i = 0; i < 3 && ntarg < 12; ++i) {
        targets[ntarg].u = (rand() - 0x4000) * (1000.0 / 17.0) / 16384.0;
        targets[ntarg].v = (rand() - 0x4000) * (600.0 / 17.0) / 16384.0;
        ++ntarg;
    }
    i = rndint(ntarg);
    FALL_RADAR_TARGET(me).u = targets[i].u;
    FALL_RADAR_TARGET(me).v = targets[i].v;
}

#define FALL_RADAR_POINT(me) (*(Point3D *)((me)->motion + 12))
/* Six unit hexagon vertices starting at (0.5, 0.866), clockwise.
 * Data ownership pending with the adjacent haze levels and view vectors. */
extern TexUV radar_ring[6];
alien_data *FALL3D_HandleRadar(alien_data *me)
{
    Point3D *vert = me->model->objlist->verts;
    Point3D center, delta;
    float width = 0, radius = 10;
    int i, j;

    FALL_RADAR_POINT(me).z = FALL_POS(fall.kurt).z - 3.0;
    if (FALL_HISTORY(me).z < FALL_RADAR_POINT(me).z || FALL_COUNTDOWN(me) < 0) {
        if (FALL_COUNTDOWN(me) < 0) {
            FALL_HISTORY(me).z -= g_timing.g_frame_dt * 1500.0;
            if (FALL_HISTORY(me).z <= 0.0) {
                fall.timetillnextradar = fall.radargap + (rand() & 63);
                return FALL3D_LoseAlien(me);
            }
        } else
            FALL_HISTORY(me).z += g_timing.g_frame_dt * 3000.0;
        if (FALL_HISTORY(me).z > FALL_RADAR_POINT(me).z) {
            FALL_HISTORY(me) = FALL_RADAR_POINT(me);
            FALL_RADAR_POINT(me).x = (rand() - 0x4000) * (1000.0 / 17) / 16384.0;
            FALL_RADAR_POINT(me).y = (rand() - 0x4000) * (600.0 / 17) / 16384.0;
        } else {
            FALL_HISTORY(me).x = FALL_RADAR_POINT(me).x * FALL_HISTORY(me).z / FALL_RADAR_POINT(me).z;
            FALL_HISTORY(me).y = FALL_RADAR_POINT(me).y * FALL_HISTORY(me).z / FALL_RADAR_POINT(me).z;
        }
        radius = FALL_HISTORY(me).z * 10.0 / FALL_RADAR_POINT(me).z;
    } else {
        FALL_HISTORY(me).z = FALL_RADAR_POINT(me).z;
        delta.x = FALL_RADAR_POINT(me).x - FALL_HISTORY(me).x;
        delta.y = FALL_RADAR_POINT(me).y - FALL_HISTORY(me).y;
        delta.z = delta.x * delta.x + delta.y * delta.y;
        if (delta.z == 0.0)
            delta.z = 0;
        else
            delta.z = fall.radarspeed / sqrt(delta.z);
        delta.x *= delta.z;
        delta.y *= delta.z;
        FALL_VEL(me).x = FALL_VEL(me).x * 0.75 + delta.x * 0.25;
        FALL_VEL(me).y = FALL_VEL(me).y * 0.75 + delta.y * 0.25;
        FALL_PREVIOUS_POS(me) = FALL_RADAR_POINT(me);
        FALL_HISTORY(me).x += FALL_VEL(me).x * g_timing.g_frame_dt;
        FALL_HISTORY(me).y += FALL_VEL(me).y * g_timing.g_frame_dt;
        FALL_COUNTDOWN(me) += g_timing.g_frame_ticks;
        if ((fabs(FALL_HISTORY(me).x - FALL_RADAR_POINT(me).x) < 50.0 / 17 &&
             fabs(FALL_HISTORY(me).y - FALL_RADAR_POINT(me).y) < 50.0 / 17) ||
            FALL_COUNTDOWN(me) > 30) {
            SOUND_SpotEffectOne(fall.sounds.radar[1], 1);
            FALL_COUNTDOWN(me) = 0;
            FALL_HISTORY(me) = FALL_RADAR_POINT(me);
            FALL3D_GetRadarTarget(me);
        }
        delta.x = FALL_POS(fall.kurt).x - FALL_HISTORY(me).x;
        delta.y = FALL_POS(fall.kurt).y - FALL_HISTORY(me).y;
        delta.z = delta.x * delta.x + delta.y * delta.y;
        if (delta.z < 225.0) {
            FALL_RADAR_POINT(me) = FALL_HISTORY(me);
            FALL_COUNTDOWN(me) = -1;
            fall.nmissiles += (rand() & 1) + fall.missilesperradar;
            fall.timetillnextmissile = 1;
            fall.fadespeed = 3;
            fall.fadetarget -= 0.5;
            if (fall.fadetarget < 0.75)
                fall.fadetarget = 0.75f;
            SOUND_SpotEffectOne(fall.sounds.kurt[10], 0);
        }

    }

    FALL_MAT(me)[3] = FALL_POS(me).x = -VIEW.vrp.x * 4.0f;
    FALL_MAT(me)[7] = FALL_POS(me).y = -VIEW.vrp.y * 4.0f;
    FALL_MAT(me)[11] = FALL_POS(me).z = 0;
    center.x = vert->x = center.y = vert->y = center.z = vert->z = 0;
    ++vert;
    for (i = 1; i <= 4; ++i) {
        if (i == 4) {
            center.x = FALL_HISTORY(me).x - FALL_POS(me).x;
            center.y = FALL_HISTORY(me).y - FALL_POS(me).y;
            center.z = FALL_HISTORY(me).z;
            width = radius;
        } else {
            center.x = (center.x + FALL_HISTORY(me).x - FALL_POS(me).x) * 0.5;
            center.y = (center.y + FALL_HISTORY(me).y - FALL_POS(me).y) * 0.5;
            center.z = (center.z + FALL_HISTORY(me).z) * 0.5;
            width = (width + radius) * 0.5;
        }
        for (j = 0; j < 6; ++j) {
            vert->x = center.x + width * radar_ring[j].u;
            vert->y = center.y + width * radar_ring[j].v;
            vert->z = center.z;
            ++vert;
        }
    }
    return me->next;
}

#include "fall_radar.h"

extern void *MemAllocLevelMsg(unsigned long, char *, char *, unsigned short);
void FALL3D_SetupRadarModel(void)
{
    Triangle *t;
    /* Three vertices and the ring of each triangle. */
    RadarFace faces[46] = {
        {0, 2, 1, 0}, {0, 3, 2, 0}, {0, 4, 3, 0}, {0, 5, 4, 0}, {0, 6, 5, 0}, {0, 1, 6, 0}, {1, 8, 7, 1},
        {1, 2, 8, 1}, {2, 9, 8, 1}, {2, 3, 9, 1}, {3, 10, 9, 1}, {3, 4, 10, 1}, {4, 11, 10, 1}, {4, 5, 11, 1},
        {5, 12, 11, 1}, {5, 6, 12, 1}, {6, 7, 12, 1}, {6, 1, 7, 1}, {7, 14, 13, 2}, {7, 8, 14, 2},
        {8, 15, 14, 2}, {8, 9, 15, 2}, {9, 16, 15, 2}, {9, 10, 16, 2}, {10, 17, 16, 2}, {10, 11, 17, 2},
        {11, 18, 17, 2}, {11, 12, 18, 2}, {12, 13, 18, 2}, {12, 7, 13, 2}, {13, 20, 19, 3}, {13, 14, 20, 3},
        {14, 21, 20, 3}, {14, 15, 21, 3}, {15, 22, 21, 3}, {15, 16, 22, 3}, {16, 23, 22, 3}, {16, 17, 23, 3},
        {17, 24, 23, 3}, {17, 18, 24, 3}, {18, 19, 24, 3}, {18, 13, 19, 3}, {24, 19, 21, 4}, {21, 22, 24, 4},
        {23, 24, 22, 4}, {19, 20, 21, 4}
    };
    const byte *r;
    int i;

    memset(&fall_radar_model, 0, sizeof(fall_radar_model));
    strcpy(fall_radar_model.ename, "RADAR");
    fall_radar_model.numobjs = 1;
    /* Preserve the source line carried by the allocation diagnostic. */
























































































































































































































































































































































































































































































































































































































































































































































































    fall_radar_model.objlist = MemAllocLevelMsg(2048, "Object", SOURCE, __LINE__);
    memset(fall_radar_model.objlist, 0, sizeof(Object));
    strcpy(fall_radar_model.objlist->oname, "RADAR");
    fall_radar_model.objlist->nverts = 25;
    fall_radar_model.objlist->ntris = 46;
    fall_radar_model.objlist->verts = (Point3D *)(fall_radar_model.objlist + 1);
    fall_radar_model.objlist->tris = (Triangle *)(fall_radar_model.objlist->verts + 25);
    t = fall_radar_model.objlist->tris;
    r = &faces[0].v1;
    for (i = 0; i < 46; ++i, ++t) {
        t->t1 = *r++;
        t->t2 = *r++;
        t->t3 = *r++;
        t->matindx = -1029 - *r++;
        t->extra.flags = 0;
    }
}

alien_data *FALL3D_CreateRadar(void)
{
    alien_data *me = FALL3D_GetAlien(fall.kurt);

    me->model = make_enemy_clone(&fall_radar_model);
    FALL_KIND_FIELD(me) = FALL_RADAR;
    FALL_ACTIVE(me) = 1;
    FALL_SCALE(me) = 1.0f;
    FALL_POS(me).z = 0;
    FALL_HISTORY(me).x = FALL_POS(me).x = FALL_HISTORY(me).y =
        FALL_POS(me).y = FALL_HISTORY(me).z = FALL_POS(me).z;
    memset(FALL_MAT(me), 0, 12 * sizeof(float));
    FALL_MAT(me)[0] = FALL_MAT(me)[5] = FALL_MAT(me)[10] = 1.0f;
    SOUND_SpotEffectOne(fall.sounds.radar[0], 0);
    FALL3D_GetRadarTarget(me);
    FALL_RADAR_DEPTH(me) = 0;
    return me;
}

extern float last_fall_time;
extern struct FallControl { float x, max_x, y, max_y; } fall_control;
void control_freefall(alien_data *);
void DAMP_PickupControls(void);
void DAMP_AddToInertia(float *velocity, float acceleration, float limit);
void DAMP_LoseInertia(float *velocity, float friction);

alien_data *FALL3D_HandlePlayer(alien_data *me)
{
    control_freefall(me);
    if (FALL_ANIM_FRAME(me) == -256 || !me->anim) {
        FALL_ANIM_FRAME(me) = -1;
        FALL_FRAME(me) = -1.0f;
        me->anim = fall.fly_anim;
        FALL_IMAGE_FRAME(me) = -1;
        me->flags |= 8;
    }

    animate_alien(me);
    FALL_POS(me).z += g_timing.g_frame_dt * (-200.0 / 3.0);
    DAMP_PickupControls();
    if (fall.time > 30.0) {
        if (last_fall_time < 30.0)
            SOUND_SpotEffectOne(fall.sounds.kurt[7], 1);
        FALL_VEL(me).x = (FALL_VEL(me).x - 2.0 * FALL_POS(me).x) * 0.5;
        FALL_VEL(me).y = (FALL_VEL(me).y - 2.0 * FALL_POS(me).y) * 0.5;
    } else {
        if (fall_control.x)
            DAMP_AddToInertia(&FALL_VEL(me).x, fall_control.x, fall_control.max_x);
        else
            DAMP_LoseInertia(&FALL_VEL(me).x, 200.0f / 17.0f);
        if (fall_control.y)
            DAMP_AddToInertia(&FALL_VEL(me).y, fall_control.y, fall_control.max_y);
        else
            DAMP_LoseInertia(&FALL_VEL(me).y, 200.0f / 17.0f);
    }

    FALL_POS(me).x += FALL_VEL(me).x * g_timing.g_frame_dt;
    if (FALL_POS(me).x < -(1000.0 / 17.0)) {
        FALL_POS(me).x = -(1000.0 / 17.0);
        FALL_VEL(me).x = 0;
    } else if (FALL_POS(me).x > 1000.0 / 17.0) {
        FALL_POS(me).x = 1000.0 / 17.0;
        FALL_VEL(me).x = 0;
    }
    FALL_POS(me).y += FALL_VEL(me).y * g_timing.g_frame_dt;
    if (FALL_POS(me).y < -(600.0 / 17.0)) {
        FALL_POS(me).y = -(600.0 / 17.0);
        FALL_VEL(me).y = 0;
    } else if (FALL_POS(me).y > 600.0 / 17.0) {
        FALL_POS(me).y = 600.0 / 17.0;
        FALL_VEL(me).y = 0;
    }
    make_xform_deg_xyzs(FALL_BANK(me), me->vpnz, FALL_YAW(me), FALL_SCALE(me),
                        FALL_POS(me).x, FALL_POS(me).y, FALL_POS(me).z, FALL_MAT(me));
    FALL_HITBOX(me).min.x = FALL_POS(me).x - 4.0;
    FALL_HITBOX(me).max.x = FALL_POS(me).x + 4.0;
    FALL_HITBOX(me).min.y = FALL_POS(me).y - 4.0;
    FALL_HITBOX(me).max.y = FALL_POS(me).y + 4.0;
    FALL_HITBOX(me).min.z = FALL_POS(me).z - 5.0;
    FALL_HITBOX(me).max.z = FALL_POS(me).z + 5.0;
    last_fall_time = fall.time;
    return me->next;
}

alien_data *FALL3D_HandleBones(alien_data *me)
{
    animate_alien(me);
    FALL_POS(me).z += g_timing.g_frame_dt * (-2000.0 / 27.0);
    if (FALL_POS(me).z < FALL_POS(fall.kurt).z && !fall.bonessound) {
        SOUND_SpotEffectOne(fall.sounds.bones, 1);
        fall.bonessound = 1;
    }
    make_xform_deg_xyzs(FALL_BANK(me), me->vpnz, FALL_YAW(me), FALL_SCALE(me),
                        FALL_POS(me).x, FALL_POS(me).y, FALL_POS(me).z, FALL_MAT(me));
    return me->next;
}

void FALL3D_CreateCamera(Point3D *pos)
{
    float nx;

    camera.scale[0] = 1.0f / (VIEW.width * 0.5f);
    camera.scale[1] = 1.0f / (VIEW.width * 360.0f * (1.0f / 600.0f) * 0.5);
    VIEW.orth_mat[0][0] = camera.scale[0];
    nx = -pos->x;
    VIEW.orth_mat[0][3] = camera.scale[0] * nx;
    VIEW.orth_mat[1][1] = camera.scale[1] * -1.0;
    VIEW.orth_mat[1][3] = pos->y * camera.scale[1];

    camera.scale[2] = 1.0f;
    VIEW.orth_mat[0][1] = 0;
    VIEW.orth_mat[0][2] = 0;
    VIEW.orth_mat[1][0] = 0;
    VIEW.orth_mat[1][2] = 0;
    VIEW.orth_mat[2][0] = 0;
    VIEW.orth_mat[2][1] = 0;
    VIEW.orth_mat[2][2] = -1;
    VIEW.norm_mat[0][0] = 1;
    VIEW.norm_mat[0][1] = 0;
    VIEW.norm_mat[0][2] = 0;
    VIEW.norm_mat[1][0] = 0;
    VIEW.norm_mat[1][1] = -1;
    VIEW.norm_mat[1][2] = 0;
    VIEW.norm_mat[2][0] = 0;
    VIEW.norm_mat[2][1] = 0;
    VIEW.norm_mat[2][2] = -1;
    VIEW.norm_mat[0][3] = nx;
    VIEW.orth_mat[2][3] = pos->z;
    VIEW.norm_mat[1][3] = pos->y;
    VIEW.norm_mat[2][3] = pos->z;
    VIEW.vrp.x = pos->x;
    VIEW.vrp.y = pos->y;
    VIEW.vrp.z = pos->z;
}

#pragma pack(1)
typedef struct {
    int u, v, du, dv, step_x, step_y;
    byte *src, *end, *cloud, *lut;
    int pitch;
    unsigned short *frame, *palette;
    unsigned short colors[9 * 256];
} Landscape;
#pragma pack()
void scale_words(Landscape *);
void FALL3D_RenderLandscape(void)
{
    float sy;
    BLIT city;
    float y, cx;
    byte *dst, *bg, *src;
    float sx;
    int shift, row;
    float cy;
    byte *pod;
    float x;
    int nrows, i;
    Landscape land;
    int width;

    x = 512.0 + VIEW.vrp.x * 0.36;
    y = 824.0 + fall.time * 0.030303030303030304 /* 1/33 */ * -624.0 - VIEW.vrp.y * 0.36;
    {
        int cloudcolour = fall.cloudcolour;
        land.lut = fall.cloudLUTs + (cloudcolour & ~255);
    }
    sy = sx = VIEW.vrp.z * (1.0 / 5280.0);
    cx = -(VIEW.vrp.x * 0.36);
    cy = VIEW.vrp.y * 0.36;
    row = inasm_fistp(y + cy - ((fall.citysize[1] * 80) >> 8));
    nrows = fall.lastpodline - row;
    if (nrows < 24)
        nrows = 24;
    fall.lastpodline = row;
    bg = fall.bg + 512 + row * 1024;
    pod = fall.pod + row * 64;
    for (i = 0; i < nrows; ++i) {
        if (i < 24)
            width = (int)(16.0 + i * (2.0 / 3.0));
        else
            width = 32;
        dst = bg - width;
        src = pod + 32 - width;
        while (width--) {
            byte pixel = *src++;

            *dst++ = pixel;
            pixel = *src++;
            *dst++ = pixel;
        }
        bg += 1024;
        pod += 64;
    }
    cx = cx / sx + 300.0f;
    cy = cy / sy + 180.0f;
    if (stereo) {
        shift = (int)((1.0 - fall.time * 0.015151515151515152 /* 1/66 */) * stereo_offset);
        cx += shift;
        land.u = inasm_fistp((x - (300 + shift) * sx) * 65536.0);
    } else {
        land.u = inasm_fistp((x - 300.0f * sx) * 65536.0);
    }
    land.v = inasm_fistp((y - 180.0f * sy) * 65536.0);
    land.du = inasm_fistp(sx * 65536.0);
    land.dv = inasm_fistp(sy * 65536.0);
    lockFrame(&land.frame, &land.pitch);
    land.palette = palette_remap;
    land.pitch -= 1200;
    for (i = 0; i < 9 * 256; ++i)
        land.colors[i] = palette_remap[land.lut[i]];
    land.src = fall.bg + (land.u >> 16) + (land.v >> 16) * 1024;
    if (++fall.cloudframe >= 16)
        fall.cloudframe = 0;
    land.cloud = fall.clouds[fall.cloudframe];
    land.step_x = land.du >> 16;
    land.u <<= 16;
    land.v <<= 16;
    land.du <<= 16;
    land.step_y = (land.dv >> 16) * 1024;
    land.dv <<= 16;
    scale_words(&land);
    unlockFrame();

    city.x = inasm_fistp(cx);
    city.y = inasm_fistp(cy);
    city.width = inasm_fistp(192.0f / sx);
    city.height = inasm_fistp(192.0f / sy);
    city.image_width = fall.citysize[0];
    city.image_height = fall.citysize[1];
    city.image = fall.citygfx[(int)fall.cityframe];
    city.draw = blit_skull_row;
    blit_scaled_to_frame(&city);
}

/* C approximation for the original shared x87 conversion slot.
 * Assumes nearest-even rounding and a result in the signed int range. */
