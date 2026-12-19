/* Inferred path main/hud.c from the TU map. No retail source path in this range. */
#include <math.h>
#include "archive.h"
#include "player.h"
#include "menu.h"
#include "video.h"
#define PI 3.14159265358979
#define TAU (2.0 * PI)

#include "mdkstate.h"
extern int stereo_eye;
#include "state.h"
#include "camera.h"
#include "world.h"

#define HUD_DIAL 2
#define HUD_DIAL_FULL 3
#define HUD_RANGE 5
#define HUD_DIGITS 7
#define TIMER_X (600 - (hudhudims[HUD_DIAL][0] + 16))
#define TIMER_Y (360 - (hudhudims[HUD_DIAL][1] + 10))
#define DIAL_WIDTH hudhudims[HUD_DIAL][0]
#define DIAL_HEIGHT hudhudims[HUD_DIAL][1]

static int hudhudims[21][3];
static unsigned char *hudhudgfx[21];
typedef char *BitmapName;
BitmapName thudnames[21] = {
    0, 0, "SC_STAT", "SC_BSTAT", 0, "SNIP_RNG", "SNIP_WEP", "SNIP_TXT",
    "SNIP_L1", "SNIP_L2", "SNIP_L3", "SNIP_L4", "SNIP_L5", "SNIP_L6",
    "SNIP_W1", "SNIP_W2", "SNIP_W3", "SNIP_W4", "SNIP_W5", "SNIP_W6", 0
};
BitmapName hud_bitmap_names[21] = {
    0, 0, "SC_STAT", "SC_BSTAT", 0, 0, 0, "SNIP_TXT"
};
static int bulllines[6][2] = {
    {12,268}, {12,288}, {12,308}, {20,320}, {24,328}, {36,336}
};
static int bulldots[6][2] = {
    {0,256}, {0,280}, {0,300}, {4,320}, {16,336}, {32,344}
};

void draw_number(int n, int cx, int y);
void draw_updatetimer(float ang1, float ang2);
static void draw_updatetimer2(float ang1, float ang2);
static void draw_blit_m(unsigned char *src, int *size, int *pos, int *destsize, unsigned char col);

#define BLIT(i) draw_blit_m(hudhudgfx[i], hudhudims[i], pos, hudhudims[i], 0)

void draw_hud(void)
{
    static int flash = 0;
    int size[2], pos[2], i;

    {
        float time, lasttime;
        time = (1.0 - GAME_STATE.town_ticks * (1.0f / GAME_STATE.town_duration)) * TAU;
        lasttime = (1.0 - GAME_STATE.last_time_left * (1.0f / GAME_STATE.town_duration)) * TAU;
        if (time > lasttime + PI / 180.0) {
            draw_updatetimer(time, lasttime);
            GAME_STATE.last_time_left = GAME_STATE.town_ticks;
        }
    }

    pos[0] = TIMER_X;
    pos[1] = TIMER_Y;
    BLIT(HUD_DIAL);
    if (!GAME_STATE.stereo_enabled || !stereo_eye)
        flash = (flash + g_timing.ticks) & 31;
    if ((damp_loc.indestructible <= 0 || (GAME_STATE.frame_count & 1)) &&
        (player.health > 20 || flash <= 15)) {
        pos[0] = TIMER_X + (hudhudims[HUD_DIAL][0] >> 1);
        pos[1] = TIMER_Y + ((hudhudims[HUD_DIAL][1] - hudhudims[HUD_DIGITS][1]) >> 1);
        draw_number(player.health, pos[0], pos[1]);
    }

    if (damp_loc.sniper && damp_loc.snipergo > 1 && GAME_STATE.game_state == 3) {
        static int lastrange = 0;
        float tmp, sniper_range;
        int range, r2;

        tmp = VIEW.width;
        sniper_range = 1.0f - tmp;
        /* The factor normalizes the scope indication to 100 percent at a view width of 0.025. */
        sniper_range = sniper_range * sniper_range * 1.051939513477975;
        if (sniper_range < 0.0) sniper_range = 0;
        else if (sniper_range > 1.0) sniper_range = 1;
        /* The range number is drawn beside the scope gauge. Weapon and ammunition indicators occupy the
         * bottom row. */
        draw_number((int)(sniper_range * 100), 564, 155);

        range = hudhudims[HUD_RANGE][1] * sniper_range;
        if (range < lastrange) {
            lastrange -= g_timing.ticks * 3;
            if (range > lastrange) lastrange = range;
        } else {
            lastrange += g_timing.ticks * 3;
            if (range < lastrange) lastrange = range;
        }
        r2 = lastrange;
        range = hudhudims[HUD_RANGE][1] - r2;
        if (r2) {
            pos[0] = 552;
            pos[1] = 176 + range;
            size[0] = hudhudims[HUD_RANGE][0];
            size[1] = r2;
            draw_blit_m(hudhudgfx[HUD_RANGE] + size[0] * range, hudhudims[HUD_RANGE], pos, size, 0);
        }
        pos[0] = 112;
        pos[1] = 304;
        BLIT(6);
        for (i = 0; i < 6; i++) {
            int n; /* The first weapon has no count display. A negative argument suppresses digit output. */
            if (i) n = player.bullets[i];
            else n = -1;
            if (n) {
                pos[0] = bulldots[i][0];
                pos[1] = bulldots[i][1];
                BLIT(i + 14);
            }
            if (i == player.bullets_selected)
                draw_number(n, 64, 315);
        }
        i = player.bullets_selected;
        {
            int y;
            pos[0] = bulllines[i][0];
            y = bulllines[i][1];
            pos[1] = y;
            BLIT(i + 8);
        }
    }
}

