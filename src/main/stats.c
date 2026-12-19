/* Inferred path main/stats.c from the TU map. No retail source path in this range. */
/* End-of-level statistics, debrief and next-level briefing. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "stats.h"
#include "world.h"
#include "video.h"

/* Statistics and debrief timing. */
#define STATS_START_DELAY 0.5
#define STATS_MAP_HOLD 5
#define STATS_RESULTS_HOLD 10
#define TELETYPE_SLOW_CPS 15
#define TELETYPE_FAST_CPS 60
#define TELETYPE_SHOW_ALL 2000

/* Heads and score bars. */
#define HEADS_ONE_ROW_MAX 4
#define HEADS_PER_ROW 8
#define HEADS_TWO_ROW_MAX 16
#define STATS_HEAD_MODEL_SLOT 1
#define STATS_HEAD_SCALE 0.8
#define STATS_HEAD_SPIN_DEG 157.0
#define STATS_BAR_COLOUR 63
#define STATS_BAR_HEIGHT 16

enum { SCORES = 1, INTERIOR, MAP, DEBRIEF };
enum { ROWS = 6, HEADS = 5, LUT_START = 64 * 3, LUT_SIZE = 256 * 3 };

typedef char *TextString;
static TextString text[16];
static TextString textlut[8] = {
    "ST_SCR", "ST_DAMP", "ST_SHF", "ST_ACC", "ST_SNF", "ST_ACC", "ST_KILL", "ST_HEAD"
};
/* Each row gives the label centre, baseline, bar width and zoom in 256ths. */
static int score_rows[ROWS][4] = {
    {300,  85, 240, 256}, {300, 155, 240, 256}, {300, 155, 240, 256},
    {300, 225, 240, 256}, {300, 225, 240, 256}, {300, 255, 240, 256}
};
static int score_rows_2[ROWS][4] = {
    {180,  75, 120, 128}, {420,  75, 120, 128}, {180, 125, 120, 128},
    {420, 125, 120, 128}, {300, 175, 120, 128}, {300, 255, 240, 256}
};
/* The original table includes XG_BOMB1 twice. Preserve the entry order and count. */
static TextString enemy_types[34] = {
    "XB", "XB1", "XB2", "XB3", "XBSHARK", "XBSHIP", "XBT", "XC",
    "XCARGO", "XD", "XD6GUN", "XE", "XEARTH", "XF", "XFORK", "XG",
    "XG_BOMB1", "XGEN", "XGHTARG", "XGSNOW", "XGSMOKE", "XG_MISS", "XGTARG",
    "XGUNTA", "XG_BOMB1", "XM3", "XMART", "XPER", "XS", "XT", "XTANK",
    "XTGUN", "XTUR", "XU"
};

#pragma pack(1)
static struct {
    int stats[ROWS];
    float posfrac[ROWS];
    int n;
    float fadein, fadeout, fadeinspeed, fadeoutspeed;
    int lastmode, mode;
    float startdelay, bardelay, endtimer;
    int headsperline, maxheads;
    ssam *chaingun, *sniper, *rico[3], *head[2], *aldie, *ttype;
    byte lut[LUT_SIZE];
    byte *statslut, *maplut, *mapgfx, *intrlut, *intrgfx;
    alien_data *headlist;
    float teletypecounter;
    char *teletypestring;
    int telecursorflash, teletextitem, skipcurrent, speed, lastkey, lasttt;
} stats;
#pragma pack()

#define LOAD_SOUND(dest, name, loop) \
    binfile_get_raw(name, &temp); \
    stats.dest = SOUND_Load(name, (Wave *)temp, 32767, loop)


