/* Inferred path main/timer.c from the TU map. No retail source path in this range. */
#include <stdio.h>
#include <string.h>

/* Mac spellings with the established PC linkage names. */

#define TIMER_update_framerate timer_frame

#define TIMER_fillout_framerate timer_compute
#define TIMER_wait_frame finish_frame


#include "mdk.h"
#include "mdkstate.h"

#include "fields.h"
extern unsigned short palette_remap[];

int SAVE_ReadPacket(unsigned, void *);
void SAVE_WritePacket(unsigned, const void *);
void debug_error(const char *);
unsigned time_ms(void);
void lockFrame(unsigned short **, int *);
void unlockFrame(void);
void gf_text(int, int, int, char *);
typedef Timing FrameTimer;
void TIMER_do_framerate(FrameTimer *);
void TIMER_fillout_framerate(FrameTimer *);

#include "inasm_cpu.h"

/* Frame pacing and demo resynchronization. */
#define TIMER_UNITS_PER_SECOND 120
#define TIMER_MIN_FRAME_MS 34
#define TIMER_MAX_WAIT_MS 2000
#define DEMO_MAX_SKIPPED_FRAMES 4
#define DEMO_RESYNC_UNITS 50

#define RATE (SAVE_TAG('R', 'A', 'T', 'E') | 0UL)

#define SECONDS_PER_FRAME (1.0f / 30.0f)
/* Initializer order is raw ticks, frame ticks, 120 Hz units, smoothed ticks, seconds and remainder. */
#define INITIAL_TIMING {1, 1, 4, 1, SECONDS_PER_FRAME, 0}
static FrameTimer playback = INITIAL_TIMING;
FrameTimer g_timing = INITIAL_TIMING;
static int skipped = 0;
static unsigned last_ms = 0, next_ms = 0;
static unsigned used = 0, start_cycles = 0;
static char profile_names[32][16];
static unsigned profile_cycles[32];

void zap_framerate(FrameTimer *t)
{
    t->raw_ticks = 1;
    t->dt_ticks = 1;
    t->units120 = 4;
    t->ticks = 1;
    t->g_frame_dt = t->dt_ticks * SECONDS_PER_FRAME;
    t->remainder = 0;
}

void TIMER_update_framerate(void)
{
    char message[256];

    if (demo.playing) {
        TIMER_do_framerate(&playback);
        GAME_STATE.drawscreen = 1;
        if (!SAVE_ReadPacket(RATE, &g_timing.units120)) {
            sprintf(message, "FATAL - cannot find framerate");
            debug_error(message);
            memcpy(&g_timing, &playback, sizeof(FrameTimer));
            return;
        }
        TIMER_fillout_framerate(&g_timing);
        demo.recorded_units120 += g_timing.units120;
        demo.playback_units120 += playback.units120;
        if (demo.recorded_units120 > demo.playback_units120) {
            skipped = 0;
        } else if (demo.recorded_units120 < demo.playback_units120) {
            if (skipped >= DEMO_MAX_SKIPPED_FRAMES || demo.recorded_units120 + DEMO_RESYNC_UNITS < demo.playback_units120) {
                skipped = 0;
                demo.playback_units120 = demo.recorded_units120;
                return;
            }
            skipped++;
            GAME_STATE.drawscreen = 0;
        } else {
            skipped = 0;
        }
    } else {
        GAME_STATE.drawscreen = 1;
        TIMER_do_framerate(&g_timing);
        if (demo.recording)
            SAVE_WritePacket(RATE, &g_timing.units120);
    }
}

void TIMER_do_framerate(FrameTimer *t)
{
    unsigned now = time_ms();

    /* The original shares last_ms and next_ms between both timing records, using zero as the unstarted
     * stamp. */
    if (!last_ms) {
        zap_framerate(t);
        last_ms = now;
        next_ms = now + TIMER_MIN_FRAME_MS;
        return;
    }
    if (now < last_ms)
        last_ms = now;
    if (FIELD(timer_mode) && FIELD(drawscreen)) {
        while (now < next_ms) {
            unsigned sample = time_ms();
            if (next_ms - sample > TIMER_MAX_WAIT_MS)
                next_ms = sample;
            now = sample;
        }
    }
    t->units120 = (now - last_ms) * TIMER_UNITS_PER_SECOND / 1000;
    TIMER_fillout_framerate(t);
    last_ms += t->units120 * (1000.0 / 120.0);
    next_ms = last_ms + TIMER_MIN_FRAME_MS;
}

