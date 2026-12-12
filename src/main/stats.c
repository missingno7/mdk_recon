/* Inferred path main/stats.c from the TU map. No retail source path in this range. */
/* End-of-level statistics, debrief and next-level briefing. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "stats.h"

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
    get_resource(name, &temp); \
    stats.dest = snd_load(name, (Wave *)temp, 32767, loop)

/* UNRESOLVED: object references unproved */
void stats_init(int newgame)
{
    int i;
    byte *temp;

    texture_mode(0);
    game_state = 6;
    clear_messages();
    clearVideo();
    memset(enemies, 0, sizeof(enemies));
    memset(aliens, 0, sizeof(aliens));
    for (i = 0; i < 399; i++)
        aliens[i].next = &aliens[i+1];
    free_alien = aliens;
    stats.headlist = NULL;

    load_material_file("MISC\\STATS.MTI", (Allocate)mem_alloc);
    bni_load("MISC\\STATS.BNI");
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
    get_resource("L1_INTRM", &stats.intrlut);
    stats.intrgfx = stats.intrlut + LUT_SIZE + 4;
    get_resource("XGHEAD", &temp);
    strcpy(enemies[1].ename, "XGHEAD");
    setup_one_ob((char *)temp, 0, &enemies[1]);
    alloc_enemy(&enemies[1]);
    get_resource("PAL", &stats.statslut);
    memcpy(stats.lut + LUT_START, stats.statslut + LUT_START, LUT_SIZE - LUT_START);
    for (i = 0; i < 8; i++)
        text[i] = resource_find(textlut[i]);

    stats.n = 0;
    stats.stats[0] = stats.stats[1] = stats.stats[2] =
        stats.stats[3] = stats.stats[4] = stats.stats[5] = 0;
    stats.posfrac[0] = stats.posfrac[1] = stats.posfrac[2] =
        stats.posfrac[3] = stats.posfrac[4] = stats.posfrac[5] = 0;
    stats.startdelay = 0.5;
    stats.bardelay = 0.5;
    stats.endtimer = 2;
    stats.fadein = stats.fadeout = 0;
    stats.fadeinspeed = stats.fadeoutspeed = 2;
    if (headshots > 4) {
        if (headshots > 16) {
            stats.headsperline = 8;
            stats.maxheads = 16;
        } else {
            stats.headsperline = (headshots+1)/2;
            stats.maxheads = headshots;
        }
    } else {
        stats.headsperline = headshots;
        stats.maxheads = headshots;
    }
    stats.lastmode = 0;
    if (!newgame) stats.mode = INTERIOR;
    else stats.mode = MAP;
    texture_mode(3);
}

void stats_finit(void)
{
    int i;
    release_materials();
    close_archive();
    for (i = 0; i < 80; i++)
        if (enemies[i].ename[0])
            free_enemy(&enemies[i]);
}