void stats_init(int newgame)
{
    int i;
    byte *temp;

    setup_material_textures(0);
    GAME_STATE.game_state = 6;
    FlushMessageQueue();
    clearVideo();
    memset(enemies, 0, sizeof(enemies));
    memset(aliens, 0, sizeof(aliens));
    for (i = 0; i < (sizeof(aliens) / sizeof(aliens[0]) - 1); i++)
        aliens[i].next = &aliens[i+1];
    free_alien = aliens;
    stats.headlist = NULL;

    load_mats_level_mem("MISC\\STATS.MTI", (Allocate)memblock_level);
    binfile_init_level("MISC\\STATS.BNI");
    LOAD_SOUND(chaingun, "CGUN", 1);
    LOAD_SOUND(sniper, "SNIPER", 0);
    LOAD_SOUND(rico[0], "RICO1", 0);
    LOAD_SOUND(rico[1], "RICO2", 0);
    LOAD_SOUND(rico[2], "RICO3", 0);
    LOAD_SOUND(aldie, "ALDIE", 0);
    LOAD_SOUND(head[0], "XGHEAD1", 0);
    LOAD_SOUND(head[1], "XGHEAD2", 0);
    LOAD_SOUND(ttype, "TELETYPE", 0);

    memcpy(stats.lut, menu_palette, LUT_SIZE);
    /* The original always uses the first-level interior art for this screen. Preserve the resource key. */
    binfile_get_raw("L1_INTRM", &stats.intrlut);
    stats.intrgfx = stats.intrlut + LUT_SIZE + 4;
    binfile_get_raw("XGHEAD", &temp);
    strcpy(enemies[1].ename, "XGHEAD");
    setup_one_ob(temp, 0, &enemies[STATS_HEAD_MODEL_SLOT]);
    alloc_enemy(&enemies[STATS_HEAD_MODEL_SLOT]);
    binfile_get_raw("PAL", &stats.statslut);
    memcpy(stats.lut + LUT_START, stats.statslut + LUT_START, LUT_SIZE - LUT_START);
    for (i = 0; i < 8; i++)
        text[i] = gf_text_find(textlut[i]);

    stats.n = 0;
    stats.stats[0] = stats.stats[1] = stats.stats[2] =
        stats.stats[3] = stats.stats[4] = stats.stats[5] = 0;
    stats.posfrac[0] = stats.posfrac[1] = stats.posfrac[2] =
        stats.posfrac[3] = stats.posfrac[4] = stats.posfrac[5] = 0;
    stats.startdelay = STATS_START_DELAY;
    stats.bardelay = STATS_START_DELAY;
    stats.endtimer = 2;
    stats.fadein = stats.fadeout = 0;
    stats.fadeinspeed = stats.fadeoutspeed = 2;
    if (damp_loc.stats.numheadkills > HEADS_ONE_ROW_MAX) {
        if (damp_loc.stats.numheadkills > HEADS_TWO_ROW_MAX) {
            stats.headsperline = HEADS_PER_ROW;
            stats.maxheads = HEADS_TWO_ROW_MAX;
        } else {
            stats.headsperline = (damp_loc.stats.numheadkills+1)/2;
            stats.maxheads = damp_loc.stats.numheadkills;
        }
    } else {
        stats.headsperline = damp_loc.stats.numheadkills;
        stats.maxheads = damp_loc.stats.numheadkills;
    }
    stats.lastmode = 0;
    if (!newgame) stats.mode = INTERIOR;
    else stats.mode = MAP;
    setup_material_textures(3);
}

void stats_finit(void)
{
    int i;
    free_mats();
    binfile_finit();
    for (i = 0; i < 80; i++)
        if (enemies[i].ename[0])
            free_enemy(&enemies[i]);
}


int stats_runendtimer(void)
{
    int i;
    /* These exact comparisons use the endpoints stored by the clamps below. */
    if (stats.fadein != 1.0) return 0;
    /* On PC input clears the timer. There is no per-frame decrement. */
    /* The original PC stages use this value as a wait flag. Preserve the key-driven advance. */
    if (stats.endtimer != 0.0) {
        if (stats.skipcurrent)
            stats.endtimer = 0;
        else
            for (i = 0; i < (sizeof(keyinput.values) / sizeof(keyinput.values[0])); i++)
                if (keyinput.values[i]) stats.endtimer = 0;
        if (stats.endtimer <= 0.0) {
            stats.endtimer = 0;
            if (stats.speed) stats.fadeout = stats.fadeoutspeed * g_timing.g_frame_dt * 2.0;
            else stats.fadeout = stats.fadeoutspeed * g_timing.g_frame_dt;
        }
    } else if (stats.fadeout == 1.0) {
        return 1;
    }
    return 0;
}


