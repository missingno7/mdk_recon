#ifndef MDK_TIME_H
#define MDK_TIME_H
#pragma pack(1)
typedef struct demomode {
    int playing, recording;
    unsigned long data[5];
    int demototalframes, playbacktotalframes;
} Demo;
typedef struct Timing {
    float scale;
    int g_frame_ticks, rate;
    float g_frame_dt_ticks, g_frame_dt;
    int remainder;
} Timing;
#pragma pack()
extern Demo demo;
extern Timing g_timing;
#endif
