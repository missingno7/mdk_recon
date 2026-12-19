#ifndef MDK_TIME_H
#define MDK_TIME_H
#pragma pack(1)
typedef struct demomode {
    int playing, recording;
    unsigned long data[5]; /* KEYS packet, a leading 1 and four pressed-key words. */
    int recorded_units120, playback_units120;
} Demo;
typedef struct Timing {
    float raw_ticks;
    int ticks, units120;
    float dt_ticks, g_frame_dt;
    int remainder;
} Timing;
#pragma pack()
extern Demo demo;
extern Timing g_timing;
#endif