int stats_action(void)
{
    SOUND_Process(NULL);
    if (FIELD(escape_key)) {
        stats.skipcurrent = 1;
    } else if (keyinput.fire || keyinput.jump) {
        stats.skipcurrent = 0;
        stats.speed = 1;
    } else {
        stats.skipcurrent = 0;
        stats.speed = 0;
    }

    if (stats.fadein != 0.0 && stats.fadein != 1.0) {
        if (stats.speed) stats.fadein += stats.fadeinspeed * g_timing.g_frame_dt * 2.0;
        else stats.fadein += stats.fadeinspeed * g_timing.g_frame_dt * 1.0;
        if (stats.fadein >= 1.0) {
            stats.fadein = 1;
            setPalette(stats.lut);
        } else if (stats.mode == INTERIOR)
            gfx_setfade(stats.fadein, stats.lut, 255, 255, 255);
        else
            gfx_setfade(stats.fadein, stats.lut, 0, 0, 0);
    } else if (stats.fadeout != 0.0 && stats.fadeout != 1.0) {
        if (stats.speed) stats.fadeout += stats.fadeoutspeed * g_timing.g_frame_dt * 2.0;
        else stats.fadeout += stats.fadeoutspeed * g_timing.g_frame_dt * 1.0;
        if (stats.fadeout >= 1.0) stats.fadeout = 1;
        gfx_setfade(1.0 - stats.fadeout, stats.lut, 0, 0, 0);
    }

    switch (stats.mode) {
    case MAP:
        return stats_runmap();
    case SCORES:
        if (stats_runstats()) {
            GAME_STATE.level_index++;
            /* The original level-six save branch has no path from the retail callers that initialize
             * these stats. Preserve the test. */
            if (GAME_STATE.level_index == 6) return 1;
            /* The save question runs as a menu before the stats screen resumes in the map stage. */
            optsave_init(1);
            stats.mode = MAP;
        }
        break;
    case INTERIOR:
        if (stats_runinterior()) stats.mode = DEBRIEF;
        break;
    case DEBRIEF:
        if (stats_rundebrief()) stats.mode = SCORES;
        break;
    }
    return 0;
}


int stats_rundebrief(void)
{
    int end = 0;
    char name[12], mapname[12];
    if (stats.lastmode != DEBRIEF) {
        sprintf(mapname, "L%d_MAP", GAME_STATE.level_index + 1);
        binfile_get_raw(mapname, &stats.maplut);
        stats.lastmode = DEBRIEF;
        stats.fadein = stats.fadeinspeed * g_timing.g_frame_dt;
        stats.endtimer = STATS_RESULTS_HOLD;
        stats.mapgfx = stats.maplut + LUT_SIZE + 4;
        memcpy(stats.lut + LUT_START, stats.maplut + LUT_START, LUT_SIZE - LUT_START);
        stats.teletypecounter = 1;
        stats.telecursorflash = 0;
        stats.teletextitem = 0;
        return 0;
    }
    showBitmap(stats.mapgfx);
    if (stats.fadein == 1.0) {
        int line;
        char cursor;
        int i;

        stats.telecursorflash += g_timing.ticks;
        if ((stats.telecursorflash & 31) > 15) cursor = ' ';
        else cursor = '_';
        stats.lasttt = (int)stats.teletypecounter;
        if (stats.speed) stats.teletypecounter += g_timing.g_frame_dt * TELETYPE_FAST_CPS;
        else stats.teletypecounter += g_timing.g_frame_dt * TELETYPE_SLOW_CPS;
        if (stats.skipcurrent) {
            stats.teletextitem++;
            stats.teletypecounter = 0;
        }
        for (i = 0; i <= stats.teletextitem; i++) {
            if (i == 0) {
                line = 64;
                stats.teletypestring = gf_text_find("DEBTOP");
            } else if (i == 1) {
                /* This mask selects the debrief text variant from the three high outcome bits. */
                switch (player.savedflags & 0xe0000000) {
                case 0x80000000: sprintf(name, "DEB%dSS", GAME_STATE.level_index+1); break;
                case 0x40000000: sprintf(name, "DEB%dF", GAME_STATE.level_index+1); break;
                case 0xc0000000: sprintf(name, "DEB%dFS", GAME_STATE.level_index+1); break;
                case 0xe0000000: sprintf(name, "DEB%dFF", GAME_STATE.level_index+1); break;
                case 0xa0000000: sprintf(name, "DEB%dSF", GAME_STATE.level_index+1); break;
                case 0:
                default: sprintf(name, "DEB%dS", GAME_STATE.level_index+1); break;
                }
                line = 120;
                stats.teletypestring = gf_text_find(name);
            } else if (i == 2) {
                line = 300;
                stats.teletypestring = gf_text_find("DEBBOT");
            } else {
                end = 1;
                break;
            }
            if (i != stats.teletextitem)
                stats_print_teletype(stats.teletypestring, TELETYPE_SHOW_ALL, line, cursor);
            else {
                if (stats_print_teletype(stats.teletypestring, (int)stats.teletypecounter, line, cursor)) {
                    stats.teletextitem++;
                    stats.teletypecounter = 0;
                } else if (stats.lasttt != (int)stats.teletypecounter)
                    SOUND_SpotEffectOne(stats.ttype, 1);
            }
        }
    }
    end_frame();
    timer_frame();
    if (end) return stats_runendtimer();
    return 0;
}


