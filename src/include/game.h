#ifndef MDK_GAME_H
#define MDK_GAME_H

#include "mdktime.h"

/* Main loop and game modes. */
extern int level_order[];
void event_loop(void);
void frame_hook(void);
void nextDemo(void);
void options_action(void);
void setup_stub(void);
void cycle_brightness(void);
void MDK_StartGame(int);
void MDK_SetupGame(void);
void MDK_SetupLevel(int);

void intro_frame(void);
void intro_finit(void);
void FALL3D_Init(void);
int FALL3D_Action(void);
void FALL3D_UnInit(void);
void traversal_init(int);
void traversal_action(void);
void traversal_finit(void);
void STREAM_init(void);
int STREAM_action(void);
void STREAM_finit(void);
void stats_init(int);
int stats_action(void);
void stats_finit(void);
void finish_action(void);

/* Closing FLIC transfer size and flash cue frames. */
#define END_FLIC_BLOCK_BYTES 0x40000
#define FLASH_START_FRAME 210
#define FLASH_PEAK_FRAME 233
#define FLASH_END_FRAME 260

#endif
