#ifndef MDK_MDKSTATE_H
#define MDK_MDKSTATE_H

/* Shared PC display and game state. */
extern int timer_mode, drawscreen, game_paused, stereo, effects_detail;
extern unsigned char *gameInitialized; /* Resource directory pointer, also tested as a flag. */
void GenerateMessage(char *messid, int messagetype, float time);

#endif
