#ifndef MDK_MDK_H
#define MDK_MDK_H

typedef unsigned char byte;
#define SOURCE "..\\mdksrc\\" __FILE__

void debug_error(const char *);
void QuitGame(int);
void ShowError(const char *);
char *resource_find(const char *);
int strmatch(char *, char *);
int rndint(int);

void MDK_StartGame(int);
void MDK_SetupGame(void);
void MDK_SetupLevel(int);
void stats_init(int);
void traversal_init(int);
void intro_finit(void);
void traversal_finit(void);
void FALL3D_UnInit(void);
void STREAM_finit(void);
void stats_finit(void);
extern int level_index, level_order[], level_over;
extern int tri_is_floor;
extern float zoom;
extern unsigned blink_counter;
extern int frame_count;
extern unsigned short palette_remap[256];
extern unsigned long damp_varflags;

#include "mdktime.h"
extern Timing g_timing;

#endif