/* UNRESOLVED: object references unproved */
int stats_runendtimer(void)
{
    int i;
    if (stats.fadein != 1.0) return 0;
    /* On PC input clears the timer. There is no per-frame decrement. */
    if (stats.endtimer != 0.0) {
        if (stats.skipcurrent)
            stats.endtimer = 0;
        else
            for (i = 0; i < 31; i++)
                if (controls[i]) stats.endtimer = 0;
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

/* UNRESOLVED: object references unproved */
int stats_action(void)
{
    SOUND_Process(NULL);
    if (escape_key) {
        stats.skipcurrent = 1;
    } else if (controls[6] || controls[4]) {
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
            fade_start(stats.fadein, stats.lut, 255, 255, 255);
        else
            fade_start(stats.fadein, stats.lut, 0, 0, 0);
    } else if (stats.fadeout != 0.0 && stats.fadeout != 1.0) {
        if (stats.speed) stats.fadeout += stats.fadeoutspeed * g_timing.g_frame_dt * 2.0;
        else stats.fadeout += stats.fadeoutspeed * g_timing.g_frame_dt * 1.0;
        if (stats.fadeout >= 1.0) stats.fadeout = 1;
        fade_start(1.0 - stats.fadeout, stats.lut, 0, 0, 0);
    }

    switch (stats.mode) {
    case MAP:
        return stats_runmap();
    case SCORES:
        if (stats_runstats()) {
            level_index++;
            if (level_index == 6) return 1;
            save_progress(1);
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

/* UNRESOLVED: object references unproved */
int stats_rundebrief(void)
{
    int end = 0;
    char name[12], mapname[12];
    if (stats.lastmode != DEBRIEF) {
        sprintf(mapname, "L%d_MAP", level_index + 1);
        get_resource(mapname, &stats.maplut);
        stats.lastmode = DEBRIEF;
        stats.fadein = stats.fadeinspeed * g_timing.g_frame_dt;
        stats.endtimer = 10;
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

        stats.telecursorflash += g_timing.g_frame_ticks;
        if ((stats.telecursorflash & 31) > 15) cursor = ' ';
        else cursor = '_';
        stats.lasttt = (int)stats.teletypecounter;
        if (stats.speed) stats.teletypecounter += g_timing.g_frame_dt * 60;
        else stats.teletypecounter += g_timing.g_frame_dt * 15;
        if (stats.skipcurrent) {
            stats.teletextitem++;
            stats.teletypecounter = 0;
        }
        for (i = 0; i <= stats.teletextitem; i++) {
            if (i == 0) {
                line = 64;
                stats.teletypestring = resource_find("DEBTOP");
            } else if (i == 1) {
                switch (player.savedflags & 0xe0000000) {
                case 0x80000000: sprintf(name, "DEB%dSS", level_index+1); break;
                case 0x40000000: sprintf(name, "DEB%dF", level_index+1); break;
                case 0xc0000000: sprintf(name, "DEB%dFS", level_index+1); break;
                case 0xe0000000: sprintf(name, "DEB%dFF", level_index+1); break;
                case 0xa0000000: sprintf(name, "DEB%dSF", level_index+1); break;
                case 0:
                default: sprintf(name, "DEB%dS", level_index+1); break;
                }
                line = 120;
                stats.teletypestring = resource_find(name);
            } else if (i == 2) {
                line = 300;
                stats.teletypestring = resource_find("DEBBOT");
            } else {
                end = 1;
                break;
            }
            if (i != stats.teletextitem)
                stats_print_teletype(stats.teletypestring, 2000, line, cursor);
            else {
                if (stats_print_teletype(stats.teletypestring, (int)stats.teletypecounter, line, cursor)) {
                    stats.teletextitem++;
                    stats.teletypecounter = 0;
                } else if (stats.lasttt != (int)stats.teletypecounter)
                    sound_play_2d_ex(stats.ttype, 1);
            }
        }
    }
    end_frame();
    timer_frame();
    if (end) return stats_runendtimer();
    return 0;
}

/* UNRESOLVED: object references unproved */
int stats_runmap(void)
{
    int end = 0;
    if (stats.lastmode != MAP) {
        char name[12];
        sprintf(name, "L%d_MAP", level_index + 1);
        get_resource(name, &stats.maplut);
        stats.mapgfx = stats.maplut + LUT_SIZE + 4;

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
        stats.endtimer = 5;
        memcpy(stats.lut + LUT_START, stats.maplut + LUT_START, LUT_SIZE - LUT_START);
        stats.teletypecounter = 1;
        stats.telecursorflash = 0;
        sprintf(name, "BRIEF%d", level_index + 1);
        stats.teletypestring = resource_find(name);
        return 0;
    }
    showBitmap(stats.mapgfx);
    if (stats.fadein == 1.0) {
        char cursor;
        stats.telecursorflash += g_timing.g_frame_ticks;
        if ((stats.telecursorflash & 31) > 15) cursor = ' ';
        else cursor = '_';
        stats.lasttt = (int)stats.teletypecounter;
        if (stats.speed) stats.teletypecounter += g_timing.g_frame_dt * 60;
        else stats.teletypecounter += g_timing.g_frame_dt * 15;
        if (stats.skipcurrent) stats.teletypecounter = 2000;
        if (stats_print_teletype(stats.teletypestring, (int)stats.teletypecounter, 32, cursor))
            end = 1;
        else if (stats.lasttt != (int)stats.teletypecounter)
            sound_play_2d_ex(stats.ttype, 1);
    }
    end_frame();
    timer_frame();
    if (end) return stats_runendtimer();
    return 0;
}

/* UNRESOLVED: object references unproved */
int stats_runinterior(void)
{
    if (stats.lastmode != INTERIOR) {
        stats.lastmode = INTERIOR;
        stats.fadein = stats.fadeinspeed * g_timing.g_frame_dt;
        stats.endtimer = 10;
        memcpy(stats.lut + LUT_START, stats.intrlut + LUT_START, LUT_SIZE - LUT_START);
        return 0;
    }
    showBitmap(stats.intrgfx);
    end_frame();
    timer_frame();
    return stats_runendtimer();
}

/* UNRESOLVED: object references unproved */
int stats_runstats(void)
{
    int i;
    if (stats.lastmode != SCORES) {
        stats.lastmode = SCORES;
        stats.fadein = stats.fadeinspeed * g_timing.g_frame_dt;
        stats.endtimer = 10;
        memcpy(stats.lut + LUT_START, stats.statslut + LUT_START, LUT_SIZE - LUT_START);
        set_palette(stats.lut, 3);
        return 0;
    }
    start_frame();
    stats_draw_heads();
    gf_text_bigcen(0, 28, text[0]);
    draw_centered(0, 48, text[1]);
    if (stats.fadein == 1.0) {
        for (i = 0; i < ROWS && i <= stats.n; i++) {
            if (!effects_detail && i == HEADS) {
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
                    sound_play_2d_ex(stats.sniper, 0);
                }
            }
        }
        if (stats.n == ROWS && stats_runendtimer()) return 1;
    }
    end_frame();
    timer_frame();
    return 0;
}

/* UNRESOLVED: object references unproved */
void stats_draw_heads(void)
{
    alien_data *head;
    int count;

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
        old = materials.active_textures;
        materials.active_textures = head->model->matlkup;
        count++;
        if (count == 1) {
            begin_scene();
            begin_buffer(&stats_buffer);
        }
        model_draw_parts(head->model->objlist, head->model->numobjs, TRANSFORM(head).tform, 0);
        MOTION(head).vpn += g_timing.g_frame_dt * 157.0;
        materials.active_textures = old;
    }
    if (count) {
        end_buffer(&stats_buffer);
        end_scene();
    }
}

/* UNRESOLVED: extent 160 != 140 */
void stats_draw_bar(int y, int x, int height, int maxwidth, int n, int maxn, char *mess)
{
    int drawlen;
    if (mess) {
        drawlen = text_width(mess) + 8;
        draw_text(0, x - drawlen, y + height/2 + 6, mess);
    }
    if (maxn) {
        drawlen = maxwidth * n / maxn;
        if (drawlen)
            fill_box(63, x, y, x + drawlen - 1, y + height - 1);
    }
}

#define ROW_VALUE(column) \
    ((score_rows_2[i][column] - score_rows[i][column]) * posfrac + score_rows[i][column])

/* UNRESOLVED: object references unproved */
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
        int halfwidth = (int)(large_width(text[i+2]) * textzoom * 0.5);
        large_scaled(0, x - halfwidth, y, text[i+2], textzoom);
    }

    switch (i) {
    case 0:
        maxl = max = fire_ticks;
        rate = (int)(max * g_timing.g_frame_dt * 0.5);
        sprintf(mess, "%d", stats.stats[0]);
        break;
    case 1:
        if (fire_ticks) max = on_target_ticks * 100 / fire_ticks;
        else max = 0;
        maxl = 100;
        rate = (int)(max * g_timing.g_frame_dt * 0.5);
        sprintf(mess, "%d%%", stats.stats[1]);
        break;
    case 2:
        maxl = max = rounds_fired;
        rate = (int)(max * g_timing.g_frame_dt * 0.5);
        sprintf(mess, "%d", stats.stats[2]);
        break;
    case 3:
        if (rounds_fired) max = hits * 100 / rounds_fired;
        else max = 0;
        maxl = 100;
        rate = (int)(max * g_timing.g_frame_dt * 0.5);
        sprintf(mess, "%d%%", stats.stats[3]);
        break;
    case 4:
        max = enemies_killed;
        maxl = enemies_created;
        rate = (int)(max * g_timing.g_frame_dt * 0.5);
        sprintf(mess, "%d/%d", stats.stats[4], maxl);
        break;
    }
    if (rate < 1) rate = 1;
    if (speed) rate *= 2.0;
    if (skip) rate = max;
    stats_draw_bar((int)(y + textzoom * 18), x - wid/2, 16, wid, stats.stats[i], maxl, mess);

    if (i == stats.n) {
        if (skip) stats.bardelay = 0;
        if (stats.bardelay == 0.0) {
            if (max > stats.stats[i]) {
                if (i == 0 || i == 1 || i == 2 || i == 3)
                    sound_play_2d_ex(stats.chaingun, 0);
                else if (i == 4)
                    sound_play_2d_ex(stats.aldie, 0);
                if ((i == 1 || i == 3) && !(rand() & 7))
                    sound_play_2d(stats.rico[rndint(3)]);
                stats.stats[i] += rate;
            } else {
                if (i == 0 || i == 1 || i == 2 || i == 3)
                    sound_stop(stats.chaingun);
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

/* UNRESOLVED: extent 716 != 720 */
void draw_heads_item(int i, float posfrac, int skip, int speed)
{
    int x;
    float textzoom;
    int y, halfwidth;
    int line, n, non;

    textzoom = ROW_VALUE(3) / 256.0;
    x = (int)ROW_VALUE(0);
    y = (int)ROW_VALUE(1);
    halfwidth = (int)(large_width(text[i+2]) * textzoom * 0.5);
    large_scaled(0, x - halfwidth, y, text[i+2], textzoom);
    if (skip) stats.bardelay = 0;
    /* Skip fills the list in one pass. Otherwise reveal one head per beat. */
    if (stats.bardelay == 0.0 && i == stats.n) {
        while (stats.bardelay == 0.0 && i == stats.n) {
            while (stats.stats[i] != headshots) {
                if (stats.headsperline * 2 > stats.stats[i]) {
                    alien_data *newhead = free_alien;
                    free_alien = newhead->next;
                    newhead->next = stats.headlist;
                    stats.headlist = newhead;
                    newhead->model = &enemies[1];
                    MOTION(newhead).vpn = newhead->vpnz = MOTION(newhead).tilt = 0;
                    MOTION(newhead).scale = 0.8;
                    n = stats.stats[i];
                    non = stats.headsperline;
                    if (n >= non) {
                        non = stats.maxheads - non;
                        n -= stats.headsperline;
                        line = 1;
                    } else {
                        line = 0;
                    }
                    MOTION(newhead).pos.x = 20.0 * (n + 1) / (non + 1) - 10.0;
                    MOTION(newhead).pos.y = 8;
                    MOTION(newhead).pos.z = -(line * 1.5 + 3.0);
                }
                stats.stats[i]++;
                if (!skip) {
                    sound_play_2d(stats.head[rand() & 1]);
                    stats.bardelay += 1.0;
                    return;
                }
            }
            if (stats.stats[i] == headshots) {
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

/* UNRESOLVED: object references unproved */
void stats_registeralien(alien_data *me)
{
    char *ename;
    int i;
    if (me->model) {
        ename = me->model->ename;
        for (i = 0; i < 34; i++)
            if (strmatch(ename, enemy_types[i])) {
                enemies_created++;
                return;
            }
    }
}

/* UNRESOLVED: object references unproved */
void stats_registeralienkill(alien_data *me)
{
    int i;
    char *ename;
    if (me->model) {
        ename = me->model->ename;
        for (i = 0; i < 34; i++)
            if (strmatch(ename, enemy_types[i])) {
                enemies_killed++;
                return;
            }
    }
}

/* When a centred line is only partially visible, scan to the next layout
 * command in lenline so the visible prefix stays in the same position. */
int stats_print_teletype(char *string, int nchars, int starty, char cursor)
{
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
        if (centre) x -= large_width(lenline) >> 1;
        gf_text_bigleft(0, x, y, line);
    }
}
