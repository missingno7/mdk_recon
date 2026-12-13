/* Inferred path main/timer.c from the TU map. No retail source path in this range. */
#include <stdio.h>
#include <string.h>

/* Mac spellings with the established PC linkage names. */
#define zap_framerate timer_reset
#define TIMER_update_framerate timer_frame
#define TIMER_do_framerate timer_update
#define TIMER_fillout_framerate timer_compute
#define TIMER_wait_frame finish_frame
#define TIMER_GetTimer profile_counter

#include "mdktime.h"
#include "mdkstate.h"
extern unsigned processor_flags;
extern unsigned short palette_remap[];

int readPacket(unsigned, void *);
void writePacket(unsigned, const void *);
void debug_error(const char *);
unsigned time_ms(void);
void lockFrame(unsigned short **, int *);
void unlockFrame(void);
void draw_small(int, int, int, char *);
/* The PC timer copies 24 bytes and keeps the fractional tick at +20. */
#pragma pack(1)
typedef struct {
    Timing frame;
    int remainder;
} FrameTimer;
#pragma pack()
void TIMER_do_framerate(FrameTimer *);
void TIMER_fillout_framerate(FrameTimer *);

/* Hardware operation in the original. No matching C intrinsic established. */
unsigned timestamp_low(void);

#define RATE 0x45544152UL
#define SECONDS_PER_FRAME (1.0f / 30.0f)
#define INITIAL_TIMING {{1, 1, 4, 1, SECONDS_PER_FRAME}, 0}
static FrameTimer playback = INITIAL_TIMING;
FrameTimer g_timing = INITIAL_TIMING;
static int skipped = 0;
static unsigned last_ms = 0, next_ms = 0;
static unsigned used = 0, start_cycles = 0;
static char profile_names[32][16];
static unsigned profile_cycles[32];

void zap_framerate(FrameTimer *t)
{
    t->frame.scale = 1;
    t->frame.g_frame_dt_ticks = 1;
    t->frame.rate = 4;
    t->frame.g_frame_ticks = 1;
    t->frame.g_frame_dt = t->frame.g_frame_dt_ticks * SECONDS_PER_FRAME;
    t->remainder = 0;
}

void TIMER_update_framerate(void)
{
    char message[256];

    if (demo.playing) {
        TIMER_do_framerate(&playback);
        drawscreen = 1;
        if (!readPacket(RATE, &g_timing.frame.rate)) {
            sprintf(message, "FATAL - cannot find framerate");
            debug_error(message);
            memcpy(&g_timing, &playback, sizeof(FrameTimer));
            return;
        }
        TIMER_fillout_framerate(&g_timing);
        demo.demototalframes += g_timing.frame.rate;
        demo.playbacktotalframes += playback.frame.rate;
        if (demo.demototalframes > demo.playbacktotalframes) {
            skipped = 0;
        } else if (demo.demototalframes < demo.playbacktotalframes) {
            if (skipped >= 4 || demo.demototalframes + 50 < demo.playbacktotalframes) {
                skipped = 0;
                demo.playbacktotalframes = demo.demototalframes;
                return;
            }
            skipped++;
            drawscreen = 0;
        } else {
            skipped = 0;
        }
    } else {
        drawscreen = 1;
        TIMER_do_framerate(&g_timing);
        if (demo.recording)
            writePacket(RATE, &g_timing.frame.rate);
    }
}

void TIMER_do_framerate(FrameTimer *t)
{
    unsigned now = time_ms();

    if (!last_ms) {
        zap_framerate(t);
        last_ms = now;
        next_ms = now + 34;
        return;
    }
    if (now < last_ms)
        last_ms = now;
    if (timer_mode && drawscreen) {
        while (now < next_ms) {
            unsigned sample = time_ms();
            if (next_ms - sample > 2000)
                next_ms = sample;
            now = sample;
        }
    }
    t->frame.rate = (now - last_ms) * 120 / 1000;
    TIMER_fillout_framerate(t);
    last_ms += t->frame.rate * (1000.0 / 120.0);
    next_ms = last_ms + 34;
}

void TIMER_fillout_framerate(FrameTimer *t)
{
    t->frame.scale = t->frame.rate * 0.25;
    t->frame.g_frame_dt_ticks = t->frame.g_frame_dt_ticks * 0.75 + t->frame.scale * 0.25;
    t->frame.g_frame_dt = t->frame.g_frame_dt_ticks * SECONDS_PER_FRAME;
    t->remainder += t->frame.rate;
    t->frame.g_frame_ticks = t->remainder >> 2;
    t->remainder &= 3;
    if (t->frame.g_frame_ticks < 1) {
        t->frame.g_frame_ticks = 1;
        t->remainder = 0;
    } else if (t->frame.g_frame_dt_ticks > 4.0 || t->frame.g_frame_ticks > 4) {
        t->frame.g_frame_ticks = 4;
        t->frame.g_frame_dt_ticks = 4;
        t->frame.g_frame_dt = t->frame.g_frame_dt_ticks * SECONDS_PER_FRAME;
        t->remainder = 0;
    }
}

void TIMER_wait_frame(void)
{
    int saved_mode = timer_mode;
    int saved_draw = drawscreen;

    drawscreen = 1;
    timer_mode = 1;
    TIMER_do_framerate(&g_timing);
    timer_mode = saved_mode;
    drawscreen = saved_draw;
}

void timer_init(void)
{
}

void timer_start(void)
{
}

/* UNRESOLVED: hardware operations not reconstructed */
unsigned read_cycles(void)
{
    unsigned family = processor_flags & ~0xff00u;
    if (family >= 5 && family <= 15)
        return timestamp_low();
    return 0;
}

unsigned *TIMER_GetTimer(char *name)
{
    int i;

    for (i = 0; i < 32; i++) {
        if (!(used & (1u << i))) {
            used |= 1u << i;
            profile_cycles[i] = 0;
            strcpy(profile_names[i], name);
            return &profile_cycles[i];
        }
    }
    strcpy(profile_names[0], "VOID");
    return &profile_cycles[0];
}

#define DRAW_COLUMN() do { \
    pixels[7 * pitch] = color; \
    pixels[6 * pitch] = color; \
    pixels[5 * pitch] = color; \
    pixels[4 * pitch] = color; \
    pixels[3 * pitch] = color; \
    pixels[2 * pitch] = color; \
    pixels[pitch] = color; \
    *pixels++ = color; \
} while (0)

/* UNRESOLVED: extent 581 != 585 */
void profile_display(int enabled, int x, int y)
{
    int pitch, i, drawn = 0, width, end;
    unsigned total = 0;
    unsigned short *pixels;
    int color;

    if (start_cycles && enabled) {
        start_cycles = read_cycles() - start_cycles;
        if (start_cycles > 0) {
            lockFrame(&pixels, &pitch);
            pitch >>= 1;
            pixels += y * pitch + x;
            for (i = 0; i < 32; i++) {
                if (used & (1u << i)) {
                    total += profile_cycles[i];
                    end = total * 512.0 / start_cycles;
                    if (end > 512)
                        end = 512;
                    draw_small(i + 1, x, y + 8, profile_names[i]);
                    width = end - drawn;
                    x += width;
                    color = palette_remap[i + 1];
                    while (width-- > 0)
                        DRAW_COLUMN();
                    if (end > drawn)
                        drawn = end;
                }
            }
            width = 512 - drawn;
            color = palette_remap[0];
            while (width-- > 0)
                DRAW_COLUMN();
            unlockFrame();
        }
    }
    start_cycles = read_cycles();
    used = 0;
}