void TIMER_fillout_framerate(FrameTimer *t)
{
    t->raw_ticks = t->units120 * 0.25;
    t->dt_ticks = t->dt_ticks * 0.75 + t->raw_ticks * 0.25;
    t->g_frame_dt = t->dt_ticks * SECONDS_PER_FRAME;
    t->remainder += t->units120;
    t->ticks = t->remainder >> 2;
    t->remainder &= 3;
    if (t->ticks < 1) {
        t->ticks = 1;
        t->remainder = 0;
    } else if (t->dt_ticks > 4.0 || t->ticks > 4) {
        t->ticks = 4;
        t->dt_ticks = 4;
        t->g_frame_dt = t->dt_ticks * SECONDS_PER_FRAME;
        t->remainder = 0;
    }
}

void TIMER_wait_frame(void)
{
    int saved_mode = GAME_STATE.timer_mode;
    int saved_draw = GAME_STATE.drawscreen;

    GAME_STATE.drawscreen = 1;
    GAME_STATE.timer_mode = 1;
    TIMER_do_framerate(&g_timing);
    GAME_STATE.timer_mode = saved_mode;
    GAME_STATE.drawscreen = saved_draw;
}

/* This initialization entry and timer_start are both empty in this build. */
void timer_init(void)
{
}

void timer_start(void)
{
}

unsigned timer_now(void)
{
    /* The original masks feature bits but retains the vendor field before testing the family. Preserve
     * the mask. */
    unsigned family = GAME_STATE.cpu_type & ~0xff00u;
    if (family >= 5 && family <= 15)
        return inasm_timestamp();
    return 0;
}

unsigned *TIMER_GetTimer(char *name)
{
    int i;

    for (i = 0; i < 32; i++) {
        if (!(used & (1u << i))) {
            used |= 1u << i;
            profile_cycles[i] = 0;
            /* Names must fit the 16-byte slots. A full table reuses slot zero as VOID. */
            strcpy(profile_names[i], name);
            return &profile_cycles[i];
        }
    }
    strcpy(profile_names[0], "VOID");
    return &profile_cycles[0];
}

/* The native path sequences the pointer update explicitly. The PC expression uses the original
 * compiler's evaluation order. */
#ifdef MDK_NATIVE  /* Advance the pointer separately from the other row accesses. */
#define DRAW_COLUMN() do { \
    unsigned short *column = pixels++; \
    *column = column[pitch] = column[2 * pitch] = column[3 * pitch] = \
        column[4 * pitch] = column[5 * pitch] = column[6 * pitch] = column[7 * pitch] = color; \
} while (0)
#else
#define DRAW_COLUMN() \
    (*pixels++ = pixels[pitch] = pixels[2 * pitch] = pixels[3 * pitch] = \
     pixels[4 * pitch] = pixels[5 * pitch] = pixels[6 * pitch] = pixels[7 * pitch] = color)
#endif

void profile_display(int enabled, int x, int y)
{
    int i, color, pitch, end;
    int drawn = 0;
    unsigned short *pixels;
    unsigned total = 0;

    /* start_cycles holds a start stamp first and an elapsed cycle count after the subtraction. */
    if (start_cycles && enabled) {
        start_cycles = timer_now() - start_cycles;
        if (start_cycles > 0) {
            lockFrame(&pixels, &pitch);
            pitch >>= 1;
            pixels += y * pitch + x;
            for (i = 0; i < 32; i++) {
                if (used & (1u << i)) {
                    int value;

                    total += profile_cycles[i];
                    end = total * 512.0 / start_cycles;
                    if (end > 512)
                        end = 512;
                    color = i + 1;
                    gf_text(color, x, y + 8, profile_names[i]);
                    x += end - drawn;
                    value = end - drawn;
                    color = palette_remap[i + 1];
                    while (value-- > 0)
                        DRAW_COLUMN();
                    if (end > drawn)
                        drawn = end;
                }
            }
            i = 512 - drawn;
            color = palette_remap[0];
            while (i-- > 0)
                DRAW_COLUMN();
            unlockFrame();
        }
    }
    start_cycles = timer_now();
    used = 0;
}