int stats_runmap(void)
{
    int end = 0;
    if (stats.lastmode != MAP) {
        char name[12];
        sprintf(name, "L%d_MAP", GAME_STATE.level_index + 1);
        binfile_get_raw(name, &stats.maplut);
        stats.mapgfx = stats.maplut + LUT_SIZE + 4;

        /* Entering the between-level map resets the inventory and restores full health. */
        memset(player.bullets, 0, sizeof(player.bullets));
        memset(player.pickups, 0, sizeof(player.pickups));
        player.activepickup = 0;
        player.npickups = 0;
        player.pickupsvisible = 0;
        player.bullets_selected = 0;
        player.load_time = 0;
        player.bullets_loaded = 0;
        player.nbullets_loaded = 3;
        if (player.health < 100) player.health = 100;

        stats.lastmode = MAP;
        stats.fadein = stats.fadeinspeed * g_timing.g_frame_dt;
        stats.endtimer = STATS_MAP_HOLD;
        memcpy(stats.lut + LUT_START, stats.maplut + LUT_START, LUT_SIZE - LUT_START);
        stats.teletypecounter = 1;
        stats.telecursorflash = 0;
        sprintf(name, "BRIEF%d", GAME_STATE.level_index + 1);
        stats.teletypestring = gf_text_find(name);
        return 0;
    }
    showBitmap(stats.mapgfx);
    if (stats.fadein == 1.0) {
        char cursor;
        stats.telecursorflash += g_timing.ticks;
        if ((stats.telecursorflash & 31) > 15) cursor = ' ';
        else cursor = '_';
        stats.lasttt = (int)stats.teletypecounter;
        if (stats.speed) stats.teletypecounter += g_timing.g_frame_dt * 60;
        else stats.teletypecounter += g_timing.g_frame_dt * 15;
        if (stats.skipcurrent) stats.teletypecounter = TELETYPE_SHOW_ALL;
        if (stats_print_teletype(stats.teletypestring, (int)stats.teletypecounter, 32, cursor))
            end = 1;
        else if (stats.lasttt != (int)stats.teletypecounter)
            SOUND_SpotEffectOne(stats.ttype, 1);
    }
    end_frame();
    timer_frame();
    if (end) return stats_runendtimer();
    return 0;
}