void draw_number(int n, int cx, int y)
{
    int x, num, pos[2], size[2];
    if (n >= 1000) n = 999;
    if (n >= 100) {
        x = cx - 12;
        num = 100;
    } else if (n >= 10) {
        x = cx - 8;
        num = 10;
    } else {
        x = cx - 4;
        num = 1;
    }
    while (n >= 0) {
        int d = n / num;
        if (num == 1) n = -1;
        else n -= d * num;
        num /= 10;
        pos[0] = x;
        pos[1] = y;
        size[0] = 8;
        size[1] = hudhudims[HUD_DIGITS][1];
        draw_blit_m(hudhudgfx[HUD_DIGITS] + d * 8, hudhudims[HUD_DIGITS], pos, size, 0);
        x += 8;
    }
}

void draw_updatetimer(float ang1, float ang2)
{
    while (ang1 < 0.0) ang1 += TAU;
    while (ang2 < 0.0) ang2 += TAU;
    while (ang1 > TAU) ang1 -= TAU;
    while (ang2 > TAU) ang2 -= TAU;
    if (ang1 > ang2) {
        if (ang1 > PI && ang2 < PI) {
            draw_updatetimer2(PI - 0.00001, ang2);
            draw_updatetimer2(ang1, PI);
        } else
            draw_updatetimer2(ang1, ang2);
    }
}

/* Copy the sector between the two clock hands, using 16.16 x coordinates. */

#define SLOPE(i,angle) { \
    if ((angle) >= PI * .4999 && (angle) <= PI * .5001) dx[i] = 0; \
    else if ((angle) < PI * .00001) dx[i] = DIAL_WIDTH << 16; \
    else if ((angle) > PI * .99999) dx[i] = -DIAL_WIDTH << 16; \
    else dx[i] = 65536.0 / tan(angle); \
}

/* The timer sector update modifies the loaded SC_STAT bitmap for the remainder of the level. */

static void draw_updatetimer2(float ang1, float ang2)
{
    int dx[2], x[2], dy;
    float swap;
    unsigned char *srcptr;
    int i;
    unsigned char *dstptr;
    srcptr = hudhudgfx[HUD_DIAL_FULL] + (hudhudims[HUD_DIAL_FULL][1] >> 1) * hudhudims[HUD_DIAL_FULL][0];
    dstptr = hudhudgfx[HUD_DIAL] + (DIAL_HEIGHT >> 1) * DIAL_WIDTH;
    x[0] = x[1] = (DIAL_WIDTH >> 1) << 16;
    if (ang1 <= PI && ang2 <= PI) {
        /* Above the centre we advance by one row towards the top. */
        dy = DIAL_WIDTH;
        dy = -dy;
    } else {
        swap = ang1;
        ang1 = TAU - ang2;
        ang2 = TAU - swap;
        dy = DIAL_WIDTH;
    }
    SLOPE(0, ang1);
    SLOPE(1, ang2);
    for (i = 1; i < DIAL_HEIGHT; i += 2) {
        unsigned char *s, *d;
        int len;
        x[0] += dx[0];
        x[1] += dx[1];
        if (x[0] < 0) x[0] = 0;
        else if (x[0] >= (DIAL_WIDTH << 16)) break;
        if (x[1] < 0) break;
        else if (x[1] >= (DIAL_WIDTH << 16)) x[1] = (DIAL_WIDTH << 16) - 1;
        s = srcptr + (x[0] >> 16);
        d = dstptr + (x[0] >> 16);
        len = (x[1] >> 16) - (x[0] >> 16) + 1;
        while (len--) {
            unsigned char g = *s++;
            if (g) *d = g;
            d++;
        }
        srcptr += dy;
        dstptr += dy;
    }
}

static void draw_blit_m(unsigned char *src, int *size, int *pos, int *destsize, unsigned char col)
{
#ifdef MDK_NATIVE
    if (native2d_hud(src, size, pos, destsize, col)) return;
#endif
    int x, y, pitch;
    unsigned short *dest, *frame;
    lockFrame(&frame, &pitch);
    pitch >>= 1;
    dest = frame + pos[0] + pos[1] * pitch;
    for (y = 0; y < destsize[1]; y++) {
        for (x = 0; x < destsize[0]; x++) {
            unsigned char g = *src++;
            if (g != col) *dest = palette_remap[g];
            dest++;
        }
        dest += pitch - destsize[0];
        src += size[0] - destsize[0];
    }
    unlockFrame();
}

void HUD_ReadBitmaps(char **names)
{
    int i;
    for (i = 0; i < 21; i++) {
        if (names[i]) {
            binfile_get_bmsz(names[i], &hudhudims[i][0], &hudhudims[i][1],
                        &hudhudims[i][2], &hudhudgfx[i]);
        } else {
            hudhudims[i][0] = hudhudims[i][1] = hudhudims[i][2] = 0;
            hudhudgfx[i] = 0;
        }
    }
}

void HUD_FreeBitmaps(void)
{
}