int stats_runinterior(void)
{
    if (stats.lastmode != INTERIOR) {
        stats.lastmode = INTERIOR;
        stats.fadein = stats.fadeinspeed * g_timing.g_frame_dt;
        stats.endtimer = STATS_RESULTS_HOLD;
        memcpy(stats.lut + LUT_START, stats.intrlut + LUT_START, LUT_SIZE - LUT_START);
        return 0;
    }
    showBitmap(stats.intrgfx);
    end_frame();
    timer_frame();
    return stats_runendtimer();
}


int stats_runstats(void)
{
    int i;
    if (stats.lastmode != SCORES) {
        stats.lastmode = SCORES;
        stats.fadein = stats.fadeinspeed * g_timing.g_frame_dt;
        stats.endtimer = STATS_RESULTS_HOLD;
        memcpy(stats.lut + LUT_START, stats.statslut + LUT_START, LUT_SIZE - LUT_START);
        set_palette(stats.lut, 3);
        return 0;
    }
    start_frame();
    stats_draw_heads();
    gf_text_bigcen(0, 28, text[0]);
    gf_text_smallcen(0, 48, text[1]);
    if (stats.fadein == 1.0) {
        for (i = 0; i < ROWS && i <= stats.n; i++) {
            if (!GAME_STATE.effects_detail && i == HEADS) {
                i++;
                if (stats.n == HEADS) stats.n++;
                continue;
            }
            if (i != stats.n || stats.startdelay == 0.0) {
                if (i != HEADS) {
                    draw_stats_item(i, stats.posfrac[i], stats.skipcurrent, stats.speed);
                    if (stats.posfrac[i] > 0.0 && stats.posfrac[i] != 1.0) {
                        stats.posfrac[i] += g_timing.g_frame_dt * 2.0;
                        if (stats.posfrac[i] > 1.0 || stats.skipcurrent) stats.posfrac[i] = 1;
                    }
                } else {
                    draw_heads_item(i, stats.posfrac[i], stats.skipcurrent, stats.speed);
                    if (stats.posfrac[i] > 0.0 && stats.posfrac[i] != 1.0) {
                        stats.posfrac[i] += g_timing.g_frame_dt * 2.0;
                        if (stats.posfrac[i] > 1.0 || stats.skipcurrent) stats.posfrac[i] = 1;
                    }
                }
            } else {
                if (stats.speed) stats.startdelay -= g_timing.g_frame_dt;
                stats.startdelay -= g_timing.g_frame_dt;
                if (stats.startdelay <= 0.0) {
                    stats.startdelay = 0;
                    SOUND_SpotEffectOne(stats.sniper, 0);
                }
            }
        }
        if (stats.n == ROWS && stats_runendtimer()) return 1;
    }
    end_frame();
    timer_frame();
    return 0;
}


void stats_draw_heads(void)
{
    alien_data *head;
    int count;

    /* The original computes the scale from the previous width before resetting the view. */
    camera.scale[0] = 1 / (VIEW.width * 0.5f);
    camera.scale[1] = 1 / (VIEW.width * 360 * (1.0f/600) * 0.5);
    camera.scale[2] = 1;
    VIEW.width = VIEW.defwidth = 2.4;
    VIEW.size[0] = 600;
    VIEW.size[1] = 360;
    VIEW.topleft[0] = VIEW.topleft[1] = 0;
    VIEW.centre[0] = 300;
    VIEW.centre[1] = 180;
    VIEW.orth_mat[0][0] = camera.scale[0];
    VIEW.orth_mat[0][1] = 0;
    VIEW.orth_mat[0][2] = 0;
    VIEW.orth_mat[0][3] = 0;
    VIEW.orth_mat[1][0] = 0;
    VIEW.orth_mat[1][1] = 0;
    VIEW.orth_mat[1][2] = camera.scale[1] * -1.0;
    VIEW.orth_mat[1][3] = 0;
    VIEW.orth_mat[2][0] = 0;
    VIEW.orth_mat[2][1] = camera.scale[2];
    VIEW.orth_mat[2][2] = 0;
    VIEW.orth_mat[2][3] = 0;
    VIEW.vrp.x = 0;
    VIEW.vrp.y = 0;
    VIEW.vrp.z = 0;

    count = 0;
    for (head = stats.headlist; head; head = head->next) {
        struct matdef **old;
        make_xform_deg_xyzs(MOTION(head).tilt, head->vpnz, MOTION(head).vpn, MOTION(head).scale,
                            MOTION(head).pos.x, MOTION(head).pos.y, MOTION(head).pos.z, TRANSFORM(head).rmat);
        matmult(VIEW.orth_mat[0], TRANSFORM(head).rmat, TRANSFORM(head).tform);
        old = materials.matdefindx;
        materials.matdefindx = head->model->matlkup;
        count++;
        if (count == 1) {
            begin_scene();
            begin_batch(&main_batch);
        }
        DRAW_objects(head->model->objlist, head->model->numobjs, TRANSFORM(head).tform, 0);
        MOTION(head).vpn += g_timing.g_frame_dt * STATS_HEAD_SPIN_DEG;
        materials.matdefindx = old;
    }
    if (count) {
        end_batch(&main_batch);
        end_scene();
    }
}


void stats_draw_bar(int y, int x, int height, int maxwidth, int n, int maxn, char *mess)
{
    int drawlen;
    if (mess) {
        drawlen = gf_text_smallwidth(mess) + 8;
        gf_text_smallleft(0, x - drawlen, y + height/2 + 6, mess);
    }
    if (maxn) {
        drawlen = maxwidth * n / maxn;
        if (drawlen)
            gf_fillrect(STATS_BAR_COLOUR, x, y, x + drawlen - 1, y + height - 1);
    }
}

#define ROW_VALUE(column) \
    ((score_rows_2[i][column] - score_rows[i][column]) * posfrac + score_rows[i][column])


void draw_stats_item(int i, float posfrac, int skip, int speed)
{
    /* The caller routes HEADS to draw_heads_item. Only rows 0..4 reach here. */
    int max, maxl, rate;
    float textzoom;
    char mess[16];
    int x, y, wid;

    textzoom = ROW_VALUE(3) / 256.0;
    x = (int)ROW_VALUE(0);
    y = (int)ROW_VALUE(1);
    wid = (int)ROW_VALUE(2);
    {
        int halfwidth = (int)(gf_text_bigwidth(text[i+2]) * textzoom * 0.5);
        gf_text_bigleft_zoom(0, x - halfwidth, y, text[i+2], textzoom);
    }

    /* The caller skips item five. That case has no initialization in the switch. */
    switch (i) {
    case 0:
        maxl = max = damp_loc.stats.num_cg_shots;
        rate = (int)(max * g_timing.g_frame_dt * 0.5);
        sprintf(mess, "%d", stats.stats[0]);
        break;
    case 1:
        if (damp_loc.stats.num_cg_shots) max = damp_loc.stats.num_cg_hits * 100 / damp_loc.stats.num_cg_shots;
        else max = 0;
        maxl = 100;
        rate = (int)(max * g_timing.g_frame_dt * 0.5);
        sprintf(mess, "%d%%", stats.stats[1]);
        break;
    case 2:
        maxl = max = damp_loc.stats.num_sg_shots;
        rate = (int)(max * g_timing.g_frame_dt * 0.5);
        sprintf(mess, "%d", stats.stats[2]);
        break;
    case 3:
        if (damp_loc.stats.num_sg_shots) max = damp_loc.stats.num_sg_hits * 100 / damp_loc.stats.num_sg_shots;
        else max = 0;
        maxl = 100;
        rate = (int)(max * g_timing.g_frame_dt * 0.5);
        sprintf(mess, "%d%%", stats.stats[3]);
        break;
    case 4:
        max = damp_loc.stats.nkills;
        maxl = damp_loc.stats.naliens;
        rate = (int)(max * g_timing.g_frame_dt * 0.5);
        sprintf(mess, "%d/%d", stats.stats[4], maxl);
        break;
    }
    if (rate < 1) rate = 1;
    /* This expression uses the original floating-point multiply before narrowing to int. */
    if (speed) rate *= 2.0;
    if (skip) rate = max;
    stats_draw_bar((int)(y + textzoom * 18), x - wid/2, STATS_BAR_HEIGHT, wid, stats.stats[i], maxl, mess);

    if (i == stats.n) {
        if (skip) stats.bardelay = 0;
        if (stats.bardelay == 0.0) {
            if (max > stats.stats[i]) {
                if (i == 0 || i == 1 || i == 2 || i == 3)
                    SOUND_SpotEffectOne(stats.chaingun, 0);
                else if (i == 4)
                    SOUND_SpotEffectOne(stats.aldie, 0);
                /* The original plays a random ricochet on the accuracy rows, with one chance in eight
                 * per draw. */
                if ((i == 1 || i == 3) && !(rand() & 7))
                    SOUND_SpotEffectDup(stats.rico[rndint(3)]);
                stats.stats[i] += rate;
            } else {
                if (i == 0 || i == 1 || i == 2 || i == 3)
                    SOUND_StopOne(stats.chaingun);
                stats.startdelay = 0.5;
                stats.bardelay = 0.5;
                stats.n++;
            }
            if (max <= stats.stats[i]) {
                stats.stats[i] = max;
                if (stats.posfrac[i] == 0.0)
                    stats.posfrac[i] += g_timing.g_frame_dt * 2.0;
            }
        } else {
            if (speed) stats.bardelay -= g_timing.g_frame_dt;
            stats.bardelay -= g_timing.g_frame_dt;
            if (stats.bardelay < 0.0) stats.bardelay = 0;
        }
    }
}

/* The speed parameter is unused here. Animation reads stats.speed directly. */
void draw_heads_item(int i, float posfrac, int skip, int speed)
{
    float textzoom;
    int text_index;
    int halfwidth;
    int y;
    int line, n;
    int x;
    int non;

    textzoom = ROW_VALUE(3) / 256.0;
    x = (int)ROW_VALUE(0);
    y = (int)ROW_VALUE(1);
    text_index = i + 2;
    halfwidth = (int)(gf_text_bigwidth(text[text_index]) * textzoom * 0.5);
    gf_text_bigleft_zoom(0, x - halfwidth, y, text[text_index], textzoom);
    if (skip) stats.bardelay = 0;
    /* Skip fills the list in one pass. Otherwise reveal one head per beat. */
    if (stats.bardelay == 0.0 && i == stats.n) {
        while (stats.bardelay == 0.0 && i == stats.n) {
            while (stats.stats[i] != damp_loc.stats.numheadkills) {
                if (stats.headsperline * 2 > stats.stats[i]) {
                    alien_data *newhead = free_alien;
                    free_alien = newhead->next;
                    newhead->next = stats.headlist;
                    stats.headlist = newhead;
                    newhead->model = &enemies[STATS_HEAD_MODEL_SLOT];
                    MOTION(newhead).vpn = newhead->vpnz = MOTION(newhead).tilt = 0;
                    MOTION(newhead).scale = STATS_HEAD_SCALE;
                    if (stats.stats[i] >= stats.headsperline) {
                        line = 1;
                        non = stats.maxheads - stats.headsperline;
                        n = stats.stats[i] - stats.headsperline;
                    } else {
                        n = stats.stats[i];
                        non = stats.headsperline;
                        line = 0;
                    }
                    MOTION(newhead).pos.x = 20.0 * (n + 1) / (non + 1) - 10.0;
                    MOTION(newhead).pos.y = 8;
                    MOTION(newhead).pos.z = -(line * 1.5 + 3.0);
                }
                stats.stats[i]++;
                if (!skip) {
                    SOUND_SpotEffectDup(stats.head[rand() & 1]);
                    stats.bardelay += 1.0;
                    return;
                }
            }
            if (stats.stats[i] == damp_loc.stats.numheadkills) {
                stats.n++;
                stats.posfrac[i] += g_timing.g_frame_dt * 2.0;
                stats.startdelay = 0.5;
                stats.bardelay = 0.5;
            }
        }
    } else {
        if (stats.speed) stats.bardelay -= g_timing.g_frame_dt;
        stats.bardelay -= g_timing.g_frame_dt;
        if (stats.bardelay < 0.0) stats.bardelay = 0;
    }
}

/* The original keeps separate lookup loops for appearances and kills. Their counters differ. */
void stats_registeralien(alien_data *me)
{
    char *ename;
    int i;
    if (me->model) {
        ename = me->model->ename;
        for (i = 0; i < 34; i++)
            if (strmatch(ename, enemy_types[i])) {
                damp_loc.stats.naliens++;
                return;
            }
    }
}


void stats_registeralienkill(alien_data *me)
{
    int i;
    char *ename;
    if (me->model) {
        ename = me->model->ename;
        for (i = 0; i < 34; i++)
            if (strmatch(ename, enemy_types[i])) {
                damp_loc.stats.nkills++;
                return;
            }
    }
}

/* When a centred line is only partially visible, scan to the next layout
 * command in lenline so the visible prefix stays in the same position. */
int stats_print_teletype(char *string, int nchars, int starty, char cursor)
{
    /* The text resource must fit the 80-byte buffers. The temporary prefix is terminated by the later
     * append. */
    char line[80], lenline[80];
    char *l, *str;
    char c;
    int nummod, teletype, centre, findingend;
    int x, y;
    int num;

    findingend = 0;
    teletype = 1;
    centre = 0;
    x = 0;
    y = starty;
    str = string;
    l = line;
    while (nchars > 0 || findingend == 1) {
        c = *str++;
        if (c == '\\') {
            if ((*str >= '0' && *str <= '9') || *str == '-') {
                num = atoi(str);
                while ((*str >= '0' && *str <= '9') || *str == '-') str++;
                nummod = 1;
            } else nummod = 0;
            /* x and c flush and set left or centered x (defaults 0 and 300). y and n flush and advance y
             * (default 36). p pauses. i and d switch typewriter mode off and on. */
            switch (*str++) {
            case 'x':
                *l++ = 0;
                if (findingend) findingend = 2;
                else {
                    stats_teletype_print(line, line, x, y, centre);
                    l = line;
                    if (nummod) x = num;
                    else x = 0;
                    centre = 0;
                }
                break;
            case 'c':
                *l++ = 0;
                if (findingend) findingend = 2;
                else {
                    stats_teletype_print(line, line, x, y, centre);
                    l = line;
                    if (nummod) x = num;
                    else x = 300;
                    centre = 1;
                }
                break;
            case 'y':
                *l++ = 0;
                if (findingend) findingend = 2;
                else {
                    stats_teletype_print(line, line, x, y, centre);
                    l = line;
                    centre = 0;
                    x = 0;
                    if (nummod) y += num;
                    else y += 36;
                }
                break;
            case 'n':
                *l++ = 0;
                if (findingend) findingend = 2;
                else {
                    stats_teletype_print(line, line, x, y, centre);
                    l = line;
                    centre = 0;
                    x = 0;
                    if (nummod) y += num;
                    y += 36;
                }
                break;
            case 'p':
                if (nummod && teletype) nchars -= num;
                break;
            case 'i': teletype = 0; break;
            case 'd': teletype = 1; break;
            }
        } else if (c) {
            *l++ = c;
            if (teletype) nchars--;
        } else {
            *l++ = c;
            if (findingend) break;
            stats_teletype_print(line, line, x, y, centre);
            return 1;
        }
        if (nchars <= 0 && centre) {
            if (!findingend) {
                int len = l - line;
                strncpy(lenline, line, len);
                *l++ = cursor;
                *l = 0;
                l = lenline + len;
                findingend = 1;
            } else if (findingend != 1) break;
        }
    }
    if (centre)
        stats_teletype_print(line, lenline, x, y, 1);
    else {
        *l++ = cursor;
        *l = 0;
        stats_teletype_print(line, line, x, y, centre);
    }
    return 0;
}

void stats_teletype_print(char *line, char *lenline, int x, int y, int centre)
{
    if (*lenline) {
        if (centre) x -= gf_text_bigwidth(lenline) >> 1;
        gf_text_bigleft(0, x, y, line);
    }
}
